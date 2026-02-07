import os
import uuid
import yt_dlp
import ffmpeg
from typing import Optional, Dict, Any, Tuple

from config.settings import settings


class YTDownloader:
    """YouTube下载器"""
    
    def __init__(self):
        self.storage_path = settings.storage_path
        self.max_file_size = settings.max_file_size
    
    def download_video(self, url: str, quality: Optional[str] = None) -> Tuple[str, str]:
        """
        下载视频并转换为MP4格式
        
        Args:
            url: 视频URL
            quality: 视频质量，如 "720p", "1080p"
        
        Returns:
            Tuple[str, str]: (文件路径, 文件名)
        """
        # 生成唯一文件名
        file_id = str(uuid.uuid4())
        filename = f"{file_id}.mp4"
        filepath = os.path.join(self.storage_path, filename)
        
        # 配置yt-dlp选项，优化B站支持
        ydl_opts = {
            'format': self._get_video_format(quality),
            'outtmpl': filepath,
            'merge_output_format': 'mp4',
            'quiet': True,
            'no_warnings': True,
            'socket_timeout': 30,
            'retries': 3,
            'fragment_retries': 3,
            'ignoreerrors': False,
            # 优化B站支持
            'extractor_args': {
                'bilibili': {
                    # 如果有B站cookie文件，可以添加 'cookie_file': 'bilibili_cookies.txt',
                }
            },
            'headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Cache-Control': 'max-age=0',
            },
        }
        
        # 下载视频
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(url, download=True)
            
            # 检查文件是否存在
            if not os.path.exists(filepath):
                raise ValueError("Failed to download video: File not found")
            
            # 检查文件大小
            if os.path.getsize(filepath) > self.max_file_size:
                os.remove(filepath)
                raise ValueError(f"File size exceeds the maximum allowed size of {self.max_file_size / (1024 * 1024 * 1024):.2f}GB")
        
        return filepath, filename
    
    def extract_audio(self, url: str) -> Tuple[str, str]:
        """
        从视频中提取音频并转换为MP3格式
        
        Args:
            url: 视频URL
        
        Returns:
            Tuple[str, str]: (文件路径, 文件名)
        """
        # 生成唯一文件名
        file_id = str(uuid.uuid4())
        temp_video_file = os.path.join(self.storage_path, f"{file_id}_temp.mp4")
        audio_filename = f"{file_id}.mp3"
        audio_filepath = os.path.join(self.storage_path, audio_filename)
        
        # 配置yt-dlp选项，使用与视频下载相同的优化设置
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': temp_video_file,
            'quiet': True,
            'no_warnings': True,
            'socket_timeout': 30,
            'retries': 3,
            'fragment_retries': 3,
            'ignoreerrors': False,
            # 优化B站支持
            'extractor_args': {
                'bilibili': {
                    'cookie_file': 'bilibili_cookies.txt',  # 可以通过浏览器导出B站cookie文件
                }
            },
            'headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Cache-Control': 'max-age=0',
            },
        }
        
        try:
            # 下载视频
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.extract_info(url, download=True)
            
            # 检查文件是否存在
            if not os.path.exists(temp_video_file):
                raise ValueError("Failed to download audio source: File not found")
            
            # 检查文件大小
            if os.path.getsize(temp_video_file) > self.max_file_size:
                os.remove(temp_video_file)
                raise ValueError(f"File size exceeds the maximum allowed size of {self.max_file_size / (1024 * 1024 * 1024):.2f}GB")
            
            # 提取音频并转换为MP3
            (
                ffmpeg
                .input(temp_video_file)
                .output(audio_filepath, format='mp3', acodec='libmp3lame', ab='192k')
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            
            # 检查音频文件是否存在
            if not os.path.exists(audio_filepath):
                raise ValueError("Failed to extract audio: Output file not found")
                
        finally:
            # 删除临时视频文件
            if os.path.exists(temp_video_file):
                os.remove(temp_video_file)
        
        return audio_filepath, audio_filename
    
    def download_thumbnail(self, url: str) -> Tuple[str, str]:
        """
        下载视频缩略图
        
        Args:
            url: 视频URL
        
        Returns:
            Tuple[str, str]: (文件路径, 文件名)
        """
        # 生成唯一文件名
        file_id = str(uuid.uuid4())
        thumbnail_filename = f"{file_id}.jpg"
        thumbnail_filepath = os.path.join(self.storage_path, thumbnail_filename)
        
        # 使用yt-dlp下载缩略图，使用与视频下载相同的优化设置
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'outtmpl': thumbnail_filepath.rsplit('.', 1)[0],  # 不包含扩展名
            'skip_download': True,  # 跳过视频下载
            'writethumbnail': True,  # 只下载缩略图
            'socket_timeout': 30,
            'retries': 3,
            'fragment_retries': 3,
            'ignoreerrors': False,
            # 优化B站支持
            'extractor_args': {
                'bilibili': {
                    'cookie_file': 'bilibili_cookies.txt',  # 可以通过浏览器导出B站cookie文件
                }
            },
            'headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Cache-Control': 'max-age=0',
            },
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        
        # 检查文件是否存在，如果不存在可能需要重命名
        if not os.path.exists(thumbnail_filepath):
            # 检查是否有其他扩展名的缩略图文件
            for ext in ['.jpg', '.png', '.webp', '.jpeg']:
                possible_path = thumbnail_filepath.rsplit('.', 1)[0] + ext
                if os.path.exists(possible_path):
                    # 重命名为.jpg格式
                    os.rename(possible_path, thumbnail_filepath)
                    break
            else:
                # 列出storage目录中的所有文件，查看是否有下载的缩略图
                import glob
                storage_files = glob.glob(os.path.join(self.storage_path, f"{file_id}*"))
                if storage_files:
                    raise ValueError(f"Failed to find thumbnail file. Downloaded files: {storage_files}")
                else:
                    raise ValueError("Failed to download thumbnail")
        
        return thumbnail_filepath, thumbnail_filename
    
    def _get_video_format(self, quality: Optional[str]) -> str:
        """
        根据质量参数获取视频格式
        
        Args:
            quality: 视频质量
        
        Returns:
            str: 视频格式
        """
        if not quality:
            return 'bestvideo+bestaudio/best'
        
        # 映射质量到分辨率
        quality_map = {
            '360p': 'bestvideo[height<=360]+bestaudio/best[height<=360]',
            '480p': 'bestvideo[height<=480]+bestaudio/best[height<=480]',
            '720p': 'bestvideo[height<=720]+bestaudio/best[height<=720]',
            '1080p': 'bestvideo[height<=1080]+bestaudio/best[height<=1080]',
            '1440p': 'bestvideo[height<=1440]+bestaudio/best[height<=1440]',
            '2160p': 'bestvideo[height<=2160]+bestaudio/best[height<=2160]',
        }
        
        return quality_map.get(quality.lower(), 'bestvideo+bestaudio/best')
    
    def _get_best_thumbnail(self, info: Dict[str, Any]) -> str:
        """
        获取最高分辨率的缩略图URL
        
        Args:
            info: 视频信息
        
        Returns:
            str: 缩略图URL
        """
        # 尝试获取不同分辨率的缩略图
        thumbnail_prefs = [
            'thumbnail',  # 最高分辨率
            'hqthumbnail',  # 高质量
            'mqthumbnail',  # 中等质量
            'sqthumbnail',  # 标准质量
        ]
        
        for pref in thumbnail_prefs:
            if pref in info:
                return info[pref]
        
        # 如果没有找到缩略图，返回默认缩略图
        return info.get('thumbnail', '')


# 创建全局下载器实例
yt_downloader = YTDownloader()