#!/usr/bin/env python3
"""
Azure Speech Pronunciation Assessment - Continuous Mode
This script performs pronunciation assessment on pre-recorded audio files using Azure Speech Service.

Usage:
    python pronunciation_assessment.py <audio_file_path> [reference_text]

Environment Variables Required:
    AZURE_SPEECH_KEY: Your Azure Speech service subscription key
    AZURE_SPEECH_REGION: Your Azure Speech service region (e.g., 'eastus')

Reference: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-pronunciation-assessment
"""

import os
import sys
import json
import time
import argparse
from pathlib import Path
from typing import Optional, Dict, List
import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv

# Load environment variables from ~/.env if it exists
env_path = Path.home() / '.env'
if env_path.exists():
    load_dotenv(env_path)
    print(f"✓ Loaded environment variables from {env_path}")
else:
    print(f"⚠ No .env file found at {env_path}")
    print(f"  You can create one with:")
    print(f"  echo 'AZURE_SPEECH_KEY=your_key_here' >> {env_path}")
    print(f"  echo 'AZURE_SPEECH_REGION=your_region_here' >> {env_path}")


class PronunciationAssessmentResult:
    """Container for pronunciation assessment results"""

    def __init__(self):
        self.recognized_text = ""
        self.words: List[Dict] = []
        self.accuracy_score = 0.0
        self.fluency_score = 0.0
        self.completeness_score = 0.0
        self.pronunciation_score = 0.0
        self.prosody_score = 0.0


def check_environment():
    """Check if required environment variables are set"""
    speech_key = os.getenv('AZURE_SPEECH_KEY')
    speech_region = os.getenv('AZURE_SPEECH_REGION')

    if not speech_key or not speech_region:
        print("\n❌ Error: Missing required environment variables!")
        print(f"\nPlease set the following environment variables:")
        print(f"  AZURE_SPEECH_KEY: {'✓ Set' if speech_key else '✗ Not set'}")
        print(f"  AZURE_SPEECH_REGION: {'✓ Set' if speech_region else '✗ Not set'}")
        print(f"\nYou can add them to {Path.home() / '.env'}:")
        print(f"  AZURE_SPEECH_KEY=your_subscription_key")
        print(f"  AZURE_SPEECH_REGION=your_region  # e.g., 'eastus', 'westus', etc.")
        sys.exit(1)

    return speech_key, speech_region


def convert_audio_to_wav(audio_path: str) -> str:
    """
    Convert audio file to WAV format (16kHz, 16-bit, mono) required by Azure Speech SDK
    Returns path to converted file or original if already in correct format
    """
    import subprocess

    audio_file = Path(audio_path)
    if not audio_file.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    # If already WAV with correct format, return as is
    output_wav = audio_file.parent / f"{audio_file.stem}_converted.wav"

    try:
        # Use ffmpeg to convert to required format: 16kHz, 16-bit, mono
        cmd = [
            'ffmpeg', '-i', str(audio_file),
            '-ar', '16000',  # 16kHz sample rate
            '-ac', '1',       # mono
            '-sample_fmt', 's16',  # 16-bit
            '-y',  # overwrite output file
            str(output_wav)
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 minutes timeout
        )

        if result.returncode != 0:
            raise RuntimeError(f"FFmpeg conversion failed: {result.stderr}")

        print(f"✓ Audio converted to: {output_wav}")
        return str(output_wav)

    except FileNotFoundError:
        print("❌ Error: ffmpeg not found. Please install ffmpeg:")
        print("  Ubuntu/Debian: sudo apt-get install ffmpeg")
        print("  macOS: brew install ffmpeg")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error converting audio: {e}")
        sys.exit(1)


