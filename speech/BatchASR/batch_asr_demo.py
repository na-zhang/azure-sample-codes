#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

import requests

try:
    from dotenv import load_dotenv  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    def load_dotenv(*_args: Any, **_kwargs: Any) -> bool:
        return False


ROOT_ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ROOT_ENV_PATH, override=False)


DEFAULT_BATCH_API_VERSION = os.getenv("AZURE_SPEECH_BATCH_API_VERSION", "v3.1")


@dataclass(frozen=True)
class SpeechCredentials:
    key: str
    region: str
    endpoint: Optional[str]
    api_version: str


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Missing `{name}`. Add it to `{ROOT_ENV_PATH}` or export it in your shell."
        )
    return value


def load_credentials() -> SpeechCredentials:
    return SpeechCredentials(
        key=_require_env("AZURE_SPEECH_KEY"),
        region=_require_env("AZURE_SPEECH_REGION"),
        endpoint=os.getenv("AZURE_SPEECH_ENDPOINT"),
        api_version=DEFAULT_BATCH_API_VERSION,
    )


def build_batch_base_url(credentials: SpeechCredentials) -> str:
    api_version = credentials.api_version.strip().lstrip("/")
    if credentials.endpoint:
        return f"{credentials.endpoint.rstrip('/')}/speechtotext/{api_version}"
    return f"https://{credentials.region}.api.cognitive.microsoft.com/speechtotext/{api_version}"


def _headers(credentials: SpeechCredentials) -> Dict[str, str]:
    return {
        "Ocp-Apim-Subscription-Key": credentials.key,
        "Content-Type": "application/json",
    }


def create_transcription(
    *,
    base_url: str,
    credentials: SpeechCredentials,
    content_urls: List[str],
    locale: str,
    display_name: str,
    word_timestamps: bool,
) -> str:
    url = f"{base_url}/transcriptions"
    payload: Dict[str, Any] = {
        "contentUrls": content_urls,
        "locale": locale,
        "displayName": display_name,
        "properties": {
            "wordLevelTimestampsEnabled": word_timestamps,
            "punctuationMode": "DictatedAndAutomatic",
        },
    }

    resp = requests.post(url, headers=_headers(credentials), json=payload, timeout=30)
    if resp.status_code not in (201, 202):
        raise RuntimeError(
            f"Create transcription failed: HTTP {resp.status_code}\n{resp.text}"
        )

    location = resp.headers.get("Location") or resp.headers.get("location")
    if location:
        return location

    try:
        body = resp.json()
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "Create transcription succeeded but response had no Location header and was not JSON."
        ) from exc

    transcription_url = body.get("self") or body.get("links", {}).get("self")
    if not transcription_url:
        raise RuntimeError(
            "Create transcription succeeded but could not find transcription URL in response."
        )
    return transcription_url


def get_transcription(
    *, credentials: SpeechCredentials, transcription_url: str
) -> Dict[str, Any]:
    resp = requests.get(transcription_url, headers=_headers(credentials), timeout=30)
    if resp.status_code != 200:
        raise RuntimeError(
            f"Get transcription failed: HTTP {resp.status_code}\n{resp.text}"
        )
    return resp.json()


def wait_for_completion(
    *,
    credentials: SpeechCredentials,
    transcription_url: str,
    poll_interval_s: float,
    timeout_s: float,
) -> Dict[str, Any]:
    start = time.time()
    last_status: Optional[str] = None

    while True:
        body = get_transcription(credentials=credentials, transcription_url=transcription_url)
        status = body.get("status")
        if status and status != last_status:
            print(f"Status: {status}")
            last_status = status

        if status in {"Succeeded", "Failed"}:
            return body

        if time.time() - start > timeout_s:
            raise TimeoutError(
                f"Timed out after {timeout_s:.0f}s waiting for transcription: {transcription_url}"
            )

        time.sleep(poll_interval_s)


def list_transcription_files(
    *, credentials: SpeechCredentials, transcription_url: str
) -> List[Dict[str, Any]]:
    url = f"{transcription_url.rstrip('/')}/files"
    resp = requests.get(url, headers=_headers(credentials), timeout=30)
    if resp.status_code != 200:
        raise RuntimeError(f"List files failed: HTTP {resp.status_code}\n{resp.text}")
    body = resp.json()
    return body.get("values") or body.get("value") or []


def download_json(url: str) -> Dict[str, Any]:
    resp = requests.get(url, timeout=60)
    if resp.status_code != 200:
        raise RuntimeError(f"Download failed: HTTP {resp.status_code}\n{resp.text}")
    return resp.json()


