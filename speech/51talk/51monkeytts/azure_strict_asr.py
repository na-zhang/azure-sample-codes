#!/usr/bin/env python3
"""
Strict timestamp transcription via Azure Speech Services.

This script chunks a local audio file, runs Azure ASR with detailed output,
and emits a JSON transcript containing word-level timestamps aligned to the
original audio timeline.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import tempfile
import threading
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional, Tuple

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional dependency
    def load_dotenv(*_args, **_kwargs) -> bool:
        logging.debug("python-dotenv not installed; skipping .env loading")
        return False

try:
    import azure.cognitiveservices.speech as speechsdk  # type: ignore
except ImportError:  # pragma: no cover - delayed failure
    speechsdk = None  # type: ignore

try:
    from pydub import AudioSegment  # type: ignore
except ImportError:  # pragma: no cover - delayed failure
    AudioSegment = None  # type: ignore

TICKS_PER_MILLISECOND = 10_000  # Azure returns offsets in 100-ns units


@dataclass
class WordTimestamp:
    text: str
    start_ms: int
    end_ms: int
    duration_ms: int
    confidence: Optional[float]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert an audio file into text with strict word timestamps using Azure ASR."
    )
    parser.add_argument(
        "--input",
        "-i",
        required=True,
        help="Path to the source audio file (wav/mp3/mp4/m4a/flac).",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="strict_transcript.json",
        help="Destination JSON file for the transcript (default: strict_transcript.json).",
    )
    parser.add_argument(
        "--language",
        "-l",
        default=os.getenv("DEFAULT_LANGUAGE", "en-US"),
        help="BCP-47 language code (default: env DEFAULT_LANGUAGE or en-US).",
    )
    parser.add_argument(
        "--chunk-seconds",
        "-c",
        type=float,
        default=45.0,
        help="Maximum chunk length sent to Azure in seconds (default: 45).",
    )
    parser.add_argument(
        "--key",
        help="Azure Speech key (default: env AZURE_SPEECH_KEY).",
    )
    parser.add_argument(
        "--region",
        help="Azure Speech region (default: env AZURE_SPEECH_REGION).",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=("DEBUG", "INFO", "WARNING", "ERROR"),
        help="Logging verbosity (default: INFO).",
    )
    return parser.parse_args()


def load_credentials(key_arg: Optional[str], region_arg: Optional[str]) -> Tuple[str, str]:
    key = key_arg or os.getenv("AZURE_SPEECH_KEY")
    region = region_arg or os.getenv("AZURE_SPEECH_REGION")
    if not key or not region:
        raise RuntimeError(
            "Azure Speech credentials missing. Provide --key/--region or set "
            "AZURE_SPEECH_KEY and AZURE_SPEECH_REGION."
        )
    return key, region


def tick_to_ms(value: int) -> int:
    return int(value // TICKS_PER_MILLISECOND)


def chunk_audio(segment: AudioSegment, chunk_ms: int) -> List[Tuple[int, AudioSegment]]:
    """Return list of (offset_ms, chunk) tuples."""
    if chunk_ms <= 0:
        raise ValueError("chunk_ms must be > 0")
    chunks: List[Tuple[int, AudioSegment]] = []
    for offset in range(0, len(segment), chunk_ms):
        chunks.append((offset, segment[offset : offset + chunk_ms]))
    return chunks


def _fallback_timestamp_from_result(
    result: "speechsdk.SpeechRecognitionResult", chunk_offset_ms: int, text: str
) -> WordTimestamp:
    start = chunk_offset_ms + tick_to_ms(getattr(result, "offset", 0))
    duration = tick_to_ms(getattr(result, "duration", 0)) or len(text.split()) * 150
    return WordTimestamp(
        text=text,
        start_ms=start,
        end_ms=start + duration,
        duration_ms=duration,
        confidence=None,
    )


def recognize_chunk(
    speech_config: "speechsdk.SpeechConfig", chunk: AudioSegment, offset_ms: int
) -> Tuple[str, List[WordTimestamp]]:
    """Recognize a single chunk with continuous recognition."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        temp_path = Path(tmp.name)
    chunk.export(temp_path, format="wav")

    audio_config = speechsdk.AudioConfig(filename=str(temp_path))
    recognizer = speechsdk.SpeechRecognizer(
        speech_config=speech_config, audio_config=audio_config
    )

    texts: List[str] = []
    words: List[WordTimestamp] = []
    done = threading.Event()

    def handle_recognized(evt: "speechsdk.SpeechRecognitionEventArgs") -> None:
        result = evt.result
        if result.reason != speechsdk.ResultReason.RecognizedSpeech:
            return
        text = (result.text or "").strip()
        if text:
            texts.append(text)
        extracted = extract_words(result, offset_ms)
        if not extracted and text:
            extracted = [_fallback_timestamp_from_result(result, offset_ms, text)]
        words.extend(extracted)

    def handle_stop(_: object) -> None:
        done.set()

    recognizer.recognized.connect(handle_recognized)
    recognizer.session_stopped.connect(handle_stop)
    recognizer.canceled.connect(handle_stop)

    try:
        recognizer.start_continuous_recognition_async().get()
        timeout_s = max(5.0, len(chunk) / 1000.0 + 5.0)
        done.wait(timeout=timeout_s)
        recognizer.stop_continuous_recognition_async().get()
    except Exception:
        logging.exception("Continuous recognition failed for chunk at %sms", offset_ms)
    finally:
        temp_path.unlink(missing_ok=True)

    return " ".join(texts).strip(), words


