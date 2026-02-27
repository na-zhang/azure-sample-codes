# Sora Video Generation Scripts

Python helpers for driving Azure OpenAI's Sora video endpoints. The repo currently contains scripts for:

- Text‑to‑video generation (`sora2_t2v.py`)
- Image‑to‑video generation (`sora2_i2v.py`)
- Remixing an existing video (`sora2_remix.py`)

All scripts share the same environment configuration and are designed for quick CLI use.

## Prerequisites

- Python 3.9+
- Dependencies: `pip install -r requirements.txt` (or manually install `requests` and `python-dotenv`)
- `.env` file (or environment variables) containing  
  `AZURE_OPENAI_ENDPOINT=https://<your-endpoint>`  
  `AZURE_OPENAI_API_KEY=<your-key>`

## Common Usage Notes

1. Ensure the `video` directory exists or let the scripts create it automatically.
2. Running the scripts contacts the live Azure OpenAI endpoint; charges and quotas apply.
3. Each script streams download progress and stores the resulting MP4 in the chosen output folder.

## Text-To-Video (`sora2_t2v.py`)

Generates a fresh video from a text prompt.

### CLI Options

| Argument        | Default                                                                                                    | Description                                              |
|-----------------|------------------------------------------------------------------------------------------------------------|----------------------------------------------------------|
| `--prompt`      | `A beatiful girl running in the forest, sunlight ...`                                                      | Text prompt for generation                               |
| `--size`        | `1280*720`                                                                                                 | Resolution; `*` is normalized to `x` for the API         |
| `--duration`    | `4`                                                                                                        | Video length in seconds                                  |
| `--output-dir`  | `./video`                                                                                                  | Destination directory for the MP4                        |

### Example

```bash
python sora2_t2v.py \
  --prompt "Drone shot of neon city streets at night" \
  --size 1920*1080 \
  --duration 6 \
  --output-dir ./video/city
```

## Image-To-Video (`sora2_i2v.py`)

Animates a supplied PNG/JPEG while following the provided prompt. The script automatically picks the right content type for PNG/JPEG inputs.

### CLI Options

| Argument        | Default                                                                                                    | Description                                              |
|-----------------|------------------------------------------------------------------------------------------------------------|----------------------------------------------------------|
| `--input-image` | `./video/cartoon_libai01_resize.png`                                                                       | Path to the reference image                              |
| `--prompt`      | `以图片中的李白为主角…`                                                                                    | Guidance for how the image should animate                |
| `--size`        | `1280*720`                                                                                                 | Resolution; `*` is normalized to `x` for the API         |
| `--duration`    | `4`                                                                                                        | Video length in seconds                                  |
| `--output-dir`  | `./video`                                                                                                  | Destination folder for the MP4                           |

### Example

```bash
python sora2_i2v.py \
  --input-image ./assets/portrait.png \
  --prompt "Animate the portrait as she turns toward the camera, cherry blossoms falling" \
  --size 1080*1920 \
  --duration 5 \
  --output-dir ./video/i2v
```

## Video Remix (`sora2_remix.py`)

Creates a variation of an existing Sora video by applying a new prompt while keeping the motion/structure of the source.

### CLI Options

| Argument        | Default                                                                                                    | Description                                              |
|-----------------|------------------------------------------------------------------------------------------------------------|----------------------------------------------------------|
| `--video-id`    | `video_691b2edf2fcc8190b88d6bfe42384504`                                                                   | Source video to remix                                    |
| `--prompt`      | `Change the girl to a cartoon girl with big eyes and Pixar style, and add a cat running with her`          | Remix instructions                                       |
| `--output-dir`  | `./video`                                                                                                  | Destination directory for the remixed MP4                |

### Example

```bash
python sora2_remix.py \
  --video-id video_abcd1234 \
  --prompt "Keep the motion but change to a rainy cyberpunk alley scene" \
  --output-dir ./video/remixes
```

The script polls until the remix finishes, then downloads `video_remix_<id>.mp4` into the requested folder.

## Troubleshooting

- **401/403 errors**: confirm your endpoint URL, key, and deployment name (`sora-2` by default) are correct.
- **Long waits**: queued jobs will show a spinner; latency depends on Azure capacity.
- **Partial downloads**: rerun the script—the API will allow re-downloading finished jobs.
