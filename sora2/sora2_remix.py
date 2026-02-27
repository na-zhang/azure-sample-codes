import os
import sys
import time
import argparse
from pathlib import Path
import requests
from dotenv import load_dotenv

load_dotenv()

endpoint = os.environ['AZURE_OPENAI_ENDPOINT']
api_key = os.environ['AZURE_OPENAI_API_KEY']

DEFAULT_VIDEO_ID = "video_691b2edf2fcc8190b88d6bfe42384504"
DEFAULT_PROMPT = "Change the girl to a cartoon girl with big eyes and Pixar style, and add a cat running with her"
DEFAULT_OUTPUT_DIR = "./video"


parser = argparse.ArgumentParser(description="Remix an existing video using the Sora API.")
parser.add_argument("--video-id", default=DEFAULT_VIDEO_ID, help="ID of the source video to remix")
parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Remix prompt to apply to the source video")
parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR, help="Directory to save the remixed video")
args = parser.parse_args()

source_video_id = args.video_id
prompt_text = args.prompt
output_dir = Path(args.output_dir).expanduser()
output_dir.mkdir(parents=True, exist_ok=True)

# API 基础 URL
base_url = f"{endpoint}/openai/v1"

# 请求头
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

print("开始创建 Remix 视频...")

# 步骤 1: 创建 remix 任务
remix_url = f"{base_url}/videos/{source_video_id}/remix"

# 请求数据
data = {
    "prompt": prompt_text
}

try:
    # 发送 POST 请求创建 remix
    response = requests.post(remix_url, headers=headers, json=data)
    
    if response.status_code != 200:
        print(f"❌ 创建 Remix 失败: {response.status_code}")
        print(f"响应内容: {response.text}")
        sys.exit(1)
    
    video_data = response.json()
    video_id = video_data.get('id')
    
    print(f"✅ Remix 视频创建成功: {video_id}")
    print(f"源视频 ID: {source_video_id}")
    print(f"初始状态: {video_data.get('status')}")
    
    # 步骤 2: 轮询视频状态
    retrieve_url = f"{base_url}/videos/{video_id}"
    
    status = video_data.get('status')
    poll_count = 0
    was_queued = False
    
    while status in ("in_progress", "queued"):
        poll_count += 1
        
        # 获取视频状态
        response = requests.get(retrieve_url, headers=headers)
        
        if response.status_code == 200:
            video_data = response.json()
            status = video_data.get('status')
            
            if status == "queued":
                # 排队状态：只显示等待动画
                spinner = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
                spin_char = spinner[poll_count % len(spinner)]
                sys.stdout.write(f"\r⏸️  排队中 {spin_char} (已等待 {poll_count * 5} 秒)")
                sys.stdout.flush()
                was_queued = True
                
            elif status == "in_progress":
                # 如果之前是排队状态，先换行
                if was_queued:
                    sys.stdout.write("\n")
                    was_queued = False
                
                # 处理中状态：只显示等待动画
                spinner = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
                spin_char = spinner[poll_count % len(spinner)]
                sys.stdout.write(f"\r⏳ 处理中 {spin_char}")
                sys.stdout.flush()
        else:
            print(f"\n❌ 获取状态失败: {response.status_code}")
            print(f"响应: {response.text}")
            break
        
        # 等待时间，可以根据状态调整
        if status == "queued":
            time.sleep(5)  # 排队时等待时间长一些
        else:
            time.sleep(2)  # 处理中时更频繁检查
    
    # 移动到下一行
    sys.stdout.write("\n")
    
    # 检查最终状态
    if status == "completed":
        print(f"✅ Remix 视频生成完成!")
        print(f"视频尺寸: {video_data.get('size')}")
        print(f"视频时长: {video_data.get('seconds')}秒")
        print(f"源视频: {video_data.get('remixed_from_video_id')}")
        
        # 步骤 3: 下载视频内容
        print("\n开始下载视频...")
        download_url = f"{base_url}/videos/{video_id}/content"
        
        response = requests.get(download_url, headers=headers, stream=True)
        
        if response.status_code == 200:
            output_file = output_dir / f"video_remix_{video_id}.mp4"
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
        else:
            print(f"❌ 下载失败: {response.status_code}")
            print(f"响应内容: {response.text}")
    
    elif status == "failed":
        error_msg = video_data.get('error', '未知错误')
        print(f"❌ Remix 视频生成失败: {error_msg}")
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
