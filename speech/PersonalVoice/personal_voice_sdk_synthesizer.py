"""
Personal Voice Synthesizer using Azure Speech SDK
Direct approach without project creation - works if you already have speaker profile
"""

import os
import azure.cognitiveservices.speech as speechsdk
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


class DirectPersonalVoiceSynthesizer:
    def __init__(self):
        """Initialize Personal Voice Synthesizer using Speech SDK"""
        self.speech_key = os.getenv('AZURE_SPEECH_KEY')
        self.speech_region = os.getenv('AZURE_SPEECH_REGION', 'westus2')

        if not self.speech_key:
            raise ValueError("AZURE_SPEECH_KEY environment variable not set")

        # Configure speech synthesis
        self.speech_config = speechsdk.SpeechConfig(
            subscription=self.speech_key,
            region=self.speech_region
        )

        # Set high quality output format
        self.speech_config.set_speech_synthesis_output_format(
            speechsdk.SpeechSynthesisOutputFormat.Audio48Khz192KBitRateMonoMp3
        )

        print(f"✓ Initialized Speech SDK")
        print(f"  Region: {self.speech_region}")

    def test_basic_synthesis(self, output_filename="test_basic.mp3"):
        """Test basic TTS to verify SDK works"""

        output_path = Path("/home/zhangna/speech") / output_filename

        # Use a standard Chinese voice first to test
        self.speech_config.speech_synthesis_voice_name = "zh-CN-XiaoxiaoMultilingualNeural"

        audio_config = speechsdk.audio.AudioOutputConfig(filename=str(output_path))
        synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=self.speech_config,
            audio_config=audio_config
        )

        text = "你好！Hello! 这是一个测试。This is a test."

        print(f"\n🔊 Testing basic synthesis...")
        result = synthesizer.speak_text_async(text).get()

        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            print(f"✓ Basic synthesis works!")
            print(f"  Output: {output_path}")
            return True
        else:
            print(f"✗ Basic synthesis failed: {result.reason}")
            if result.reason == speechsdk.ResultReason.Canceled:
                cancellation = result.cancellation_details
                print(f"  Error: {cancellation.error_details}")
            return False

    def synthesize_with_voice_profile(self, speaker_profile_id, text, output_filename):
        """Synthesize using personal voice with speaker profile ID"""

        output_path = Path("/home/zhangna/speech") / output_filename

        # Build SSML with personal voice
        ssml = f"""
        <speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis'
               xmlns:mstts='https://www.w3.org/2001/mstts' xml:lang='zh-CN'>
            <voice name='DragonLatestNeural'>
                <mstts:ttsembedding speakerProfileId='{speaker_profile_id}'>
                    <mstts:leadingsilence-exact value='0'/>
                    {text}
                </mstts:ttsembedding>
            </voice>
        </speak>
        """

        audio_config = speechsdk.audio.AudioOutputConfig(filename=str(output_path))
        synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=self.speech_config,
            audio_config=audio_config
        )

        print(f"\n🎙️  Synthesizing with personal voice...")
        print(f"   Speaker Profile ID: {speaker_profile_id}")

        result = synthesizer.speak_ssml_async(ssml).get()

        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            print(f"✓ Synthesis completed!")
            print(f"  Output: {output_path}")
            return str(output_path)
        elif result.reason == speechsdk.ResultReason.Canceled:
            cancellation = result.cancellation_details
            print(f"✗ Synthesis canceled: {cancellation.reason}")
            print(f"  Error: {cancellation.error_details}")
            raise Exception(f"Synthesis failed: {cancellation.error_details}")


def main():
    """Main function"""

    print("=" * 60)
    print("Personal Voice - Direct SDK Synthesizer")
    print("=" * 60)

    try:
        synthesizer = DirectPersonalVoiceSynthesizer()

        # Test basic synthesis first
        if not synthesizer.test_basic_synthesis():
            print("\n✗ Basic synthesis failed. Check your credentials and region.")
            return

        print("\n" + "=" * 60)
        print("Personal Voice Status Check")
        print("=" * 60)

        print("""
\n⚠️  IMPORTANT INFORMATION:

Based on the error you encountered, it appears that:

1. ❌ Personal Voice feature is NOT available in your current setup

   Possible reasons:
   - Your region (westus2) may not support Personal Voice
   - Your subscription doesn't have Personal Voice access approved
   - Personal Voice might require a different API version or approach

2. ✅ Standard Neural TTS DOES work (as shown in the test above)

3. 📋 What you CAN do:

   Option A: Use Standard Multilingual TTS (Available Now)
   ------------------------------------------------
   - Voice: zh-CN-XiaoxiaoMultilingualNeural
   - Supports: Chinese + English code-mixing
   - Quality: High (but not YOUR voice)
   - Access: Immediate, no approval needed

   ✓ This works right now! Run: python dragon_tts_voice_sample.py

   Option B: Wait for Personal Voice Access
   ----------------------------------------
   - Apply at: https://aka.ms/customneural
   - Wait for approval (1-7 days)
   - Requires supported region (eastus, westeurope, southeastasia)
   - Creates YOUR voice clone

   Option C: Try Different Region
   ------------------------------
   - Change .env: AZURE_SPEECH_REGION=eastus
   - Re-run personal_voice_creator.py
   - May work if Personal Voice is region-specific

4. 🔍 Recommended Next Steps:

   a) Run diagnostic: python check_personal_voice_access.py
   b) Check Azure Portal for Personal Voice feature availability
   c) Verify your Speech resource tier (needs S0, not F0)
   d) Consider using standard TTS for now

5. 💡 Alternative Solution:

   You can use the high-quality standard voices for teaching:
   - zh-CN-XiaoxiaoMultilingualNeural (Female, warm)
   - zh-CN-YunxiNeural (Male, friendly)
   - Both support Chinese-English code-mixing
   - Already available in: dragon_tts_voice_sample.py

        """)

        choice = input("\nWould you like to generate a sample with standard TTS now? (y/n): ").strip().lower()

        if choice == 'y':
            print("\n📝 Enter your text (Chinese-English mixed):")
            print("   (Press Enter twice when done)\n")

            lines = []
            while True:
                line = input()
                if line == "" and lines and lines[-1] == "":
                    break
                lines.append(line)

            text = "\n".join(lines[:-1])

            if text.strip():
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_file = f"teaching_standard_tts_{timestamp}.mp3"

                # Use basic synthesis with standard voice
                synthesizer.speech_config.speech_synthesis_voice_name = "zh-CN-XiaoxiaoMultilingualNeural"

                audio_config = speechsdk.audio.AudioOutputConfig(
                    filename=f"/home/zhangna/speech/{output_file}"
                )

                tts_synthesizer = speechsdk.SpeechSynthesizer(
                    speech_config=synthesizer.speech_config,
                    audio_config=audio_config
                )

                result = tts_synthesizer.speak_text_async(text).get()

                if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                    print(f"\n✓ Generated: /home/zhangna/speech/{output_file}")
                else:
                    print(f"\n✗ Generation failed")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
