#!/usr/bin/env python3
"""
Azure Speech Pronunciation Assessment using REST API
More reliable than SDK in restricted networks

Usage:
    python pronunciation_assessment_rest.py <audio_file_path> <reference_text>

Reference: https://learn.microsoft.com/azure/ai-services/speech-service/rest-speech-to-text-short
"""

import os
import sys
import json
import time
import uuid
import base64
import argparse
from pathlib import Path
import requests
from dotenv import load_dotenv

# Load environment variables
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
        print(f"  AZURE_SPEECH_KEY: {'✓ Set' if speech_key else '✗ Not set'}")
        print(f"  AZURE_SPEECH_REGION: {'✓ Set' if speech_region else '✗ Not set'}")
        sys.exit(1)

    return speech_key, speech_region


def convert_audio_to_wav(audio_path: str) -> str:
    """Convert audio to 16kHz, 16-bit, mono WAV format"""
    import subprocess

    audio_file = Path(audio_path)
    if not audio_file.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    output_wav = audio_file.parent / f"{audio_file.stem}_rest_converted.wav"

    try:
        cmd = [
            'ffmpeg', '-i', str(audio_file),
            '-ar', '16000',  # 16kHz
            '-ac', '1',      # mono
            '-sample_fmt', 's16',  # 16-bit
            '-y',
            str(output_wav)
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300
        )

        if result.returncode != 0:
            raise RuntimeError(f"FFmpeg conversion failed: {result.stderr}")

        print(f"✓ Audio converted to: {output_wav}")
        return str(output_wav)

    except Exception as e:
        print(f"❌ Error converting audio: {e}")
        sys.exit(1)


def read_wave_file_chunks(file_path, chunk_size=1024):
    """
    Generator to read audio file in chunks
    This simulates streaming which helps with connection reliability
    """
    with open(file_path, 'rb') as audio_file:
        # Read and yield WAV header first
        header = audio_file.read(44)  # WAV header is typically 44 bytes
        yield header

        # Read and yield audio data in chunks
        while True:
            chunk = audio_file.read(chunk_size)
            if not chunk:
                break
            # Small delay to simulate human speaking rate
            time.sleep(chunk_size / 32000)  # 16kHz * 2 bytes = 32000 bytes/sec
            yield chunk


def assess_pronunciation_rest(
    audio_path: str,
    reference_text: str,
    language: str = "en-US",
    enable_prosody: bool = True,
    enable_miscue: bool = True
):
    """
    Perform pronunciation assessment using REST API

    Args:
        audio_path: Path to audio file
        reference_text: Reference text for assessment
        language: Language code (default: en-US)
        enable_prosody: Enable prosody assessment
        enable_miscue: Enable miscue detection

    Returns:
        dict: Assessment results
    """
    speech_key, speech_region = check_environment()

    # Convert audio if needed
    wav_path = convert_audio_to_wav(audio_path)

    print(f"\n🎤 Starting pronunciation assessment (REST API)...")
    print(f"   Audio: {audio_path}")
    print(f"   Reference: {reference_text}")
    print(f"   Language: {language}")
    print()

    # Build pronunciation assessment parameters
    pron_assessment_params = {
        "GradingSystem": "HundredMark",
        "Granularity": "Phoneme",
        "Dimension": "Comprehensive",
        "ReferenceText": reference_text,
        "EnableProsodyAssessment": str(enable_prosody),
        "EnableMiscue": str(enable_miscue),
        "NBestPhonemeCount": "5"
    }

    pron_assessment_json = json.dumps(pron_assessment_params)
    pron_assessment_base64 = base64.b64encode(pron_assessment_json.encode('utf-8'))
    pron_assessment_header = pron_assessment_base64.decode('utf-8')

    # Generate session ID for tracking
    session_id = uuid.uuid4().hex

    # Build REST API URL
    url = f"https://{speech_region}.stt.speech.microsoft.com/speech/recognition/conversation/cognitiveservices/v1"
    url = f"{url}?format=detailed&language={language}&X-ConnectionId={session_id}"

    # Build headers
    headers = {
        "Accept": "application/json;text/xml",
        "Connection": "Keep-Alive",
        "Content-Type": "audio/wav; codecs=audio/pcm; samplerate=16000",
        "Ocp-Apim-Subscription-Key": speech_key,
        "Pronunciation-Assessment": pron_assessment_header,
        "Transfer-Encoding": "chunked",
        "Expect": "100-continue",
    }

    print(f"  Session ID: {session_id}")
    print(f"  Sending request to: {url.split('?')[0]}")
    print(f"  Uploading audio...")

    try:
        # Send request with chunked audio data
        upload_start = time.time()

        # Read entire file (for short files, chunking isn't necessary)
        with open(wav_path, 'rb') as audio_file:
            audio_data = audio_file.read()

        response = requests.post(
            url=url,
            data=audio_data,
            headers=headers,
            timeout=60  # 60 second timeout
        )

        upload_end = time.time()
        print(f"  Upload completed in {upload_end - upload_start:.2f}s")

        # Check response
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Assessment completed successfully!\n")
            return result

        else:
            print(f"\n❌ Error: HTTP {response.status_code}")
            print(f"   Response: {response.text}")
            return None

    except requests.exceptions.Timeout:
        print(f"\n❌ Error: Request timed out")
        print(f"   The service took too long to respond")
        return None
    except requests.exceptions.ConnectionError as e:
        print(f"\n❌ Error: Connection failed")
        print(f"   {e}")
        print(f"\n   Troubleshooting:")
        print(f"   - Check network connectivity")
        print(f"   - Verify firewall/proxy settings")
        print(f"   - Try from a different network")
        return None
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


