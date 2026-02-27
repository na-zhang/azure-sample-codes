# Azure and AI Sample Codes

A collection of sample code projects demonstrating various Azure AI services and generative AI capabilities.

## Repository Contents

### 🎤 Speech Services

#### [speech/](speech/)
Comprehensive Azure Speech Services samples including:
- **TTS (Text-to-Speech)** - Voice synthesis examples
- **Personal Voice** - Custom voice creation and synthesis
- **Batch ASR** - Batch audio transcription
- **Pronunciation Assessment** - Speech evaluation tools

#### [AzureAISpeechApps/](AzureAISpeechApps/)
Azure AI Speech quickstart applications for rapid prototyping

### 🤖 AI Agents & Integration

#### [Claude/](Claude/)
Databricks Claude API integration demos
- Basic Claude usage examples
- Advanced Claude API implementations

#### [agent_bing/](agent_bing/)
AI agent samples with Bing grounding capabilities
- Agent + Bing search integration
- Grounding examples for improved accuracy

### 🖼️ Image Generation

#### [gpt_image/](gpt_image/)
GPT-based image generation samples
- **Text-to-Image** - Generate images from text descriptions
- **Image-to-Image** - Transform existing images

### 🎬 Video Generation

#### [sora2/](sora2/)
Sora 2 video generation samples
- **Text-to-Video (t2v)** - Create videos from text prompts
- **Image-to-Video (i2v)** - Animate static images
- **Video Remix** - Transform and restyle existing videos
- Batch processing capabilities

### 💬 Chat & Search

#### [gpt5/](gpt5/)
GPT-5 integration examples
- Web search integration
- Chat implementations
- Token tracking utilities

## Getting Started

Each project directory contains its own README with specific instructions. General steps:

1. Navigate to the project directory
2. Install dependencies: `pip install -r requirements.txt`
3. Configure your API keys in environment variables or config files
4. Run the sample code

## Prerequisites

- Python 3.8+
- Azure subscription (for Azure services)
- API keys for respective services (OpenAI, Azure AI, etc.)

## Security Note

This repository excludes sensitive files such as:
- API keys and credentials
- Environment configuration files
- Private key files

Make sure to configure your own credentials before running the samples.

## Project Structure

```
.
├── AzureAISpeechApps/     # Azure Speech quickstart apps
├── Claude/                 # Databricks Claude demos
├── agent_bing/            # Agent with Bing grounding
├── gpt5/                  # GPT-5 chat and search
├── gpt_image/             # Image generation samples
├── sora2/                 # Video generation samples
└── speech/                # Comprehensive speech services
    ├── TTS/               # Text-to-speech
    ├── PersonalVoice/     # Custom voice creation
    ├── BatchASR/          # Batch transcription
    └── en-learning-sample/  # English learning speech samples
```

## Contributing

These are sample codes for learning and demonstration purposes. Feel free to use them as references for your own projects.

## License

Sample code for educational and demonstration purposes.
