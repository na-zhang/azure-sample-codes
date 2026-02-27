# agentBing: Azure Agent Service + Bing Grounding + GPT-5 (intent + summary)

本示例项目展示如何：
- 使用 Azure Agent Service（已在 Azure 中预配置 Bing Grounding 连接）执行网页检索；
- 使用跨区域的 Azure OpenAI GPT-5 进行“意图检测”和“结果总结”；
- 通过 `.env` 加载全部凭据与端点。

## 目录
- `main.py` 主脚本，意图检测 → 代理检索（Bing Grounding）→ 总结输出。
- `requirements.txt` 依赖列表。
- `.env.example` 环境变量示例（请复制为 `.env` 并填入真实值）。

## 前提
- 你已在 Azure AI Foundry/Agents 中创建 Bing Grounding 连接，并记住其 `connection_id`。
- GPT-5 部署与 Agent Service 位于不同 Region（请自行选择不同的资源/区域）。

## 安装
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r agent_bing/requirements.txt
cp agent_bing/.env.example agent_bing/.env
# 编辑 agent_bing/.env，填入真实值
```

## 运行
```bash
python agent_bing/main.py --query "本周教育行业与生成式AI的要闻？" --max-results 5
```

## 环境变量说明（均在 `agent_bing/.env`）
```dotenv
# Azure Agent Service（与项目/连接同区域）
AGENT_SERVICE_ENDPOINT=                     # 例如 https://<your-ai-foundry>.cognitiveservices.azure.com/
AGENT_SERVICE_KEY=                          # 可留空（示例使用 AAD: DefaultAzureCredential）
AGENT_SERVICE_PROJECT=                      # /subscriptions/.../accounts/<ai_service_name>/projects/<project_name>
BING_GROUNDING_CONNECTION_ID=               # /subscriptions/.../projects/<project_name>/connections/<bing_connection_name>

# 用于展示/存档（脚本不直接使用，但建议保留）
BING_SUBSCRIPTION_KEY=

# Azure OpenAI GPT-5（不同 Region 的资源）
GPT5_ENDPOINT=                              # https://<your-aoai>.openai.azure.com/
GPT5_API_KEY=
GPT5_DEPLOYMENT=                            # 你的 GPT-5 部署名
GPT5_API_VERSION=2025-06-01-preview         # 或与你资源匹配的版本
```

## 输出
脚本会将意图、总结答案、引用来源、诊断信息以 JSON 打印到控制台。

工具配置说明（与官方示例一致）
- 创建 Agent 时：
  - `tools` 中加入：`{"type": "bing_grounding", "bing_grounding": {"market": "zh-CN", "count": 5}}`
  - 顶层传入 `tool_resources`：
    - `{ "bing_grounding": { "connections": [{ "id": "<connection_id>" }] } }`
  - 注意连接 ID 配置在 `tool_resources`，而市场/数量等参数在 `tools[*].bing_grounding` 内。

## 注意
- 示例使用 `azure-ai-agents` SDK 访问 Agent Service；使用 `requests` 调用 GPT-5 Chat Completions。
- 请确保 GPT-5 与 Agent Service 不在同一 Region；脚本会回显两个端点，便于人工核对。
- 生产环境应加入重试、日志与更严格的错误处理。