def print_results(result):
    """Print formatted assessment results"""
    if not result:
        return

    print("="*70)
    print("📊 PRONUNCIATION ASSESSMENT RESULTS")
    print("="*70)

    # Extract recognized text
    display_text = result.get('DisplayText', '')
    print(f"\n📝 Recognized Text:")
    print(f"   {display_text}")

    # Extract NBest results (best recognition candidate)
    nbest = result.get('NBest', [])
    if not nbest:
        print("\n⚠ No assessment results found")
        return

    best_result = nbest[0]
    pron_assessment = best_result.get('PronunciationAssessment', {})

    # Overall scores
    print(f"\n🎯 Overall Scores:")
    print(f"   Pronunciation Score: {pron_assessment.get('PronScore', 0):.1f}/100")
    print(f"   Accuracy Score:      {pron_assessment.get('AccuracyScore', 0):.1f}/100")
    print(f"   Fluency Score:       {pron_assessment.get('FluencyScore', 0):.1f}/100")
    print(f"   Completeness Score:  {pron_assessment.get('CompletenessScore', 0):.1f}/100")

    prosody_score = pron_assessment.get('ProsodyScore')
    if prosody_score is not None:
        print(f"   Prosody Score:       {prosody_score:.1f}/100")

    # Word-level details
    words = best_result.get('Words', [])
    if words:
        print(f"\n📖 Word-by-Word Analysis ({len(words)} words):")

        for i, word_data in enumerate(words, 1):
            word = word_data.get('Word', '')
            word_pron = word_data.get('PronunciationAssessment', {})
            accuracy = word_pron.get('AccuracyScore', 0)
            error_type = word_pron.get('ErrorType', 'None')

            # Status indicator
            if error_type == 'None':
                status = '✓ Correct'
            elif error_type == 'Mispronunciation':
                status = '✗ Mispronounced'
            elif error_type == 'Omission':
                status = '⊘ Omitted'
            elif error_type == 'Insertion':
                status = '+ Inserted'
            else:
                status = f'? {error_type}'

            print(f"   {status:20} {word:15} Accuracy: {accuracy:5.1f}/100")

            # Show phonemes if available
            phonemes = word_pron.get('Phonemes', [])
            if phonemes and accuracy < 80:  # Only show phonemes for problematic words
                phoneme_details = []
                for p in phonemes:
                    phoneme = p.get('Phoneme', '')
                    p_score = p.get('AccuracyScore', 0)
                    phoneme_details.append(f"{phoneme}({p_score:.0f})")
                print(f"      Phonemes: {' '.join(phoneme_details)}")

    print("\n" + "="*70)


def main():
    parser = argparse.ArgumentParser(
        description='Azure Speech Pronunciation Assessment using REST API',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic assessment
  python pronunciation_assessment_rest.py audio.wav "Hello world"

  # With different language
  python pronunciation_assessment_rest.py audio.wav "你好世界" --language zh-CN

  # Save results to JSON
  python pronunciation_assessment_rest.py audio.wav "Hello" --output results.json

Note: This REST API version is more reliable than the SDK version in
restricted network environments where WebSocket connections may be blocked.
        """
    )

    parser.add_argument(
        'audio_file',
        help='Path to audio file (WAV, MP3, etc.)'
    )
    parser.add_argument(
        'reference_text',
        help='Reference text for pronunciation assessment'
    )
    parser.add_argument(
        '--language', '-l',
        default='en-US',
        help='Language code (default: en-US)'
    )
    parser.add_argument(
        '--output', '-o',
        help='Save results to JSON file'
    )
    parser.add_argument(
        '--no-prosody',
        action='store_true',
        help='Disable prosody assessment'
    )
    parser.add_argument(
        '--no-miscue',
        action='store_true',
        help='Disable miscue detection'
    )

    args = parser.parse_args()

    try:
        # Perform assessment
        result = assess_pronunciation_rest(
            audio_path=args.audio_file,
            reference_text=args.reference_text,
            language=args.language,
            enable_prosody=not args.no_prosody,
            enable_miscue=not args.no_miscue
        )

        # Print results
        print_results(result)

        # Save to file if requested
        if args.output and result:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"\n💾 Full results saved to: {args.output}")

    except KeyboardInterrupt:
        print("\n\n⚠ Assessment interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
