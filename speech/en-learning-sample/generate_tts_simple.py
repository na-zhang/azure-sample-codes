#!/usr/bin/env python3
"""
Simple Azure TTS audio generator for pronunciation assessment testing
"""

import os
import sys
from pathlib import Path
import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv

# Load environment variables
env_path = Path.home() / '.env'
load_dotenv(env_path)

def main():
    # Get credentials
    speech_key = os.getenv('AZURE_SPEECH_KEY')
    speech_region = os.getenv('AZURE_SPEECH_REGION')

    if not speech_key or not speech_region:
        print("❌ Error: AZURE_SPEECH_KEY and AZURE_SPEECH_REGION must be set in ~/.env")
        sys.exit(1)

    print(f"✓ Using Azure Speech Service in region: {speech_region}")

    # Sample text (approximately 10 seconds)
    text = """Good morning everyone. Welcome to today's English lesson.
    We'll be practicing pronunciation and fluency.
    Please listen carefully and repeat after me."""

    output_file = "tts_sample_10s.wav"

    print(f"\n🎤 Generating TTS audio...")
    print(f"   Text: {text[:80]}...")
    print(f"   Output: {output_file}")

    try:
        # Configure speech service
        speech_config = speechsdk.SpeechConfig(
            subscription=speech_key,
            region=speech_region
        )

        # Set output format: 16kHz, 16-bit, mono (required for pronunciation assessment)
        speech_config.set_speech_synthesis_output_format(
            speechsdk.SpeechSynthesisOutputFormat.Riff16Khz16BitMonoPcm
        )

        # Use default speaker output (will also return audio data)
        synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=speech_config,
            audio_config=None  # None means return audio data
        )

        # Synthesize to audio data
        print("   Synthesizing...")
        result = synthesizer.speak_text(text)

        # Check result
        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            # Write audio data to file
            with open(output_file, 'wb') as audio_file:
                audio_file.write(result.audio_data)

            # Calculate duration
            duration = len(result.audio_data) / (16000 * 2)  # 16kHz, 16-bit = 2 bytes per sample

            print(f"\n✓ Audio generated successfully!")
            print(f"  File: {output_file}")
            print(f"  Duration: {duration:.2f} seconds")
            print(f"  Size: {len(result.audio_data)/1024:.1f} KB")
            print(f"\n✓ You can now test with:")
            print(f"  python3 pronunciation_assessment.py {output_file}")
            print(f"\n  Or with reference text:")
            print(f'  python3 pronunciation_assessment.py {output_file} "{text.strip()}"')

        elif result.reason == speechsdk.ResultReason.Canceled:
            cancellation = result.cancellation_details
            print(f"\n❌ Synthesis canceled: {cancellation.reason}")
            if cancellation.error_details:
                print(f"   Error details: {cancellation.error_details}")
            sys.exit(1)
        else:
            print(f"\n❌ Unexpected result: {result.reason}")
            sys.exit(1)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