def extract_display_text(transcription_file_json: Dict[str, Any]) -> str:
    combined = transcription_file_json.get("combinedRecognizedPhrases") or []
    displays = [p.get("display", "") for p in combined if isinstance(p, dict)]
    displays = [t.strip() for t in displays if t and t.strip()]
    if displays:
        return "\n".join(displays)

    phrases = transcription_file_json.get("recognizedPhrases") or []
    out: List[str] = []
    for phrase in phrases:
        if not isinstance(phrase, dict):
            continue
        nbest = phrase.get("nBest") or []
        if not nbest or not isinstance(nbest, list) or not isinstance(nbest[0], dict):
            continue
        text = (nbest[0].get("display") or nbest[0].get("lexical") or "").strip()
        if text:
            out.append(text)
    return "\n".join(out)


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Azure Speech-to-text Batch Transcription demo (input is an HTTP/HTTPS audio URL)."
    )
    parser.add_argument(
        "--audio-url",
        required=True,
        help="HTTP/HTTPS URL of the audio file (must be accessible to Azure; e.g., a Blob SAS URL).",
    )
    language_group = parser.add_mutually_exclusive_group()
    language_group.add_argument(
        "--language",
        help="Language/locale like en-US, zh-CN (default: en-US).",
    )
    language_group.add_argument(
        "--locale",
        help="Alias for --language.",
    )
    parser.add_argument(
        "--display-name",
        default="BatchASR Demo",
        help="Display name for the transcription job.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).resolve().parent / "outputs"),
        help="Folder to write downloaded transcript files (default: ./outputs next to the script).",
    )
    parser.add_argument(
        "--poll-interval",
        type=float,
        default=5.0,
        help="Seconds between status checks (default: 5).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="Timeout in minutes (default: 30).",
    )
    parser.add_argument(
        "--word-timestamps",
        action="store_true",
        help="Enable word-level timestamps in batch output.",
    )
    return parser.parse_args(argv)


def _validate_audio_url(url: str) -> None:
    if not (url.startswith("http://") or url.startswith("https://")):
        raise ValueError("--audio-url must start with http:// or https://")


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    _validate_audio_url(args.audio_url)
    locale = (args.language or args.locale or "en-US").strip()

    credentials = load_credentials()
    base_url = build_batch_base_url(credentials)

    print(f"Using batch endpoint: {base_url}")
    print(f"Using .env: {ROOT_ENV_PATH}" if ROOT_ENV_PATH.exists() else "No root .env found.")

    transcription_url = create_transcription(
        base_url=base_url,
        credentials=credentials,
        content_urls=[args.audio_url],
        locale=locale,
        display_name=args.display_name,
        word_timestamps=args.word_timestamps,
    )
    print(f"Created transcription: {transcription_url}")

    result = wait_for_completion(
        credentials=credentials,
        transcription_url=transcription_url,
        poll_interval_s=args.poll_interval,
        timeout_s=args.timeout * 60.0,
    )

    if result.get("status") != "Succeeded":
        message = result.get("properties", {}).get("error", {}).get("message")
        raise RuntimeError(f"Transcription failed: {message or result}")

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    files = list_transcription_files(credentials=credentials, transcription_url=transcription_url)
    (out_dir / "job.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "files.json").write_text(json.dumps(files, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    transcript_texts: List[str] = []
    downloaded: List[Tuple[str, Path]] = []

    for item in files:
        if not isinstance(item, dict):
            continue
        kind = item.get("kind") or "Unknown"
        name = item.get("name") or f"{kind}.json"
        content_url = (item.get("links") or {}).get("contentUrl")
        if not content_url:
            continue
        data = download_json(content_url)
        safe_name = "".join(ch if ch.isalnum() or ch in "._- " else "_" for ch in str(name)).strip()
        path = out_dir / safe_name
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        downloaded.append((kind, path))

        if str(kind).lower() == "transcription":
            text = extract_display_text(data).strip()
            if text:
                transcript_texts.append(text)

    combined_text = "\n".join(t for t in transcript_texts if t).strip()
    if combined_text:
        (out_dir / "transcript.txt").write_text(combined_text + "\n", encoding="utf-8")
        print("\n--- Transcript (combined) ---")
        print(combined_text)
        print("--- End transcript ---\n")
    else:
        print("No transcript text found in downloaded files (check outputs/*.json).")

    print("Downloaded files:")
    for kind, path in downloaded:
        print(f"- {kind}: {path}")
    print(f"Output dir: {out_dir}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nCancelled.", file=sys.stderr)
        raise SystemExit(130)
