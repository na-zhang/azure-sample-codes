import os
import requests
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

endpoint = os.environ['AZURE_OPENAI_ENDPOINT']
api_key = os.environ['AZURE_OPENAI_API_KEY']

# 视频 ID
video_id = "video_6912bb4fc5f48190adbc13dd504c7861"

# REST API URL
download_url = f"{endpoint}openai/v1/videos/{video_id}/content"

# 请求头
headers = {
    "Authorization": f"Bearer {api_key}",
}

print(f"开始下载视频: {video_id}")
print(f"下载 URL: {download_url}")

try:
    # 发送 GET 请求下载视频
    response = requests.get(download_url, headers=headers, stream=True)
    
    # 检查响应状态
    if response.status_code == 200:
        # 生成输出文件名
        output_file = f"{video_id}.mp4"
        
        # 获取文件总大小（如果有）
        total_size = int(response.headers.get('content-length', 0))
        
        # 写入文件并显示进度
        downloaded = 0
        chunk_size = 8192
        
        with open(output_file, 'wb') as f:
            for chunk in response.iter_content(chunk_size=chunk_size):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    
                    # 显示进度
                    if total_size > 0:
                        progress = (downloaded / total_size) * 100
                        print(f"\r下载进度: {progress:.1f}% ({downloaded}/{total_size} bytes)", end='')
                    else:
                        print(f"\r已下载: {downloaded / (1024*1024):.2f} MB", end='')
        
        print(f"\n✅ 成功下载视频: {output_file}")
        file_size = os.path.getsize(output_file)
        print(f"📦 文件大小: {file_size / (1024*1024):.2f} MB")
        
    else:
        print(f"❌ 下载失败!")
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.text}")

except Exception as e:
    print(f"❌ 发生错误: {str(e)}")
    import traceback
    traceback.print_exc()