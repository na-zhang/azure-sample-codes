"""
Personal Voice - Audio Recorder
Record consent statement and voice samples for Azure Personal Voice
"""

import pyaudio
import wave
import os
from datetime import datetime
from pathlib import Path

class PersonalVoiceRecorder:
    def __init__(self, output_folder="/home/zhangna/speech"):
        """Initialize audio recorder for Personal Voice"""
        self.output_folder = Path(output_folder)
        self.output_folder.mkdir(parents=True, exist_ok=True)

        # Audio settings (matching Azure requirements)
        self.format = pyaudio.paInt16  # 16-bit
        self.channels = 1  # Mono
        self.rate = 16000  # 16kHz
        self.chunk = 1024

        self.audio = pyaudio.PyAudio()

    def record_audio(self, duration_seconds, output_filename):
        """Record audio for specified duration"""

        output_path = self.output_folder / output_filename

        print(f"\n{'='*60}")
        print(f"Recording: {output_filename}")
        print(f"Duration: {duration_seconds} seconds")
        print(f"{'='*60}")
        print("\n🎤 Recording will start in 3 seconds...")
        print("3...")
        import time
        time.sleep(1)
        print("2...")
        time.sleep(1)
        print("1...")
        time.sleep(1)
        print("🔴 RECORDING NOW! Speak clearly...\n")

        # Open audio stream
        stream = self.audio.open(
            format=self.format,
            channels=self.channels,
            rate=self.rate,
            input=True,
            frames_per_buffer=self.chunk
        )

        frames = []

        # Record audio
        for i in range(0, int(self.rate / self.chunk * duration_seconds)):
            data = stream.read(self.chunk)
            frames.append(data)

            # Show progress
            elapsed = (i * self.chunk) / self.rate
            remaining = duration_seconds - elapsed
            if int(elapsed) % 5 == 0 and i > 0:
                print(f"⏱️  {remaining:.0f} seconds remaining...")

        print("\n✓ Recording completed!")

        # Stop and close stream
        stream.stop_stream()
        stream.close()

        # Save audio file
        with wave.open(str(output_path), 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(self.audio.get_sample_size(self.format))
            wf.setframerate(self.rate)
            wf.writeframes(b''.join(frames))

        print(f"✓ Saved to: {output_path}")
        print(f"✓ File size: {output_path.stat().st_size / 1024:.1f} KB\n")

        return str(output_path)

    def record_consent_statement(self):
        """Record the required consent statement"""

        consent_text = """
⚠️  请按照以下AZURE官方准确模板朗读同意声明：

"我（填入你的姓名）确认我的声音将会被（填入公司名称）使用于创建合成版本语音。"

示例：如果您的姓名是"张娜"，公司名称是"个人"，您应该说：
"我张娜确认我的声音将会被个人使用于创建合成版本语音。"

英文版本（locale=en-US）：
"I [state your first and last name] am aware that recordings of my voice
will be used by [state the name of the company] to create and use
a synthetic version of my voice."

⚠️  重要：必须使用上述EXACT官方模板，否则Azure会拒绝！
        """

        print("\n" + "="*60)
        print("CONSENT STATEMENT RECORDING")
        print("="*60)
        print(consent_text)
        print("="*60)

        input("\n按 Enter 键开始录制同意声明（建议15-20秒）...")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        consent_file = f"consent_statement_{timestamp}.wav"

        return self.record_audio(20, consent_file)

    def record_voice_samples(self, num_samples=3, duration_per_sample=30):
        """Record multiple voice samples for training"""

        sample_texts = [
            """
样本 1 - 教学介绍（中英混合）：

"大家好，欢迎来到今天的课程。Today we will learn about
artificial intelligence and machine learning. 人工智能
是计算机科学的重要分支。Let's explore how neural networks
work together to solve complex problems. 神经网络可以处理
各种复杂的任务。"
            """,
            """
样本 2 - 技术讲解（中英混合）：

"现在让我们深入了解深度学习。Deep learning uses multiple
layers to learn patterns. 每一层都会学习不同级别的特征。
For example, in image recognition, 第一层可能识别边缘，
而deeper layers识别更复杂的形状。This hierarchical learning
is what makes deep learning so powerful. 这就是深度学习的力量所在。"
            """,
            """
样本 3 - 实践指导（中英混合）：

"让我们看一个实际的例子。Let's look at a practical example.
当你使用翻译软件时，that's machine learning at work.
机器学习算法分析millions of examples来学习语言模式。
The more data we provide, 模型的准确性就越高。Remember,
practice makes perfect. 多多练习才能掌握这些概念。"
            """
        ]

        recorded_files = []

        print("\n" + "="*60)
        print(f"VOICE SAMPLE RECORDING - {num_samples} samples")
        print("="*60)

        for i in range(min(num_samples, len(sample_texts))):
            print(f"\n{sample_texts[i]}")
            print("="*60)

            input(f"\n按 Enter 键开始录制样本 {i+1}/{num_samples}...")

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            sample_file = f"voice_sample_{i+1}_{timestamp}.wav"

            recorded_file = self.record_audio(duration_per_sample, sample_file)
            recorded_files.append(recorded_file)

        return recorded_files

    def close(self):
        """Clean up audio resources"""
        self.audio.terminate()


def main():
    """Main function to record consent and voice samples"""

    print("\n" + "="*60)
    print("Azure Personal Voice - Audio Recording Tool")
    print("="*60)
    print("\n📋 Requirements:")
    print("  - Quiet environment")
    print("  - Good quality microphone")
    print("  - Clear pronunciation")
    print("  - Natural speaking pace")
    print("\n" + "="*60)

    recorder = PersonalVoiceRecorder()

    try:
        # Record consent statement
        print("\n1️⃣  First, we need to record your consent statement")
        consent_file = recorder.record_consent_statement()

        # Record voice samples
        print("\n2️⃣  Now, let's record your voice samples")
        print("    (These will be used to create your personal voice)")
        sample_files = recorder.record_voice_samples(num_samples=3, duration_per_sample=30)

        # Summary
        print("\n" + "="*60)
        print("✓ RECORDING COMPLETED!")
        print("="*60)
        print(f"\n📁 Consent file:")
        print(f"   {consent_file}")
        print(f"\n📁 Voice samples:")
        for i, file in enumerate(sample_files, 1):
            print(f"   {i}. {file}")

        print("\n" + "="*60)
        print("Next steps:")
        print("1. Review your recordings")
        print("2. Use personal_voice_creator.py to upload and create your voice")
        print("3. Generate speech with personal_voice_synthesizer.py")
        print("="*60)

    except KeyboardInterrupt:
        print("\n\n⚠️  Recording cancelled by user")
    except Exception as e:
        print(f"\n\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        recorder.close()


if __name__ == "__main__":
    main()
