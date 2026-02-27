"""High-level chat session logic for GPT-5 demo."""
from __future__ import annotations
from typing import List, Dict
from token_tracker import accumulate_from_response

class ChatSession:
    def __init__(self, client, model: str, system_prompt: str):
        self.client = client
        self.model = model
        self.system_prompt = system_prompt
        self.history: List[Dict[str, str]] = []  # user/assistant messages only

    def reset(self):
        self.history.clear()

    def build_messages(self, new_user_text: str) -> List[Dict[str, str]]:
        messages: List[Dict[str, str]] = [
            {"role": "system", "content": self.system_prompt},
        ]
        messages.extend(self.history)
        messages.append({"role": "user", "content": new_user_text})
        return messages

    def send(self, user_text: str) -> str:
        messages = self.build_messages(user_text)
        # The unified SDK uses .chat.completions.create for both OpenAI & AzureOpenAI clients
        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                # temperature=0.7,
            )
        except Exception as e:  # Provide readable error
            return f"[Error] {e}"

        choice = resp.choices[0]
        assistant_content = choice.message.content
        # Update history
        self.history.append({"role": "user", "content": user_text})
        self.history.append({"role": "assistant", "content": assistant_content})
        accumulate_from_response(resp)
        return assistant_content
