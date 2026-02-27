#!/usr/bin/env python3
"""
Regenerate an audio file from a transcript JSON while preserving original word timings.

Given `transcript.json` produced by azure_strict_asr.py (or a compatible schema),
this script re-synthesizes each word via Azure Neural TTS, time-stretches it to
match the recorded duration, and assembles the pieces onto a silent timeline so
the resulting WAV mirrors the original timestamps exactly.
"""
from __future__ import annotations

import argparse
import io
import json
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from xml.sax.saxutils import escape

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    def load_dotenv(*_args, **_kwargs) -> bool:
        logging.debug("python-dotenv not installed; skipping .env loading")
        return False

try:
    import azure.cognitiveservices.speech as speechsdk  # type: ignore
except ImportError:  # pragma: no cover
    speechsdk = None  # type: ignore

try:
    from pydub import AudioSegment  # type: ignore
except ImportError:  # pragma: no cover
    AudioSegment = None  # type: ignore

if speechsdk:
    SAMPLE_RATE_FORMAT_MAP: Dict[int, "speechsdk.SpeechSynthesisOutputFormat"] = {
        16000: speechsdk.SpeechSynthesisOutputFormat.Riff16Khz16BitMonoPcm,
        24000: speechsdk.SpeechSynthesisOutputFormat.Riff24Khz16BitMonoPcm,
        48000: speechsdk.SpeechSynthesisOutputFormat.Riff48Khz16BitMonoPcm,
    }
else:  # pragma: no cover
    SAMPLE_RATE_FORMAT_MAP = {}
DEFAULT_SAMPLE_RATE = 48000
DEFAULT_VOICE = "en-US-JennyNeural"  # Friendly public-facing female voice


@dataclass
class WordTiming:
    text: str
    start_ms: int
    end_ms: int
    duration_ms: int


