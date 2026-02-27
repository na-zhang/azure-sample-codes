import os
import sys
import time
import argparse
import requests
from pathlib import Path
from dotenv import load_dotenv
 
load_dotenv(override=True)

# DEFAULT_PROMPT = 'A beatiful girl running in the forest, sunlight filtering through the trees, vibrant colors, detailed background, cinematic lighting, 4k resolution.'
DEFAULT_PROMPT = '真实写实风格，场景为一辆防暴车在广阔沙漠中高速奔腾，车身坚固、金属质感明显，后方拖曳炽烈火焰，扬起沙尘。镜头围绕车前端进行动态环绕拍摄，呈现速度与力量感，阳光强烈、沙漠色调金黄，背景空旷，整体氛围紧张、震撼，带有电影级质感。'
DEFAULT_SIZE = "1280*720"
DEFAULT_DURATION = 4
DEFAULT_OUTPUT_DIR = "./video"


def normalize_size(size_value: str) -> str:
    """Convert size separators like 1280*720 to the API-friendly 1280x720."""
    normalized = size_value.lower().replace('*', 'x')
    return normalized


parser = argparse.ArgumentParser(description="Generate a video via the Sora text-to-video API")
parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Text prompt used to synthesize the video")
parser.add_argument("--size", default=DEFAULT_SIZE, help="Video resolution, e.g. 1920x1080 (default 1280*720)")
parser.add_argument("--duration", type=int, default=DEFAULT_DURATION, help="Video duration in seconds (default 4)")
parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR, help="Directory to store the resulting video (default ./video)")
args = parser.parse_args()

prompt_text = args.prompt
size_value = normalize_size(args.size)
seconds_value = args.duration
output_dir = Path(args.output_dir).expanduser()
output_dir.mkdir(parents=True, exist_ok=True)

endpoint = os.environ['AZURE_OPENAI_ENDPOINT']
api_key = os.environ['AZURE_OPENAI_API_KEY']
deployment_name = "sora-2"
 
 
# API 基础 URL
base_url = f"{endpoint}/openai/v1"
 
# 请求头
headers = {
    "Authorization": f"Bearer {api_key}",
}
 
# # 图片文件路径
# image_path = Path("./doubao_car_small.jpg")
 
# # 检查文件是否存在
# if not image_path.exists():
#     print(f"❌ 图片文件不存在: {image_path}")
#     sys.exit(1)
 
# # 准备 multipart/form-data 数据
# files = {
#     'input_reference': (image_path.name, open(image_path, 'rb'), 'image/jpeg')
# }
 
 
print("开始创建视频...")
 
# 步骤 1: 创建视频生成任务
create_url = f"{base_url}/videos"
print(f"创建视频请求 URL: {create_url}")
 
data = {
    'model': deployment_name,
    'prompt': prompt_text,
    'size': size_value,
    'seconds': str(seconds_value)
}
 
try:
    # 发送创建请求
    # response = requests.post(create_url, headers=headers, files=files, data=data)
    response = requests.post(create_url, headers=headers,  json=data)
   
    if response.status_code != 200:
        print(f"❌ 创建视频失败: {response.status_code}")
        print(f"响应内容: {response.text}")
        sys.exit(1)
   
    video_data = response.json()
    video_id = video_data.get('id')
   
    print(f"✅ 视频创建成功: {video_id}")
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
               
                # 处理中状态：只显示等待动画，不显示百分比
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
        print(f"✅ 视频生成完成!")
        print(f"视频尺寸: {video_data.get('size')}")
        print(f"视频时长: {video_data.get('seconds')}秒")
       
        # 步骤 3: 下载视频内容
        print("\n开始下载视频...")
        download_url = f"{base_url}/videos/{video_id}/content"
        print(f"\n下载 URL: {download_url}")
    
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
 
finally:
    print("结束视频处理流程。")
    # # 关闭文件句柄
    # if 'files' in locals():
    #     for f in files.values():
    #         if hasattr(f[1], 'close'):
    #             f[1].close()