def assess_pronunciation_continuous(
    audio_path: str,
    reference_text: Optional[str] = None,
    language: str = "en-US"
) -> PronunciationAssessmentResult:
    """
    Perform continuous pronunciation assessment on an audio file

    Args:
        audio_path: Path to the audio file
        reference_text: Optional reference text (if None, uses open-ended assessment)
        language: Language code (default: en-US)

    Returns:
        PronunciationAssessmentResult with detailed scores
    """
    speech_key, speech_region = check_environment()

    # Convert audio to required format
    wav_path = convert_audio_to_wav(audio_path)

    # Configure speech recognition with endpoint (more reliable than region)
    speech_endpoint = f"https://{speech_region}.api.cognitive.microsoft.com"
    speech_config = speechsdk.SpeechConfig(
        subscription=speech_key,
        endpoint=speech_endpoint
    )
    speech_config.speech_recognition_language = language

    # Set timeout properties to avoid connection issues
    speech_config.set_property(
        speechsdk.PropertyId.SpeechServiceConnection_EndSilenceTimeoutMs, "3000"
    )
    speech_config.set_property(
        speechsdk.PropertyId.Speech_SegmentationSilenceTimeoutMs, "1500"
    )

    # Configure audio input
    audio_config = speechsdk.audio.AudioConfig(filename=wav_path)

    # Configure pronunciation assessment
    # Reference: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-pronunciation-assessment
    if reference_text:
        # Scripted mode: assess against reference text
        pronunciation_config = speechsdk.PronunciationAssessmentConfig(
            reference_text=reference_text,
            grading_system=speechsdk.PronunciationAssessmentGradingSystem.HundredMark,
            granularity=speechsdk.PronunciationAssessmentGranularity.Phoneme,
            enable_miscue=True  # Detect omissions, insertions, mispronunciations
        )
    else:
        # Unscripted mode: open-ended assessment
        pronunciation_config = speechsdk.PronunciationAssessmentConfig(
            reference_text="",
            grading_system=speechsdk.PronunciationAssessmentGradingSystem.HundredMark,
            granularity=speechsdk.PronunciationAssessmentGranularity.Phoneme,
            enable_miscue=False
        )

    # Enable prosody assessment (intonation and rhythm)
    pronunciation_config.enable_prosody_assessment()

    # Create speech recognizer
    speech_recognizer = speechsdk.SpeechRecognizer(
        speech_config=speech_config,
        audio_config=audio_config
    )

    # Apply pronunciation assessment config
    pronunciation_config.apply_to(speech_recognizer)

    # Result container
    result = PronunciationAssessmentResult()
    all_words = []
    recognized_texts = []
    done = False

    def recognized_handler(evt):
        """Handle recognized speech events"""
        nonlocal all_words, recognized_texts

        pronunciation_result = speechsdk.PronunciationAssessmentResult(evt.result)

        if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
            recognized_texts.append(evt.result.text)
            print(f"  Recognized: {evt.result.text}")

            # Extract word-level details
            result_json = json.loads(evt.result.properties.get(
                speechsdk.PropertyId.SpeechServiceResponse_JsonResult
            ))

            if 'NBest' in result_json and result_json['NBest']:
                words = result_json['NBest'][0].get('Words', [])
                all_words.extend(words)

                # Print word-level scores
                for word_data in words:
                    word = word_data.get('Word', '')
                    accuracy = word_data.get('PronunciationAssessment', {}).get('AccuracyScore', 0)
                    error_type = word_data.get('PronunciationAssessment', {}).get('ErrorType', 'None')

                    status = '✓' if error_type == 'None' else '✗'
                    print(f"    {status} {word}: {accuracy:.1f}")

    def canceled_handler(evt):
        """Handle cancellation events"""
        nonlocal done
        print(f"  ❌ Recognition canceled: {evt.cancellation_details.reason}")
        if evt.cancellation_details.error_details:
            print(f"  Error details: {evt.cancellation_details.error_details}")
            print(f"\n  Troubleshooting:")
            print(f"  - Check network connectivity")
            print(f"  - Verify Azure Speech service is accessible")
            print(f"  - Check firewall/proxy settings")
            print(f"  - Try using a different network")
        done = True

    def stop_handler(evt):
        """Handle session stop events"""
        nonlocal done
        print(f"  Session stopped")
        done = True

    # Connect event handlers
    speech_recognizer.session_started.connect(
        lambda evt: print(f"  Session ID: {evt.session_id}")
    )
    speech_recognizer.recognized.connect(recognized_handler)
    speech_recognizer.session_stopped.connect(stop_handler)
    speech_recognizer.canceled.connect(canceled_handler)

    # Start continuous recognition
    print(f"\n🎤 Starting pronunciation assessment...")
    print(f"   Audio: {audio_path}")
    print(f"   Language: {language}")
    print(f"   Mode: {'Scripted' if reference_text else 'Unscripted'}")
    if reference_text:
        print(f"   Reference: {reference_text}")
    print()

    speech_recognizer.start_continuous_recognition()

    # Wait for completion
    import time
    while not done:
        time.sleep(0.5)

    speech_recognizer.stop_continuous_recognition()

    # Aggregate results
    result.recognized_text = " ".join(recognized_texts)
    result.words = all_words

    # Calculate overall scores
    if all_words:
        accuracy_scores = [w.get('PronunciationAssessment', {}).get('AccuracyScore', 0) for w in all_words]
        result.accuracy_score = sum(accuracy_scores) / len(accuracy_scores) if accuracy_scores else 0

        # Extract other scores from the last complete result
        if all_words[-1].get('PronunciationAssessment'):
            pa = all_words[-1]['PronunciationAssessment']
            result.fluency_score = pa.get('FluencyScore', 0)
            result.completeness_score = pa.get('CompletenessScore', 0)
            result.pronunciation_score = pa.get('PronAscore', 0)
            result.prosody_score = pa.get('ProsodyScore', 0)

    return result


