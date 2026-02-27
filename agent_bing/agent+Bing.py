#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
agentBing: Azure Agent Service + Bing Grounding + GPT-5

Workflow:
 1) Load .env
 2) Detect intent with GPT-5 (cross-region)
 3) If search intent, run Agent with Bing Grounding
 4) Summarize results with GPT-5
 5) Print JSON to console

Environment (.env):
  AGENT_SERVICE_ENDPOINT=            # Agents endpoint
  AGENT_SERVICE_KEY=                 # Agents API key
  AGENT_SERVICE_PROJECT=             # Agents project resource path
  BING_GROUNDING_CONNECTION_ID=      # Connection id configured in project
  BING_SUBSCRIPTION_KEY=             # Optional: not used directly here
  GPT5_ENDPOINT=                     # Azure OpenAI endpoint (different region)
  GPT5_API_KEY=
  GPT5_DEPLOYMENT=
  GPT5_API_VERSION=2025-06-01-preview
"""
from __future__ import annotations
import os
import json
import time
import argparse
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from openai import AzureOpenAI

from azure.ai.agents import AgentsClient
from azure.ai.agents.models import BingGroundingTool


# ----------------------------- ENV & UTILITIES -----------------------------

def require_env(name: str) -> str:
    val = os.getenv(name)
    if not val:
        raise RuntimeError(f"Missing environment variable: {name}")
    return val


def load_env():
    load_dotenv()


def _gpt5_client() -> AzureOpenAI:
    return AzureOpenAI(
        api_version=require_env("GPT5_API_VERSION"),
        azure_endpoint=require_env("GPT5_ENDPOINT").rstrip("/"),
        api_key=require_env("GPT5_API_KEY"),
    )


def call_gpt5(messages: List[Dict[str, Any]], temperature: float = 0.2, max_completion_tokens: Optional[int] = None) -> Dict[str, Any]:
    deployment = require_env("GPT5_DEPLOYMENT")
    client = _gpt5_client()
    kwargs: Dict[str, Any] = {
        "messages": messages,
        "model": deployment,
        # "temperature": temperature,
    }
    if max_completion_tokens is not None:
        kwargs["max_completion_tokens"] = max_completion_tokens
    resp = client.chat.completions.create(**kwargs)
    content = resp.choices[0].message.content if resp and resp.choices else ""
    return {"content": content, "raw": resp.model_dump() if hasattr(resp, "model_dump") else resp}


# --------------------------- INTENT DETECTION ------------------------------

def detect_intent(query: str) -> Dict[str, Any]:
    """Use GPT-5 to detect if the user intent requires web search.
    Returns: { intent: "search"|"chat", keywords: str, rationale: str }
    """
    sys_prompt = (
        "You are an intent detector. Decide if the user query needs a fresh web search. "
        "Return a compact JSON with fields: intent ('search' or 'chat'), keywords, rationale."
    )
    user_msg = (
        f"Query: {query}\n"
        "Rules: If the answer likely depends on recent events, specific facts, prices, or news, intent=search.\n"
        "Otherwise intent=chat. Extract 3-8 concise search keywords if search."
    )
    messages = [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": user_msg},
    ]
    result = call_gpt5(messages)
    txt = (result.get("content") or "").strip()
    # best-effort parse small JSON from the model; fallback to chat
    intent = "chat"
    keywords = ""
    rationale = ""
    try:
        parsed = json.loads(txt)
        intent = str(parsed.get("intent", intent)).lower()
        keywords = str(parsed.get("keywords", keywords))
        rationale = str(parsed.get("rationale", rationale))
    except Exception:
        rationale = txt
    if intent not in ("search", "chat"):
        intent = "chat"
    return {"intent": intent, "keywords": keywords, "rationale": rationale}


# ---------------------------- AGENT + BING ---------------------------------

def build_agents_client() -> AgentsClient:
    project = require_env("AGENT_SERVICE_PROJECT")
    endpoint = os.getenv("AGENT_SERVICE_ENDPOINT")  # optional in some SDK builds
    # Per official samples, prefer AAD via DefaultAzureCredential for Agents
    from azure.identity import DefaultAzureCredential
    cred = DefaultAzureCredential()
    if endpoint:
        return AgentsClient(endpoint=endpoint, project=project, credential=cred)
    else:
        return AgentsClient(project=project, credential=cred)


def run_agent_with_bing(query: str, max_results: int = 5, timeout: int = 90) -> Dict[str, Any]:
    """Create an agent with Bing Grounding using direct connection id from env.

    Requires env var: BING_GROUNDING_CONNECTION_ID
    """
    connection_id = require_env("BING_GROUNDING_CONNECTION_ID")
    client = build_agents_client()

    bing_tool = BingGroundingTool(connection_id=connection_id)
    agent = client.create_agent(
        model="gpt-4o-mini",
        name="bing-grounding-agent",
        instructions=(
            "You are a web search agent. Use Bing Grounding when needed to fetch current info."
            "Answer in Chinese and keep citation links."
        ),
        tools=bing_tool.definitions,
    )

    thread = client.threads.create()
    client.messages.create(thread_id=thread.id, role="user", content=query)
    run = client.runs.create_and_process(thread_id=thread.id, agent_id=agent.id)
    # create_and_process blocks until completion; no need for explicit wait unless SDK version differs.
    # Fallback: if status not terminal, fetch latest.
    if getattr(run, "status", None) not in ("completed", "failed", "cancelled"):
        run = client.runs.get(thread_id=thread.id, run_id=run.id)

    messages = list(client.messages.list(thread_id=thread.id))
    answer_text, citations, bing_query_url = "", [], None

    # Parse structured message parts
    for m in reversed(messages):
        if getattr(m, "role", None) == "assistant":
            parts = m.content if isinstance(m.content, list) else []
            for part in parts:
                t = part.get("type") if isinstance(part, dict) else None
                if t in ("output_text", "text"):
                    answer_text += str(part.get("text", ""))
                elif t == "citations":
                    for it in part.get("items") or []:
                        if it.get("url"):
                            citations.append({
                                "title": it.get("title", ""),
                                "url": it.get("url", ""),
                                "snippet": it.get("snippet", ""),
                            })
                elif t == "bing_query":
                    bing_query_url = part.get("url") or bing_query_url
            break

    return {
        "agent_answer": answer_text.strip(),
        "sources": citations,
        "bing_query": bing_query_url,
        "diagnostics": {"agent_id": agent.id, "thread_id": thread.id},
    }


# ------------------------------- SUMMARY -----------------------------------

def summarize_with_gpt5(query: str, agent_answer: str, sources: List[Dict[str, str]]) -> str:
    system = (
        "你是一个中文总结助手。基于给定的检索来源与初步回答，"
        "输出简洁、结构化的要点总结，并在末尾用'来源'列出链接（不删除任何 URL）。"
    )
    context_lines = [f"用户问题: {query}"]
    if agent_answer:
        context_lines.append("Agent 初步回答: " + agent_answer)
    if sources:
        context_lines.append("检索来源概览:")
        for s in sources:
            context_lines.append(f"- {s.get('title','')} ({s.get('url','')}) 摘要: {s.get('snippet','')}")
    context = "\n".join(context_lines)

    messages = [
        {"role": "system", "content": system},
        {"role": "assistant", "content": context},
        {"role": "user", "content": "请用中文总结并保留来源链接。"},
    ]
    resp = call_gpt5(messages, temperature=0.5)
    return resp.get("content", "").strip()


# --------------------------------- CLI -------------------------------------

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="agentBing: intent + Bing Grounding + GPT-5 summary")
    p.add_argument("--query", required=True, help="用户问题")
    p.add_argument("--max-results", type=int, default=5, help="Bing Grounding 期望返回数量")
    return p.parse_args()


def main():
    load_env()
    args = parse_args()

    # 1) Detect intent (cross-region GPT-5)
    intent_info = detect_intent(args.query)

    # 2) If needed, run Agent + Bing Grounding
    agent_result: Dict[str, Any] = {"agent_answer": "", "sources": [], "bing_query": None}
    if intent_info.get("intent") == "search":
        agent_result = run_agent_with_bing(args.query, max_results=args.max_results)

    # 3) Summarize with GPT-5
    final_answer = summarize_with_gpt5(args.query, agent_result.get("agent_answer", ""), agent_result.get("sources", []))

    out = {
        "intent": intent_info,
        "answer": final_answer,
        "sources": agent_result.get("sources", []),
        "bing_query": agent_result.get("bing_query"),
        "diagnostics": {
            "gpt5_endpoint": os.getenv("GPT5_ENDPOINT"),
            "agent_service_endpoint": os.getenv("AGENT_SERVICE_ENDPOINT"),
        },
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # Minimal error surface for CLI usage
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        raise