def extract_words(result: "speechsdk.SpeechRecognitionResult", base_offset_ms: int) -> List[WordTimestamp]:
    words: List[WordTimestamp] = []
    raw_json = getattr(result, "json", None)
    if not raw_json:
        return words
    try:
        payload = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        logging.debug("Failed to parse detailed JSON: %s", exc)
        return words

    for candidate in payload.get("NBest", []):
        if not candidate.get("Words"):
            continue
        for word in candidate["Words"]:
            offset = tick_to_ms(int(word.get("Offset", 0)))
            duration = tick_to_ms(int(word.get("Duration", 0)))
            start = base_offset_ms + offset
            end = start + duration
            words.append(
                WordTimestamp(
                    text=word.get("Word", ""),
                    start_ms=start,
                    end_ms=end,
                    duration_ms=duration,
                    confidence=float(word["Confidence"]) if word.get("Confidence") is not None else None,
                )
            )
        break  # only need the top candidate for strict timestamps
    return words


def transcribe_audio(
    audio_path: Path,
    speech_config: "speechsdk.SpeechConfig",
    chunk_seconds: float,
) -> Tuple[str, List[WordTimestamp], int]:
    if AudioSegment is None:  # pragma: no cover - safeguarded earlier
        raise RuntimeError("pydub is required for audio chunking.")
    audio = AudioSegment.from_file(audio_path)
    chunk_ms = int(chunk_seconds * 1000)
    logging.info(
        "Loaded %s (%0.1fs, sr=%s), chunking into %0.1fs blocks",
        audio_path.name,
        len(audio) / 1000.0,
        audio.frame_rate,
        chunk_seconds,
    )
    all_words: List[WordTimestamp] = []
    text_parts: List[str] = []
    for idx, (offset_ms, chunk) in enumerate(chunk_audio(audio, chunk_ms)):
        logging.debug("Processing chunk %d at %sms", idx + 1, offset_ms)
        text, words = recognize_chunk(speech_config, chunk, offset_ms)
        if text:
            text_parts.append(text)
        all_words.extend(words)
    joined_text = " ".join(filter(None, text_parts)).strip()
    return joined_text, all_words, len(audio)


def main() -> None:
    load_dotenv()
    args = parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper()),
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    if speechsdk is None:
        raise RuntimeError(
            "azure-cognitiveservices-speech is not installed. "
            "Install dependencies via `pip install -r requirements.txt`."
        )
    if AudioSegment is None:
        raise RuntimeError(
            "pydub is not installed. Install dependencies via `pip install -r requirements.txt`."
        )

    audio_path = Path(args.input).expanduser().resolve()
    if not audio_path.exists():
        raise FileNotFoundError(f"Input audio not found: {audio_path}")

    key, region = load_credentials(args.key, args.region)

    speech_config = speechsdk.SpeechConfig(subscription=key, region=region)
    speech_config.speech_recognition_language = args.language
    speech_config.output_format = speechsdk.OutputFormat.Detailed
    if hasattr(speech_config, "request_word_level_timestamps"):
        speech_config.request_word_level_timestamps()

    text, words, duration_ms = transcribe_audio(audio_path, speech_config, args.chunk_seconds)

    transcript = {
        "audio_file": str(audio_path),
        "language": args.language,
        "duration_ms": duration_ms,
        "chunk_seconds": args.chunk_seconds,
        "text": text,
        "words": [asdict(word) for word in words],
    }

    output_path = Path(args.output).expanduser().resolve()
    output_path.write_text(json.dumps(transcript, indent=2, ensure_ascii=False))
    logging.info("Transcript saved to %s (%d words)", output_path, len(words))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as exc:
        logging.error("%s", exc)
        sys.exit(1)