def print_results(result: PronunciationAssessmentResult):
    """Print formatted assessment results"""
    print("\n" + "="*70)
    print("📊 PRONUNCIATION ASSESSMENT RESULTS")
    print("="*70)

    print(f"\n📝 Recognized Text:")
    print(f"   {result.recognized_text or '(No speech recognized)'}")

    print(f"\n🎯 Overall Scores:")
    print(f"   Pronunciation Score: {result.pronunciation_score:.1f}/100")
    print(f"   Accuracy Score:      {result.accuracy_score:.1f}/100")
    print(f"   Fluency Score:       {result.fluency_score:.1f}/100")
    print(f"   Completeness Score:  {result.completeness_score:.1f}/100")
    print(f"   Prosody Score:       {result.prosody_score:.1f}/100")

    if result.words:
        print(f"\n📖 Word-by-Word Analysis ({len(result.words)} words):")
        for word_data in result.words:
            word = word_data.get('Word', '')
            pa = word_data.get('PronunciationAssessment', {})
            accuracy = pa.get('AccuracyScore', 0)
            error_type = pa.get('ErrorType', 'None')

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

            # Show phoneme details if available
            phonemes = pa.get('Phonemes', [])
            if phonemes:
                phoneme_str = " ".join([
                    f"{p.get('Phoneme', '')}({p.get('AccuracyScore', 0):.0f})"
                    for p in phonemes
                ])
                print(f"      Phonemes: {phoneme_str}")

    print("\n" + "="*70)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Azure Speech Pronunciation Assessment - Continuous Mode',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Unscripted assessment (no reference text)
  python pronunciation_assessment.py audio.wav

  # Scripted assessment (with reference text)
  python pronunciation_assessment.py audio.wav "Hello, how are you today?"

  # With specific language
  python pronunciation_assessment.py audio.mp3 --language en-GB

Environment Setup:
  Create ~/.env file with:
    AZURE_SPEECH_KEY=your_subscription_key
    AZURE_SPEECH_REGION=your_region
        """
    )

    parser.add_argument(
        'audio_file',
        help='Path to audio file (WAV, MP3, etc.)'
    )
    parser.add_argument(
        'reference_text',
        nargs='?',
        default=None,
        help='Reference text for scripted assessment (optional)'
    )
    parser.add_argument(
        '--language', '-l',
        default='en-US',
        help='Language code (default: en-US). Examples: en-GB, zh-CN, es-ES'
    )
    parser.add_argument(
        '--output', '-o',
        help='Save detailed results to JSON file'
    )

    args = parser.parse_args()

    try:
        # Perform assessment
        result = assess_pronunciation_continuous(
            audio_path=args.audio_file,
            reference_text=args.reference_text,
            language=args.language
        )

        # Print results
        print_results(result)

        # Save to file if requested
        if args.output:
            output_data = {
                'recognized_text': result.recognized_text,
                'scores': {
                    'pronunciation': result.pronunciation_score,
                    'accuracy': result.accuracy_score,
                    'fluency': result.fluency_score,
                    'completeness': result.completeness_score,
                    'prosody': result.prosody_score
                },
                'words': result.words
            }

            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)

            print(f"\n💾 Detailed results saved to: {args.output}")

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
