#!/usr/bin/env python3
"""
Generate Azure TTS audio using REST API (more reliable than SDK)
"""

import os
import sys
import requests
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
env_path = Path.home() / '.env'
load_dotenv(env_path)

def generate_tts_rest(text, output_file="tts_rest_sample.wav", voice="en-US-JennyNeural"):
    """Generate TTS audio using Azure Speech REST API"""

    # Get credentials
    speech_key = os.getenv('AZURE_SPEECH_KEY')
    speech_region = os.getenv('AZURE_SPEECH_REGION')

    if not speech_key or not speech_region:
        print("❌ Error: AZURE_SPEECH_KEY and AZURE_SPEECH_REGION must be set in ~/.env")
        sys.exit(1)

    print(f"✓ Using Azure Speech Service in region: {speech_region}")
    print(f"\n🎤 Generating TTS audio via REST API...")
    print(f"   Voice: {voice}")
    print(f"   Text: {text[:80]}...")
    print(f"   Output: {output_file}")

    # Construct REST API endpoint
    endpoint = f"https://{speech_region}.tts.speech.microsoft.com/cognitiveservices/v1"

    # Headers
    headers = {
        'Ocp-Apim-Subscription-Key': speech_key,
        'Content-Type': 'application/ssml+xml',
        'X-Microsoft-OutputFormat': 'riff-16khz-16bit-mono-pcm',  # Required format
        'User-Agent': 'PronunciationAssessmentTest'
    }

    # SSML request body
    ssml = f"""<?xml version="1.0" encoding="UTF-8"?>
<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
    <voice name="{voice}">
        {text}
    </voice>
</speak>"""

    print("   Sending request...")

    try:
        # Make POST request
        response = requests.post(
            endpoint,
            headers=headers,
            data=ssml.encode('utf-8'),
            timeout=30
        )

        if response.status_code == 200:
            # Save audio data
            with open(output_file, 'wb') as audio_file:
                audio_file.write(response.content)

            # Calculate duration
            audio_size = len(response.content)
            duration = audio_size / (16000 * 2)  # 16kHz, 16-bit = 2 bytes per sample

            print(f"\n✓ Audio generated successfully!")
            print(f"  File: {output_file}")
            print(f"  Duration: {duration:.2f} seconds")
            print(f"  Size: {audio_size/1024:.1f} KB")
            print(f"\n✓ Test with:")
            print(f"  python3 pronunciation_assessment.py {output_file}")
            print(f"\n  Or with reference text:")
            print(f'  python3 pronunciation_assessment.py {output_file} "{text.strip()}"')

            return True

        else:
            print(f"\n❌ Error: HTTP {response.status_code}")
            print(f"   Response: {response.text}")
            return False

    except requests.exceptions.Timeout:
        print(f"\n❌ Error: Request timed out after 30 seconds")
        print(f"   Check your network connection and Azure service status")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    # Sample text for approximately 10 seconds
    text = """Good morning everyone. Welcome to today's English lesson.
We'll be practicing pronunciation and fluency.
Please listen carefully and repeat after me.
Remember to speak clearly and naturally."""

    # Parse command line arguments if provided
    if len(sys.argv) > 1:
        text = sys.argv[1]

    output = sys.argv[2] if len(sys.argv) > 2 else "tts_rest_sample.wav"

    success = generate_tts_rest(text, output)
    sys.exit(0 if success else 1)
