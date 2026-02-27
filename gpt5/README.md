# GPT-5 Demo

## Overview
A concise Python demo showcasing integration patterns for GPT-5-style large language models via OpenAI and Azure OpenAI. It provides a terminal chat interface, prompt templating, and token usage tracking to help you explore capabilities and costs quickly.

## Features
- Interactive terminal chat loop with history
- Support for either OpenAI (direct) or Azure OpenAI endpoints
- Environment-based configuration (no hard‑coded secrets)
- Reusable prompt templates (system, role-based)
- Token usage aggregation and per-turn stats
- Simple extensibility for function calling / tools (stub hooks)
- Graceful startup diagnostics (warns if keys missing)

## Prerequisites
- Python 3.10+
- An OpenAI API key and/or Azure OpenAI resource + deployment

## Setup
```bash
# Clone (example)
git clone <your-repo-url> gpt5_demo
cd gpt5_demo

# Create virtual environment (optional but recommended)
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy env template and fill in values
cp .env.example .env
# Edit .env with your keys and endpoint details
```

## Environment Variables
Define in `.env` (see `.env.example`):
- `OPENAI_API_KEY`: Standard OpenAI key
- `OPENAI_API_BASE`: Override base URL for custom proxy (optional)
- `AZURE_OPENAI_API_KEY`: Azure key for your resource
- `AZURE_OPENAI_ENDPOINT`: Base endpoint (e.g. https://my-resource.openai.azure.com/)
- `AZURE_OPENAI_DEPLOYMENT_ID`: Deployment name for the GPT-5 model
- `AZURE_OPENAI_API_VERSION`: Supported API version (e.g. 2024-08-01-preview)

The app auto-selects Azure if `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_API_KEY` are set; otherwise falls back to standard OpenAI.

## Running the Demo
```bash
python main.py
```
Then type messages. Commands:
- `/exit` : quit
- `/reset` : clear conversation history
- `/stats` : display token usage summary

If credentials are missing the app will start in dry mode and show warnings.

## Web Search Samples
- `web_search_demo.py` – richer CLI that accepts a prompt plus optional `--model` and `--country`, enables the `web_search_preview` tool, and prints grounded answers with the underlying search actions and citations. Example: `python web_search_demo.py "Latest breakthroughs in fusion energy" --country US`.
- `web_search_simple.py` – single-function example matching the [Microsoft Learn guidance](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/web-search?view=foundry-classic); run `python web_search_simple.py "Summarize today’s clean tech investments"` to send one Responses API call with web search enabled.

## Extending
- Add new system prompts in `prompt_templates.py`
- Implement advanced tools or function calling by extending `chat.py` (see TODO comments)
- Instrument cost calculation by adding pricing maps in `token_tracker.py`

## Project Structure
```
config.py          # Environment & client factory
chat.py            # ChatSession abstraction
main.py            # CLI entrypoint
prompt_templates.py# Prompt template helpers
token_tracker.py   # Token usage aggregator
requirements.txt   # Dependencies
.env.example       # Environment variable template
```

## License
MIT License – see `LICENSE` (add your license file if not present).

## Contact
For questions, reach out to the maintainer (add your email or GitHub handle).
