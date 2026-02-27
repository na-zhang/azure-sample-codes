import os
import sys
import time
import argparse
import subprocess
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

endpoint = os.environ['AZURE_OPENAI_ENDPOINT']
api_key = os.environ['AZURE_OPENAI_API_KEY']

DEFAULT_IMAGE_PATH = "./video/cartoon_libai01_resize.png"
DEFAULT_PROMPT = '''python sora2_i2v.py --input-image dragon.png --prompt "A dynamic 12-second 2D anime-style cinematic, 16:9 aspect ratio, highly polished.
Show a single white and dark gray armored dragon, standing on four legs, with a long tail, sharp white horn-blades sweeping back from its head, a row of pale plates along its spine, and a glowing cyan-blue mouth and throat. Keep the dragon’s design perfectly consistent with this description in every frame: no morphing, no costume changes.

[0–3s · WIDE SHOT – TAKEOFF]
Start with a wide shot of a rocky high plateau at dusk, soft blue light on the ground. The dragon stands in the center, wind blowing, clouds slowly moving. It lowers its body, claws digging into the rock, then powerfully jumps and spreads its limbs as energy flows to its legs. The camera slowly cranes upward as the dragon takes off into the sky, leaving small glowing blue trails from its mouth and horns.

[3–5s · CLOSE-UP – CHARGE]
Smooth cinematic cut to a close-up of the dragon’s head and upper neck as it flies. Its cyan-blue throat begins to glow brighter. Blue energy veins pulse along the neck plates. The dragon inhales, the inside of its mouth filling with swirling blue fire. Sparks and tiny embers of blue flame leak from between its teeth. The background sky darkens with storm clouds, bolts of faint blue lightning flashing behind it.

[5–7s · MID SHOT – AERIAL POWER-UP]
Cut to a medium side shot of the dragon flying through the stormy sky. A circular blue magic aura appears around its body, with rotating runes and energy rings. Its horns and back plates light up with bright cyan edges. The camera orbits slightly around the dragon, keeping it centered, making the charge feel intense and continuous.

[7–9s · WIDE SHOT – FLAME RELEASE & EXPLOSION]
Cut to a distant wide shot from behind the dragon, high above a valley below. The dragon suddenly throws its head forward and releases a massive beam of bright cyan-blue flame toward the ground. The flame roars downward like a focused dragon breath. When it hits the valley, there is a huge blue explosion: a sphere of energy expanding outward, shockwaves rippling through clouds and across the ground, debris and glowing fragments flying.

[9–11s · EXTREME WIDE – SCENE TRANSITION]
The camera pulls even farther back to an extreme long shot, showing the whole valley being illuminated by the blue blast. The explosion’s glow slowly fades, revealing a crater and glowing blue cracks across the land. Blue embers float in the air, giving a sense that the environment has changed dramatically after the skill.

[11–12s · CLOSE-UP – FINISHING POSE]
Smooth cut to a close-up low-angle shot on a new rocky ledge at the edge of the crater. The dragon lands in a powerful pose, chest forward, horns glowing faintly, blue fire still smoldering in its mouth. A few last blue flames drift from its jaws and dissolve into particles as the camera slowly pushes in toward its face.

Style: clean cel-shaded Japanese anime, vivid cyan-blue glow for all flames and energy, smooth 24 fps, dramatic lighting, subtle motion blur on fast movement, no extra characters, no on-screen text, seamless cinematic cuts between wide shots, close-ups, and long shots, very coherent and heroic."'''
DEFAULT_SIZE = "1280*720"
DEFAULT_DURATION = 4
DEFAULT_OUTPUT_DIR = "./video"
DEFAULT_LAST_FRAME_DIR = "./image"


def normalize_size(size_value: str) -> str:
    """Normalize friendly separators (e.g. 1280*720) to API format 1280x720."""
    return size_value.lower().replace("*", "x")


def detect_mime_type(image_path: Path) -> str:
    """Return an appropriate MIME type for png/jpg inputs."""
    suffix = image_path.suffix.lower()
    if suffix == ".png":
        return "image/png"
    if suffix in (".jpg", ".jpeg"):
        return "image/jpeg"
    return "application/octet-stream"


def extract_last_frame(video_path: Path, last_frame_dir: Path) -> None:
    """Extract the last frame of the video into last_frame_dir using ffmpeg."""
    last_frame_dir.mkdir(parents=True, exist_ok=True)
    output_frame = last_frame_dir / f"{video_path.stem}_last_frame.png"

    ffmpeg_cmd = [
        "ffmpeg",
        "-y",  # overwrite existing file
        "-sseof",
        "-1",
        "-i",
        str(video_path),
        "-frames:v",
        "1",
        str(output_frame),
    ]

    try:
        subprocess.run(
            ffmpeg_cmd,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        print(f"🖼️  最后一帧已保存: {output_frame}")
    except FileNotFoundError:
        print("❌ 未找到 ffmpeg，请先安装 ffmpeg 后再重试 (https://ffmpeg.org/)。")
    except subprocess.CalledProcessError as err:
        stderr_output = err.stderr.decode(errors="ignore") if err.stderr else ""
        print("❌ 提取最后一帧失败，ffmpeg 输出如下：")
        print(stderr_output or "(无输出)")


parser = argparse.ArgumentParser(description="Generate a video from a reference image using the Sora API, then capture its last frame.")
parser.add_argument("--input-image", default=DEFAULT_IMAGE_PATH, help="Path to the PNG/JPEG reference image")
parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Instructions applied when animating the image")
parser.add_argument("--size", default=DEFAULT_SIZE, help="Video resolution (e.g. 1920x1080, default 1280*720)")
parser.add_argument("--duration", type=int, default=DEFAULT_DURATION, help="Video duration in seconds")
parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR, help="Directory for the rendered video")
parser.add_argument("--last-frame-dir", default=DEFAULT_LAST_FRAME_DIR, help="Directory for saving the extracted last frame")
args = parser.parse_args()

