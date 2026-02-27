#!/usr/bin/env python3
"""
Generate Azure TTS audio sample for pronunciation assessment testing

Usage:
    python generate_tts_sample.py [options]
"""

import os
import sys
import argparse
from pathlib import Path
import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv

# Load environment variables from ~/.env
env_path = Path.home() / '.env'
if env_path.exists():
    load_dotenv(env_path)
    print(f"✓ Loaded environment variables from {env_path}")

def check_environment():
    """Check if required environment variables are set"""
    speech_key = os.getenv('AZURE_SPEECH_KEY')
    speech_region = os.getenv('AZURE_SPEECH_REGION')

    if not speech_key or not speech_region:
        print("\n❌ Error: Missing required environment variables!")
        print(f"\nPlease set the following environment variables:")
        print(f"  AZURE_SPEECH_KEY: {'✓ Set' if speech_key else '✗ Not set'}")
        print(f"  AZURE_SPEECH_REGION: {'✓ Set' if speech_region else '✗ Not set'}")
        sys.exit(1)

    return speech_key, speech_region


def generate_tts_audio(
    text: str,
    output_file: str,
    voice_name: str = "en-US-JennyNeural",
    language: str = "en-US",
    speaking_rate: str = "1.0",
    pitch: str = "+0%"
):
    """
    Generate audio using Azure Text-to-Speech

    Args:
        text: Text to synthesize
        output_file: Output WAV file path
        voice_name: Azure neural voice name
        language: Language code
        speaking_rate: Speech rate (0.5 to 2.0, default 1.0)
        pitch: Pitch adjustment (-50% to +50%, default +0%)
    """
    speech_key, speech_region = check_environment()

    # Configure speech synthesis
    speech_config = speechsdk.SpeechConfig(
        subscription=speech_key,
        region=speech_region
    )

    # Set output format to 16kHz, 16-bit, mono WAV (required for pronunciation assessment)
    speech_config.set_speech_synthesis_output_format(
        speechsdk.SpeechSynthesisOutputFormat.Riff16Khz16BitMonoPcm
    )

    # Configure audio output
    audio_config = speechsdk.audio.AudioOutputConfig(filename=output_file)

    # Create speech synthesizer
    speech_synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config,
        audio_config=audio_config
    )

    # Create SSML for better control
    ssml = f"""
    <speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='{language}'>
        <voice name='{voice_name}'>
            <prosody rate='{speaking_rate}' pitch='{pitch}'>
                {text}
            </prosody>
        </voice>
    </speak>
    """

    print(f"\n🎤 Generating TTS audio...")
    print(f"   Voice: {voice_name}")
    print(f"   Language: {language}")
    print(f"   Rate: {speaking_rate}x")
    print(f"   Pitch: {pitch}")
    print(f"   Output: {output_file}")
    print(f"   Text: {text[:100]}{'...' if len(text) > 100 else ''}")
    print()

    # Synthesize speech (synchronous call with timeout)
    try:
        result = speech_synthesizer.speak_ssml(ssml)
    except Exception as e:
        print(f"❌ Synthesis error: {e}")
        return False

    if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
        audio_duration = len(result.audio_data) / (16000 * 2)  # 16kHz, 16-bit (2 bytes)
        print(f"✓ Audio generated successfully!")
        print(f"  File: {output_file}")
        print(f"  Duration: {audio_duration:.2f} seconds")
        print(f"  Size: {len(result.audio_data)} bytes ({len(result.audio_data)/1024:.1f} KB)")
        return True
    elif result.reason == speechsdk.ResultReason.Canceled:
        cancellation = result.cancellation_details
        print(f"❌ Speech synthesis canceled: {cancellation.reason}")
        if cancellation.error_details:
            print(f"   Error: {cancellation.error_details}")
        return False
    else:
        print(f"❌ Unexpected result: {result.reason}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Generate Azure TTS audio sample for pronunciation assessment',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Sample Texts (approximate 10 seconds):
  Short: "Hello, how are you today?"
  Medium: "Good morning everyone. Welcome to today's English lesson. Let's practice our pronunciation together."
  Long: "The quick brown fox jumps over the lazy dog. This sentence contains every letter of the alphabet. It's commonly used for testing fonts and keyboards."

Popular Azure Neural Voices:
  en-US-JennyNeural (Female, US)
  en-US-GuyNeural (Male, US)
  en-GB-SoniaNeural (Female, UK)
  en-GB-RyanNeural (Male, UK)
  en-AU-NatashaNeural (Female, Australia)
  zh-CN-XiaoxiaoNeural (Female, Chinese)

Examples:
  # Generate with default settings
  python generate_tts_sample.py

  # Custom text
  python generate_tts_sample.py --text "Your custom text here"

  # British English male voice
  python generate_tts_sample.py --voice en-GB-RyanNeural --language en-GB

  # Slower speech rate
  python generate_tts_sample.py --rate 0.8

  # Different pitch
  python generate_tts_sample.py --pitch "+10%"
        """
    )

    # Default text for approximately 10 seconds
    default_text = (
        "Good morning everyone. Welcome to today's English lesson. "
        "We'll be practicing pronunciation and fluency. "
        "Please listen carefully and repeat after me. "
        "Remember to speak clearly and naturally."
    )

    parser.add_argument(
        '--text', '-t',
        default=default_text,
        help='Text to synthesize (default: ~10 second sample)'
    )
    parser.add_argument(
        '--output', '-o',
        default='tts_sample.wav',
        help='Output WAV file (default: tts_sample.wav)'
    )
    parser.add_argument(
        '--voice', '-v',
        default='en-US-JennyNeural',
        help='Azure neural voice name (default: en-US-JennyNeural)'
    )
    parser.add_argument(
        '--language', '-l',
        default='en-US',
        help='Language code (default: en-US)'
    )
    parser.add_argument(
        '--rate', '-r',
        default='1.0',
        help='Speaking rate: 0.5-2.0 (default: 1.0)'
    )
    parser.add_argument(
        '--pitch', '-p',
        default='+0%',
        help='Pitch adjustment: -50%% to +50%% (default: +0%%)'
    )

    args = parser.parse_args()

    try:
        success = generate_tts_audio(
            text=args.text,
            output_file=args.output,
            voice_name=args.voice,
            language=args.language,
            speaking_rate=args.rate,
            pitch=args.pitch
        )

        if success:
            print(f"\n✓ Done! You can now test with:")
            print(f"  python3 pronunciation_assessment.py {args.output}")
            print(f"\nOr with reference text:")
            print(f"  python3 pronunciation_assessment.py {args.output} \"{args.text}\"")
            sys.exit(0)
        else:
            sys.exit(1)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
