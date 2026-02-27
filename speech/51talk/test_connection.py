#!/usr/bin/env python3
"""
Test Azure Speech SDK connection
"""

import os
import sys
from pathlib import Path
import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv

# Load environment variables
env_path = Path.home() / '.env'
load_dotenv(env_path)

speech_key = os.getenv('AZURE_SPEECH_KEY')
speech_region = os.getenv('AZURE_SPEECH_REGION')

if not speech_key or not speech_region:
    print("❌ Missing Azure credentials")
    sys.exit(1)

print(f"✓ Region: {speech_region}")
print(f"✓ Key: {speech_key[:8]}...")

# Test 1: Basic config
print("\n[Test 1] Testing with region parameter...")
try:
    speech_config = speechsdk.SpeechConfig(
        subscription=speech_key,
        region=speech_region
    )
    print("✓ Config created with region")
except Exception as e:
    print(f"✗ Failed: {e}")

# Test 2: With endpoint
print("\n[Test 2] Testing with endpoint parameter...")
try:
    speech_endpoint = f"https://{speech_region}.api.cognitive.microsoft.com"
    speech_config = speechsdk.SpeechConfig(
        subscription=speech_key,
        endpoint=speech_endpoint
    )
    print(f"✓ Config created with endpoint: {speech_endpoint}")
except Exception as e:
    print(f"✗ Failed: {e}")

# Test 3: Simple recognition test with file
print("\n[Test 3] Testing recognition with sample file...")
try:
    speech_endpoint = f"https://{speech_region}.api.cognitive.microsoft.com"
    speech_config = speechsdk.SpeechConfig(
        subscription=speech_key,
        endpoint=speech_endpoint
    )
    speech_config.speech_recognition_language = "en-US"

    # Set timeouts
    speech_config.set_property(
        speechsdk.PropertyId.SpeechServiceConnection_EndSilenceTimeoutMs, "3000"
    )

    # Use test audio file
    audio_file = "51monkeytts/strict_tts1.wav"
    if not Path(audio_file).exists():
        print(f"⚠ Test file {audio_file} not found, skipping recognition test")
    else:
        audio_config = speechsdk.audio.AudioConfig(filename=audio_file)
        recognizer = speechsdk.SpeechRecognizer(
            speech_config=speech_config,
            audio_config=audio_config
        )

        print(f"  Recognizing from {audio_file}...")
        result = recognizer.recognize_once()

        if result.reason == speechsdk.ResultReason.RecognizedSpeech:
            print(f"✓ Recognition successful!")
            print(f"  Text: {result.text}")
        elif result.reason == speechsdk.ResultReason.NoMatch:
            print("✗ No speech recognized")
        elif result.reason == speechsdk.ResultReason.Canceled:
            cancellation = result.cancellation_details
            print(f"✗ Canceled: {cancellation.reason}")
            if cancellation.error_details:
                print(f"  Error: {cancellation.error_details}")

except Exception as e:
    print(f"✗ Failed: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("Connection test completed")
print("="*60)