@dataclass
class SegmentTiming:
    text: str
    start_ms: int
    end_ms: int
    words: List[WordTiming]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Recreate audio from transcript.json using Azure Neural TTS while keeping word timestamps."
    )
    parser.add_argument("--transcript", "-t", required=True, help="Path to transcript JSON with word timings.")
    parser.add_argument("--output", "-o", default="strict_tts.wav", help="Output WAV file path.")
    parser.add_argument("--voice", "-v", default=os.getenv("VOICE_NAME", DEFAULT_VOICE), help="Azure Neural TTS voice name.")
    parser.add_argument("--emotion", "-e", default=os.getenv("VOICE_EMOTION"), help="Optional speaking style/emotion (e.g. 'excited').")
    parser.add_argument("--sample-rate", "-r", type=int, default=int(os.getenv("OUTPUT_SAMPLE_RATE", DEFAULT_SAMPLE_RATE)),
                        help="Target sample rate for output WAV (16000, 24000, or 48000).")
    parser.add_argument("--pause-threshold", dest="pause_threshold", type=int, default=1000,
                        help="Minimum silence gap (ms) that triggers a new segment (default: 1000).")
    parser.add_argument("--gap-threshold", dest="pause_threshold", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--key", help="Azure Speech key (defaults to env AZURE_SPEECH_KEY).")
    parser.add_argument("--region", help="Azure Speech region (defaults to env AZURE_SPEECH_REGION).")
    parser.add_argument("--log-level", default="INFO", choices=("DEBUG", "INFO", "WARNING", "ERROR"),
                        help="Logging verbosity.")
    return parser.parse_args()


def load_credentials(key: Optional[str], region: Optional[str]) -> Tuple[str, str]:
    resolved_key = key or os.getenv("AZURE_SPEECH_KEY")
    resolved_region = region or os.getenv("AZURE_SPEECH_REGION")
    if not resolved_key or not resolved_region:
        raise RuntimeError("Missing Azure credentials; set AZURE_SPEECH_KEY/REGION or pass --key/--region.")
    return resolved_key, resolved_region


def read_transcript(path: Path) -> Tuple[List[WordTiming], int]:
    payload = json.loads(path.read_text())
    words_raw = payload.get("words", [])
    if not words_raw:
        raise ValueError("Transcript JSON does not contain a `words` list.")
    words: List[WordTiming] = []
    for entry in words_raw:
        words.append(
            WordTiming(
                text=str(entry.get("text", "")).strip(),
                start_ms=int(entry.get("start_ms", 0)),
                end_ms=int(entry.get("end_ms", 0)),
                duration_ms=int(entry.get("duration_ms", max(1, int(entry.get("end_ms", 0)) - int(entry.get("start_ms", 0))))),
            )
        )
    words.sort(key=lambda w: w.start_ms)
    last_end = max((w.end_ms for w in words), default=0)
    duration_ms = max(int(payload.get("duration_ms", 0)), last_end)
    return words, duration_ms


def build_segments(words: List[WordTiming], pause_threshold_ms: int) -> List[SegmentTiming]:
    """
    Group contiguous words into segments whenever a pause exceeds the threshold.

    The returned segments always start exactly at the first word's timestamp so
    overlaying them on the silent base timeline keeps alignment with the
    original transcript.
    """
    if not words:
        return []
    if pause_threshold_ms < 0:
        raise ValueError("pause_threshold_ms must be >= 0")

    segments: List[SegmentTiming] = []
    current: List[WordTiming] = [words[0]]
    for word in words[1:]:
        gap = word.start_ms - current[-1].end_ms
        if gap >= pause_threshold_ms:
            segments.append(_segment_from_words(current))
            current = [word]
        else:
            current.append(word)

    segments.append(_segment_from_words(current))
    return segments


def _segment_from_words(words: List[WordTiming]) -> SegmentTiming:
    text = " ".join(w.text for w in words).strip()
    start = words[0].start_ms
    end = words[-1].end_ms
    return SegmentTiming(text=text, start_ms=start, end_ms=end, words=list(words))


def infer_locale_from_voice(voice_name: str) -> str:
    """
    Best-effort guess of the locale portion from an Azure voice name.
    """
    if not voice_name:
        return "en-US"
    parts = voice_name.split("-")
    if len(parts) >= 2 and parts[0] and parts[1]:
        return f"{parts[0]}-{parts[1]}"
    return "en-US"


def build_emotional_ssml(text: str, voice_name: str, locale: str, emotion: str) -> str:
    safe_text = escape(text)
    safe_emotion = emotion.strip()
    return (
        '<speak version="1.0" '
        'xmlns="http://www.w3.org/2001/10/synthesis" '
        'xmlns:mstts="http://www.w3.org/2001/mstts" '
        f'xml:lang="{locale}">'
        f'<voice name="{voice_name}">'
        f'<mstts:express-as style="{safe_emotion}">'
        f"{safe_text}"
        "</mstts:express-as>"
        "</voice>"
        "</speak>"
    )


def trim_trailing_silence(audio: AudioSegment, silence_threshold_db: float = -45.0, chunk_size_ms: int = 10) -> AudioSegment:
    """Remove quiet tail portions so we only truncate silence when shortening."""
    if len(audio) == 0:
        return audio
    chunk = max(1, chunk_size_ms)
    end = len(audio)
    while end > 0:
        start = max(0, end - chunk)
        slice_ = audio[start:end]
        db = slice_.dBFS if slice_.dBFS != float("-inf") else -120.0
        if db > silence_threshold_db:
            break
        end = start
    if end == len(audio):
        return audio
    return audio[:end]


def fit_audio_to_duration(audio: AudioSegment, target_duration_ms: int) -> AudioSegment:
    """
    Align the clip with the transcript duration by trimming trailing silence
    or padding with silence; avoids time-stretching to preserve the voice.
    """
    if target_duration_ms <= 0:
        return AudioSegment.silent(duration=0, frame_rate=audio.frame_rate)  # type: ignore
    current_duration = len(audio)
    if current_duration == target_duration_ms:
        return audio
    if current_duration < target_duration_ms:
        return audio + AudioSegment.silent(duration=target_duration_ms - current_duration, frame_rate=audio.frame_rate)  # type: ignore

    trimmed = trim_trailing_silence(audio)
    trimmed_duration = len(trimmed)
    if trimmed_duration > target_duration_ms:
        trimmed = trimmed[:target_duration_ms]
    elif trimmed_duration < target_duration_ms:
        trimmed += AudioSegment.silent(duration=target_duration_ms - trimmed_duration, frame_rate=audio.frame_rate)  # type: ignore
    return trimmed


def pick_output_format(sample_rate: int) -> Tuple[int, "speechsdk.SpeechSynthesisOutputFormat"]:
    if speechsdk is None:
        raise RuntimeError("azure-cognitiveservices-speech is not installed.")
    if sample_rate not in SAMPLE_RATE_FORMAT_MAP or SAMPLE_RATE_FORMAT_MAP[sample_rate] is None:
        logging.warning("Unsupported sample rate %s; falling back to %s Hz.", sample_rate, DEFAULT_SAMPLE_RATE)
        sample_rate = DEFAULT_SAMPLE_RATE
    fmt = SAMPLE_RATE_FORMAT_MAP[sample_rate]
    if fmt is None:
        raise RuntimeError("Speech SDK output format map not initialized.")
    return sample_rate, fmt


def synthesize_text(
    synthesizer: "speechsdk.SpeechSynthesizer",
    text: str,
    voice_name: str,
    locale: str,
    emotion: Optional[str] = None,
) -> AudioSegment:
    if not text:
        return AudioSegment.silent(duration=0)  # type: ignore
    if emotion:
        ssml = build_emotional_ssml(text, voice_name=voice_name, locale=locale, emotion=emotion)
        result = synthesizer.speak_ssml_async(ssml).get()
    else:
        result = synthesizer.speak_text_async(text).get()
    if result.reason != speechsdk.ResultReason.SynthesizingAudioCompleted:
        details = speechsdk.CancellationDetails(result) if result.reason == speechsdk.ResultReason.Canceled else None
        raise RuntimeError(f"TTS failed for '{text}': {details or result.reason}")
    audio_data = bytes(result.audio_data)
    if not audio_data:
        raise RuntimeError(f"No audio data returned for '{text}'.")
    return AudioSegment.from_file(io.BytesIO(audio_data), format="wav")  # type: ignore


def assemble_audio(
    segments: List[SegmentTiming],
    synthesizer: "speechsdk.SpeechSynthesizer",
    total_ms: int,
    sample_rate: int,
    voice_name: str,
    locale: str,
    emotion: Optional[str],
) -> AudioSegment:
    if AudioSegment is None:
        raise RuntimeError("pydub is not installed.")
    if not segments:
        return AudioSegment.silent(duration=total_ms, frame_rate=sample_rate)  # type: ignore
    base = AudioSegment.silent(duration=total_ms, frame_rate=sample_rate).set_channels(1)  # type: ignore
    for segment in segments:
        logging.debug("Synthesizing segment '%s' at %sms", segment.text, segment.start_ms)
        seg_audio = synthesize_text(synthesizer, segment.text, voice_name=voice_name, locale=locale, emotion=emotion)
        if seg_audio.frame_rate != sample_rate:
            seg_audio = seg_audio.set_frame_rate(sample_rate)
        seg_audio = seg_audio.set_channels(1)
        target_duration = max(1, segment.end_ms - segment.start_ms)
        if len(seg_audio) != target_duration:
            logging.debug(
                "Adjusting segment '%s' tail from %sms to %sms via silence trim/pad.",
                segment.text,
                len(seg_audio),
                target_duration,
            )
            seg_audio = fit_audio_to_duration(seg_audio, target_duration)
        segment_start = segment.words[0].start_ms
        if segment_start != segment.start_ms:
            logging.debug(
                "Adjusting segment start from %sms to %sms to match transcript.", segment.start_ms, segment_start
            )
        base = base.overlay(seg_audio, position=max(0, segment_start))
    return base


def main() -> None:
    load_dotenv()
    args = parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper()),
        format="%(asctime)s | %(levelname)s | %(message)s",
    )
    if speechsdk is None:
        raise RuntimeError("azure-cognitiveservices-speech is not installed. Run `pip install -r requirements.txt`.")
    if AudioSegment is None:
        raise RuntimeError("pydub is not installed. Run `pip install -r requirements.txt`.")

    transcript_path = Path(args.transcript).expanduser().resolve()
    if not transcript_path.exists():
        raise FileNotFoundError(f"Transcript not found: {transcript_path}")

    key, region = load_credentials(args.key, args.region)
    sample_rate, output_format = pick_output_format(args.sample_rate)

    speech_config = speechsdk.SpeechConfig(subscription=key, region=region)
    voice_name = args.voice or DEFAULT_VOICE
    speech_config.speech_synthesis_voice_name = voice_name
    speech_config.set_speech_synthesis_output_format(output_format)
    synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=None)

    words, total_ms = read_transcript(transcript_path)
    segments = build_segments(words, args.pause_threshold)
    voice_locale = infer_locale_from_voice(voice_name)
    raw_emotion = (args.emotion or "").strip()
    normalized_emotion = "".join(ch for ch in raw_emotion if ch.isalnum() or ch in ("-", "_")).lower() or None
    logging.info(
        "Loaded %s words grouped into %s segments (pause threshold %sms), target duration %.2fs",
        len(words),
        len(segments),
        args.pause_threshold,
        total_ms / 1000,
    )
    if normalized_emotion:
        logging.info("Applying '%s' speaking style via Azure Neural TTS.", normalized_emotion)
    timeline = assemble_audio(
        segments,
        synthesizer,
        total_ms,
        sample_rate,
        voice_name=voice_name,
        locale=voice_locale,
        emotion=normalized_emotion,
    )

    output_path = Path(args.output).expanduser().resolve()
    timeline.export(output_path, format="wav")
    logging.info("Aligned TTS saved to %s", output_path)


if __name__ == "__main__":
    main()
