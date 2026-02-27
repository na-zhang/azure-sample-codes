# Databricks Claude API Demo

This demo shows how to use Claude API hosted via Databricks using the OpenAI-compatible API.

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Or manually:
```bash
pip install openai python-dotenv
```

### 2. Configure Environment Variables

Update the `.env` file in the root directory with your Databricks credentials:

```bash
# Databricks workspace URL
DATABRICKS_HOST=https://your-workspace-url.azuredatabricks.net

# Databricks Personal Access Token
DATABRICKS_TOKEN=your_databricks_token_here
```

#### How to get your Databricks credentials:

1. **DATABRICKS_HOST**: Your Databricks workspace URL (e.g., `https://adb-1234567890123456.7.azuredatabricks.net`)
2. **DATABRICKS_TOKEN**:
   - Log in to your Databricks workspace
   - Click on your username in the top right
   - Select "User Settings"
   - Go to "Access Tokens" tab
   - Click "Generate New Token"
   - Copy the token (you won't be able to see it again!)

## Usage

### Run with default prompt (match problem)

```bash
cd /home/zhangna/Claude
python databricks_claude_demo.py
```

The default prompt is a math problem about a tennis tournament with 128 players.

### Run with custom prompt

```bash
python databricks_claude_demo.py --prompt "What is the capital of France?"
```

### Run with all options

```bash
python databricks_claude_demo.py \
  --prompt "Explain quantum computing in simple terms" \
  --model "databricks-claude-sonnet-4-5" \
  --max-tokens 2048
```

## Command Line Options

- `--prompt`: The prompt to send to Claude (default: tennis tournament math problem)
- `--model`: The Claude model to use (default: databricks-claude-sonnet-4-5)
- `--max-tokens`: Maximum tokens in the response (default: 1024)

## Example Output

```
================================================================================
Databricks Claude API Demo
================================================================================
Calling Claude API at: https://your-workspace.azuredatabricks.net/serving-endpoints/databricks-claude-4-5-sonnet/invocations
Using model: databricks-claude-sonnet-4-5

Prompt: Solve this math problem: A tennis tournament has 128 players...
--------------------------------------------------------------------------------

Claude's Response:
[Claude's detailed explanation will appear here]
--------------------------------------------------------------------------------

API call completed successfully!
```

## Files

- `databricks_claude_demo.py`: Main demo script
- `DB-Claude-basic.py`: Basic Claude demo
- `README.md`: This file

## Troubleshooting

### Authentication Error
- Verify your `DATABRICKS_TOKEN` is correct and not expired
- Tokens expire after 90 days by default

### Model Not Found
- Check that the model name is correct (e.g., `databricks-claude-sonnet-4-5`, `databricks-claude-opus-4-5`)
- List available models in Databricks: Go to Machine Learning > Serving
- Common model names:
  - `databricks-claude-sonnet-4-5` (Claude Sonnet 4.5)
  - `databricks-claude-opus-4-5` (Claude Opus 4.5)

### Connection Error
- Verify your `DATABRICKS_HOST` URL is correct
- Ensure your network allows HTTPS connections to Databricks
