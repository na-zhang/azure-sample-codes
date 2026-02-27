import os
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

endpoint = os.environ['AZURE_OPENAI_ENDPOINT']
api_key = os.environ['AZURE_OPENAI_API_KEY']

# API URL
list_url = f"{endpoint}/openai/v1/videos"

# 请求头
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

def format_timestamp(timestamp):
    """将时间戳转换为可读格式"""
    if timestamp:
        return datetime.fromtimestamp(timestamp).strftime('%m-%d %H:%M')
    return "N/A"

try:
    # 发送 GET 请求获取视频列表
    response = requests.get(list_url, headers=headers)
    
    if response.status_code != 200:
        print(f"❌ 获取视频列表失败: {response.status_code}")
        print(f"响应内容: {response.text}")
        exit(1)
    
    # 解析响应
    videos_response = response.json()
    videos = videos_response.get('data', [])
    
    if not videos:
        print("没有找到视频")
        exit(0)
    
    # 表格头部
    print("\n" + "=" * 190)
    print(f"{'序号':<4} {'视频ID':<35} {'状态':<12} {'尺寸':<12} {'时长':<6} {'进度':<6} {'创建时间':<14} {'完成时间':<14} {'过期时间':<14} {'混剪来源':<35}")
    print("=" * 190)
    
    # 状态表情符号
    status_map = {
        'completed': '✅ 完成',
        'failed': '❌ 失败', 
        'in_progress': '⏳ 处理中',
        'queued': '⏸️  排队中'
    }
    
    # 打印每个视频
    for idx, video in enumerate(videos, 1):
        status_display = status_map.get(video.get('status'), f"❓ {video.get('status')}")
        
        # 获取混剪来源ID
        remixed_from = video.get('remixed_from_video_id') or '-'
        
        print(f"{idx:<4} "
              f"{video.get('id', ''):<35} "
              f"{status_display:<12} "
              f"{video.get('size', ''):<12} "
              f"{video.get('seconds', '')}s{'':<3} "
              f"{video.get('progress', 0)}%{'':<3} "
              f"{format_timestamp(video.get('created_at')):<14} "
              f"{format_timestamp(video.get('completed_at')):<14} "
              f"{format_timestamp(video.get('expires_at')):<14} "
              f"{remixed_from:<35}")
    
    print("=" * 190)
    
    # 统计信息
    status_count = {}
    remixed_count = 0
    for video in videos:
        status = video.get('status')
        status_count[status] = status_count.get(status, 0) + 1
        if video.get('remixed_from_video_id'):
            remixed_count += 1
    
    print(f"\n📊 总计: {len(videos)} 个视频 | ", end="")
    print(" | ".join([f"{status_map.get(s, s)}: {c}" for s, c in status_count.items()]))
    print(f"   🎬 混剪视频: {remixed_count} 个")
    print()

except Exception as e:
    print(f"❌ 发生错误: {str(e)}")
    import traceback
    traceback.print_exc()