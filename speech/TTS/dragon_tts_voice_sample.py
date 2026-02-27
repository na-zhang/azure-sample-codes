"""
Personal Voice Sample Generator using Azure Dragon HD TTS
Chinese-English Mixed Teaching Scenario
"""

import os
import sys
from pathlib import Path
import azure.cognitiveservices.speech as speechsdk
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class DragonTTSVoiceSample:
    def __init__(self):
        """Initialize Azure Speech SDK with Dragon HD voice"""
        # Load credentials from environment variables
        self.speech_key = os.getenv('AZURE_SPEECH_KEY')
        self.speech_region = os.getenv('AZURE_SPEECH_REGION', 'eastus')

        if not self.speech_key:
            raise ValueError("AZURE_SPEECH_KEY environment variable not set")

        # Configure speech synthesis
        self.speech_config = speechsdk.SpeechConfig(
            subscription=self.speech_key,
            region=self.speech_region
        )

        # Use Chinese voice with HD quality
        # Dragon HD voices for Chinese: zh-CN-XiaoxiaoMultilingualNeural (supports English)
        self.speech_config.speech_synthesis_voice_name = "zh-CN-XiaoxiaoMultilingualNeural"

        # Set output format to high quality
        self.speech_config.set_speech_synthesis_output_format(
            speechsdk.SpeechSynthesisOutputFormat.Audio48Khz192KBitRateMonoMp3
        )

    def generate_teaching_sample(self, output_folder: str = "."):
        """Generate a Chinese-English mixed teaching scenario voice sample"""

        # Use current directory if not specified
        if output_folder == ".":
            output_folder = os.getcwd()

        # Create output folder if it doesn't exist
        Path(output_folder).mkdir(parents=True, exist_ok=True)

        # Teaching scenario text (Chinese mixed with English)
        teaching_text = """
        <speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='zh-CN'>
            <voice name='zh-CN-XiaoxiaoMultilingualNeural'>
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
            </voice>
        </speak>
        """

        # Generate timestamp for unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(output_folder, f"teaching_sample_{timestamp}.mp3")

        # Configure audio output
        audio_config = speechsdk.audio.AudioOutputConfig(filename=output_file)

        # Create speech synthesizer
        synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=self.speech_config,
            audio_config=audio_config
        )

        print(f"Generating voice sample with Dragon HD TTS...")
        print(f"Voice: {self.speech_config.speech_synthesis_voice_name}")
        print(f"Output file: {output_file}")

        # Synthesize speech
        result = synthesizer.speak_ssml_async(teaching_text).get()

        # Check result
        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            print(f"✓ Voice sample generated successfully!")
            print(f"✓ File saved to: {output_file}")
            return output_file
        elif result.reason == speechsdk.ResultReason.Canceled:
            cancellation_details = result.cancellation_details
            print(f"✗ Speech synthesis canceled: {cancellation_details.reason}")
            if cancellation_details.reason == speechsdk.CancellationReason.Error:
                print(f"✗ Error details: {cancellation_details.error_details}")
            raise Exception("Speech synthesis failed")

    def generate_custom_sample(self, text: str, output_filename: str = None, output_folder: str = "."):
        """Generate a custom voice sample with provided text"""

        if output_filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"custom_sample_{timestamp}.mp3"

        # Use current directory if not specified
        if output_folder == ".":
            output_folder = os.getcwd()

        output_file = os.path.join(output_folder, output_filename)

        # Wrap text in SSML if not already wrapped
        if not text.strip().startswith('<speak'):
            ssml_text = f"""
            <speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='zh-CN'>
                <voice name='zh-CN-XiaoxiaoMultilingualNeural'>
                    {text}
                </voice>
            </speak>
            """
        else:
            ssml_text = text

        audio_config = speechsdk.audio.AudioOutputConfig(filename=output_file)
        synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=self.speech_config,
            audio_config=audio_config
        )

        print(f"Generating custom voice sample...")
        result = synthesizer.speak_ssml_async(ssml_text).get()

        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            print(f"✓ Custom voice sample generated: {output_file}")
            return output_file
        else:
            raise Exception(f"Speech synthesis failed: {result.reason}")


def main():
    """Main function to generate voice samples"""

    print("=" * 60)
    print("Dragon HD TTS - Personal Voice Sample Generator")
    print("Chinese-English Mixed Teaching Scenario")
    print("=" * 60)
    print()

    try:
        # Create TTS instance
        tts = DragonTTSVoiceSample()

        # Check if custom text is provided as command-line argument
        if len(sys.argv) > 1:
            # User provided custom text
            custom_text = " ".join(sys.argv[1:])
            print(f"Generating custom text: {custom_text[:50]}...")
            output_file = tts.generate_custom_sample(custom_text)
        else:
            # Generate default teaching sample
            print("No custom text provided, generating default teaching sample...")
            print("Tip: Run with text argument for custom synthesis:")
            print("     python dragon_tts_voice_sample.py \"Your custom text here\"")
            print()
            output_file = tts.generate_teaching_sample()

        print()
        print("=" * 60)
        print("Voice sample generation completed!")
        print(f"Listen to your sample: {output_file}")
        print("=" * 60)

    except ValueError as e:
        print(f"✗ Configuration error: {e}")
        print()
        print("Please set up your Azure Speech credentials:")
        print("  export AZURE_SPEECH_KEY='your_key_here'")
        print("  export AZURE_SPEECH_REGION='your_region_here'")

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