image_path = Path(args.input_image).expanduser()
if not image_path.exists():
    print(f"❌ 图片文件不存在: {image_path}")
    sys.exit(1)

prompt_text = args.prompt
size_value = normalize_size(args.size)
seconds_value = args.duration
output_dir = Path(args.output_dir).expanduser()
output_dir.mkdir(parents=True, exist_ok=True)

last_frame_dir = Path(args.last_frame_dir).expanduser()
mime_type = detect_mime_type(image_path)

base_url = f"{endpoint}/openai/v1"
headers = {
    "Authorization": f"Bearer {api_key}",
}

print("开始创建视频...")
create_url = f"{base_url}/videos"

data = {
    'model': 'sora-2',
    'prompt': prompt_text,
    'size': size_value,
    'seconds': str(seconds_value)
}

try:
    with open(image_path, 'rb') as image_file:
        files = {
            'input_reference': (image_path.name, image_file, mime_type)
        }
        response = requests.post(create_url, headers=headers, files=files, data=data)

    if response.status_code != 200:
        print(f"❌ 创建视频失败: {response.status_code}")
        print(f"响应内容: {response.text}")
        sys.exit(1)

    video_data = response.json()
    video_id = video_data.get('id')

    print(f"✅ 视频创建成功: {video_id}")
    print(f"初始状态: {video_data.get('status')}")

    retrieve_url = f"{base_url}/videos/{video_id}"
    status = video_data.get('status')
    poll_count = 0
    was_queued = False

    while status in ("in_progress", "queued"):
        poll_count += 1
        response = requests.get(retrieve_url, headers=headers)

        if response.status_code == 200:
            video_data = response.json()
            status = video_data.get('status')

            if status == "queued":
                spinner = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
                spin_char = spinner[poll_count % len(spinner)]
                sys.stdout.write(f"\r⏸️  排队中 {spin_char} (已等待 {poll_count * 5} 秒)")
                sys.stdout.flush()
                was_queued = True

            elif status == "in_progress":
                if was_queued:
                    sys.stdout.write("\n")
                    was_queued = False

                spinner = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
                spin_char = spinner[poll_count % len(spinner)]
                sys.stdout.write(f"\r⏳ 处理中 {spin_char}")
                sys.stdout.flush()
        else:
            print(f"\n❌ 获取状态失败: {response.status_code}")
            print(f"响应: {response.text}")
            break

        if status == "queued":
            time.sleep(5)
        else:
            time.sleep(2)

    sys.stdout.write("\n")

    if status == "completed":
        print("✅ 视频生成完成!")
        print(f"视频尺寸: {video_data.get('size')}")
        print(f"视频时长: {video_data.get('seconds')}秒")

        print("\n开始下载视频...")
        download_url = f"{base_url}/videos/{video_id}/content"

        response = requests.get(download_url, headers=headers, stream=True)

        if response.status_code == 200:
            output_file = output_dir / f"{video_id}.mp4"
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0

            with open(output_file, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)

                        if total_size > 0:
                            download_progress = (downloaded / total_size) * 100
                            mb_downloaded = downloaded / (1024*1024)
                            mb_total = total_size / (1024*1024)
                            sys.stdout.write(f"\r下载进度: {download_progress:.1f}% ({mb_downloaded:.2f}/{mb_total:.2f} MB)")
                            sys.stdout.flush()
                        else:
                            sys.stdout.write(f"\r已下载: {downloaded / (1024*1024):.2f} MB")
                            sys.stdout.flush()

            print(f"\n✅ 视频已保存: {output_file}")
            print(f"📦 文件大小: {downloaded / (1024*1024):.2f} MB")

            extract_last_frame(output_file, last_frame_dir)
        else:
            print(f"❌ 下载失败: {response.status_code}")
            print(f"响应内容: {response.text}")

    elif status == "failed":
        error_msg = video_data.get('error', '未知错误')
        print(f"❌ 视频生成失败: {error_msg}")
        print(f"完整响应: {video_data}")
    else:
        print(f"⚠️  意外的状态: {status}")
        print(f"完整响应: {video_data}")

except KeyboardInterrupt:
    print("\n\n⚠️  用户中断")
    if 'video_id' in locals():
        print(f"视频 ID: {video_id}")
        print(f"你可以稍后使用此 ID 检查状态或下载视频")

except Exception as e:
    print(f"\n❌ 发生错误: {str(e)}")
    import traceback
    traceback.print_exc()
