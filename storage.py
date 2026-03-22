"""
数据存储模块

提供将爬取结果保存为CSV文件的功能。
"""

import csv
import os
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from crawler import BlogPost

logger = logging.getLogger(__name__)


class DataStorage:
    """
    数据存储类
    
    负责将爬取到的博客文章数据保存为CSV文件。
    """
    
    # CSV文件默认列名（中文）
    DEFAULT_HEADERS = ['标题', '发布时间', '作者', '摘要', '详情页链接']
    
    def __init__(self, output_dir: str = './output'):
        """
        初始化存储器
        
        Args:
            output_dir: 输出目录路径，默认当前目录下的output文件夹
        """
        self.output_dir = output_dir
        self._ensure_output_dir()
        
    def _ensure_output_dir(self) -> None:
        """确保输出目录存在"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            logger.info(f"创建输出目录: {self.output_dir}")
            
    def _generate_filename(self, prefix: str = 'blog_posts') -> str:
        """
        生成带时间戳的文件名
        
        Args:
            prefix: 文件名前缀
            
        Returns:
            完整的文件路径
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{prefix}_{timestamp}.csv"
        return os.path.join(self.output_dir, filename)
        
    def save_to_csv(
        self,
        posts: List[BlogPost],
        filename: Optional[str] = None,
        prefix: str = 'blog_posts',
        encoding: str = 'utf-8-sig'
    ) -> str:
        """
        将博客文章列表保存为CSV文件
        
        Args:
            posts: BlogPost对象列表
            filename: 指定文件名，默认自动生成
            prefix: 文件名前缀（当filename为None时使用）
            encoding: 文件编码，默认utf-8-sig（带BOM，兼容Excel）
            
        Returns:
            保存的文件路径
        """
        if not posts:
            logger.warning("没有数据需要保存")
            return ""
            
        # 确定文件路径
        if filename is None:
            filepath = self._generate_filename(prefix)
        else:
            # 如果提供了文件名但没有路径，使用输出目录
            if not os.path.dirname(filename):
                filepath = os.path.join(self.output_dir, filename)
            else:
                filepath = filename
                # 确保目标目录存在
                dir_path = os.path.dirname(filepath)
                if dir_path and not os.path.exists(dir_path):
                    os.makedirs(dir_path)
                    
        try:
            with open(filepath, 'w', newline='', encoding=encoding) as f:
                writer = csv.writer(f)
                
                # 写入表头
                writer.writerow(self.DEFAULT_HEADERS)
                
                # 写入数据行
                for post in posts:
                    writer.writerow([
                        post.title,
                        post.publish_time,
                        post.author,
                        post.summary,
                        post.detail_url
                    ])
                    
            logger.info(f"成功保存 {len(posts)} 条数据到: {filepath}")
            return filepath
            
        except PermissionError:
            logger.error(f"没有权限写入文件: {filepath}")
            raise
        except Exception as e:
            logger.error(f"保存CSV文件时出错: {e}")
            raise
            
    def save_to_csv_simple(
        self,
        data: List[Dict[str, Any]],
        filename: Optional[str] = None,
        headers: Optional[List[str]] = None
    ) -> str:
        """
        将字典列表保存为CSV（简化版）
        
        Args:
            data: 字典列表
            filename: 文件名
            headers: 自定义表头，默认使用字典的键
            
        Returns:
            保存的文件路径
        """
        if not data:
            logger.warning("没有数据需要保存")
            return ""
            
        if filename is None:
            filepath = self._generate_filename('data')
        else:
            filepath = os.path.join(self.output_dir, filename)
            
        # 如果没有指定表头，使用第一个字典的键
        if headers is None:
            headers = list(data[0].keys())
            
        try:
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                writer.writerows(data)
                
            logger.info(f"成功保存 {len(data)} 条数据到: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"保存CSV文件时出错: {e}")
            raise
