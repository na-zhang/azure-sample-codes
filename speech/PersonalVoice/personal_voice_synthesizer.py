"""
Personal Voice - Speech Synthesizer
Generate speech using your Personal Voice profile
"""

import os
import json
import azure.cognitiveservices.speech as speechsdk
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


class PersonalVoiceSynthesizer:
    def __init__(self, speaker_profile_id=None):
        """Initialize Personal Voice Synthesizer"""
        self.speech_key = os.getenv('AZURE_SPEECH_KEY')
        self.speech_region = os.getenv('AZURE_SPEECH_REGION', 'eastus')

        if not self.speech_key:
            raise ValueError("AZURE_SPEECH_KEY environment variable not set")

        # Load speaker profile ID from config if not provided
        if speaker_profile_id is None:
            config_path = Path("/home/zhangna/speech/personal_voice_config.json")
            if config_path.exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    speaker_profile_id = config.get('speaker_profile_id')
                    print(f"✓ Loaded speaker profile ID from config")
            else:
                raise ValueError(
                    "No speaker_profile_id provided and personal_voice_config.json not found. "
                    "Please run personal_voice_creator.py first."
                )

        self.speaker_profile_id = speaker_profile_id

        # Configure speech synthesis
        self.speech_config = speechsdk.SpeechConfig(
            subscription=self.speech_key,
            region=self.speech_region
        )

        # Set high quality output format
        self.speech_config.set_speech_synthesis_output_format(
            speechsdk.SpeechSynthesisOutputFormat.Audio48Khz192KBitRateMonoMp3
        )

    def synthesize(self, text, output_filename=None, use_ssml=True):
        """Synthesize speech using Personal Voice"""

        if output_filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"personal_voice_output_{timestamp}.mp3"

        output_path = Path("/home/zhangna/speech") / output_filename

        # Configure audio output
        audio_config = speechsdk.audio.AudioOutputConfig(filename=str(output_path))

        # Create speech synthesizer
        synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=self.speech_config,
            audio_config=audio_config
        )

        # Build SSML if needed
        if use_ssml and not text.strip().startswith('<speak'):
            ssml_text = self._build_ssml(text)
        else:
            ssml_text = text

        print(f"\n🎙️  Synthesizing speech with your Personal Voice...")
        print(f"   Output: {output_filename}")

        # Synthesize
        result = synthesizer.speak_ssml_async(ssml_text).get()

        # Check result
        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            file_size = output_path.stat().st_size / 1024
            print(f"✓ Speech synthesized successfully!")
            print(f"   File: {output_path}")
            print(f"   Size: {file_size:.1f} KB")
            return str(output_path)
        elif result.reason == speechsdk.ResultReason.Canceled:
            cancellation = result.cancellation_details
            print(f"✗ Speech synthesis canceled: {cancellation.reason}")
            if cancellation.reason == speechsdk.CancellationReason.Error:
                print(f"✗ Error: {cancellation.error_details}")
            raise Exception("Speech synthesis failed")

    def _build_ssml(self, text):
        """Build SSML with Personal Voice configuration"""

        # Personal Voice uses DragonLatestNeural with speaker profile
        ssml = f"""
        <speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis'
               xmlns:mstts='https://www.w3.org/2001/mstts' xml:lang='zh-CN'>
            <voice name='DragonLatestNeural'>
                <mstts:ttsembedding speakerProfileId='{self.speaker_profile_id}'>
                    <mstts:leadingsilence-exact value='0'/>
                    {text}
                </mstts:ttsembedding>
            </voice>
        </speak>
        """
        return ssml.strip()

    def generate_teaching_sample(self):
        """Generate a teaching scenario sample"""

        teaching_text = """
        <prosody rate="+0%" pitch="+0%">
            大家好，欢迎来到今天的英语课堂。
            <break time="500ms"/>
            Today, we're going to learn about artificial intelligence.
            <break time="500ms"/>
            人工智能，也就是 AI，是计算机科学的一个重要分支。
            <break time="500ms"/>
            Let me explain the concept of machine learning.
            <break time="300ms"/>
            机器学习是让计算机从数据中学习的技术。
            <break time="500ms"/>
            For example, when you use a translation app, that's machine learning at work.
            <break time="500ms"/>
            现在，让我们看一个实际的例子。
            <break time="300ms"/>
            Neural networks are inspired by the human brain.
            <break time="500ms"/>
            这些神经网络可以识别图像、理解语言，甚至生成文本。
            <break time="500ms"/>
            Remember, practice makes perfect!
            <break time="300ms"/>
            请大家课后多多练习，下节课见！
        </prosody>
        """

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return self.synthesize(
            teaching_text,
            output_filename=f"teaching_sample_personal_{timestamp}.mp3"
        )

    def generate_custom_sample(self, text, output_filename=None):
        """Generate custom speech sample"""
        return self.synthesize(text, output_filename)


def main():
    """Main function to synthesize speech"""

    print("\n" + "="*60)
    print("Azure Personal Voice - Speech Synthesizer")
    print("="*60)

    try:
        # Initialize synthesizer
        synthesizer = PersonalVoiceSynthesizer()

        print(f"\n🔑 Using Speaker Profile ID: {synthesizer.speaker_profile_id}")

        # Menu
        print("\n" + "="*60)
        print("Choose an option:")
        print("  1. Generate teaching scenario sample (default)")
        print("  2. Enter custom text")
        print("="*60)

        choice = input("\nEnter choice (1 or 2, default=1): ").strip()

        if choice == "2":
            print("\n📝 Enter your text (Chinese-English mixed supported)")
            print("   (Press Enter twice when done):\n")

            lines = []
            while True:
                line = input()
                if line == "" and lines and lines[-1] == "":
                    break
                lines.append(line)

            custom_text = "\n".join(lines[:-1])  # Remove last empty line

            if not custom_text.strip():
                print("✗ No text entered, using default teaching sample")
                output_file = synthesizer.generate_teaching_sample()
            else:
                output_file = synthesizer.generate_custom_sample(custom_text)
        else:
            # Generate default teaching sample
            output_file = synthesizer.generate_teaching_sample()

        print("\n" + "="*60)
        print("✓ SPEECH SYNTHESIS COMPLETED!")
        print("="*60)
        print(f"\n🔊 Your personal voice sample:")
        print(f"   {output_file}")
        print("\n" + "="*60)

    except ValueError as e:
        print(f"\n✗ Configuration error: {e}")
        print("\nPlease ensure:")
        print("  1. AZURE_SPEECH_KEY is set in .env file")
        print("  2. personal_voice_config.json exists (run personal_voice_creator.py)")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
