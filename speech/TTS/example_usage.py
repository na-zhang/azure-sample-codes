"""
Example usage of Dragon TTS Voice Sample Generator
"""

from dragon_tts_voice_sample import DragonTTSVoiceSample

def example_1_default_teaching_sample():
    """Generate the default Chinese-English teaching sample"""
    print("Example 1: Generating default teaching sample...")
    tts = DragonTTSVoiceSample()
    output_file = tts.generate_teaching_sample()
    print(f"Generated: {output_file}\n")


def example_2_custom_simple_text():
    """Generate a custom sample with simple text"""
    print("Example 2: Generating custom simple text...")
    tts = DragonTTSVoiceSample()

    custom_text = """
    欢迎学习编程！Welcome to programming!
    今天我们要学习Python。Today we'll learn Python.
    Let's get started! 让我们开始吧！
    """

    output_file = tts.generate_custom_sample(custom_text, "simple_lesson.mp3")
    print(f"Generated: {output_file}\n")


def example_3_advanced_ssml():
    """Generate a sample with advanced SSML features"""
    print("Example 3: Generating with advanced SSML...")
    tts = DragonTTSVoiceSample()

    ssml_text = """
    <speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='zh-CN'>
        <voice name='zh-CN-XiaoxiaoMultilingualNeural'>
            <prosody rate="+5%" pitch="+2%">
                同学们好！Hello students!
                <break time="500ms"/>
            </prosody>

            <prosody rate="-5%">
                现在让我慢一点说。Now let me speak slower.
                <break time="300ms"/>
            </prosody>

            <prosody pitch="+10%">
                重点来了！Here comes the important part!
                <break time="500ms"/>
            </prosody>

            <emphasis level="strong">Machine Learning</emphasis> 是非常重要的技术。
            <break time="500ms"/>

            请记住这些关键词：Remember these keywords:
            <break time="300ms"/>
            Neural Networks, 神经网络,
            <break time="200ms"/>
            Deep Learning, 深度学习,
            <break time="200ms"/>
            Artificial Intelligence, 人工智能。
            <break time="500ms"/>

            今天的课就到这里！That's all for today!
        </voice>
    </speak>
    """

    output_file = tts.generate_custom_sample(ssml_text, "advanced_lesson.mp3")
    print(f"Generated: {output_file}\n")


def example_4_math_lesson():
    """Generate a math teaching sample"""
    print("Example 4: Generating math lesson...")
    tts = DragonTTSVoiceSample()

    math_text = """
    <speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='zh-CN'>
        <voice name='zh-CN-XiaoxiaoMultilingualNeural'>
            今天我们学习数学。Today we'll learn mathematics.
            <break time="500ms"/>

            首先，Let's talk about algebra. 代数是什么呢？
            <break time="300ms"/>

            We use variables like <say-as interpret-as="characters">x</say-as> and
            <say-as interpret-as="characters">y</say-as> to represent unknown values.
            <break time="500ms"/>

            比如说，For example:
            <say-as interpret-as="characters">x</say-as> plus
            <say-as interpret-as="characters">y</say-as> equals ten.
            <break time="300ms"/>

            用中文就是：<say-as interpret-as="characters">x</say-as> 加
            <say-as interpret-as="characters">y</say-as> 等于 十。
            <break time="500ms"/>

            Do you understand? 你们明白了吗？
            <break time="300ms"/>

            Good job! 做得好！Keep practicing! 继续练习！
        </voice>
    </speak>
    """

    output_file = tts.generate_custom_sample(math_text, "math_lesson.mp3")
    print(f"Generated: {output_file}\n")


if __name__ == "__main__":
    print("=" * 60)
    print("Dragon HD TTS - Usage Examples")
    print("=" * 60)
    print()

    try:
        # Run examples
        example_1_default_teaching_sample()
        example_2_custom_simple_text()
        example_3_advanced_ssml()
        example_4_math_lesson()

        print("=" * 60)
        print("All examples completed!")
        print("Check the current directory for generated files")
        print("=" * 60)

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
