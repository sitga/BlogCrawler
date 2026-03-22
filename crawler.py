"""
博客文章爬虫核心模块

提供博客文章列表页和详情页的爬取功能，支持分页和异常处理。
"""

import time
import random
import logging
from typing import List, Optional, Dict, Any, Callable
from dataclasses import dataclass
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class BlogPost:
    """博客文章数据类"""
    title: str
    publish_time: str
    author: str
    summary: str
    detail_url: str
    
    def to_dict(self) -> Dict[str, str]:
        """转换为字典格式"""
        return {
            'title': self.title,
            'publish_time': self.publish_time,
            'author': self.author,
            'summary': self.summary,
            'detail_url': self.detail_url
        }


class BlogCrawler:
    """
    博客文章爬虫类
    
    功能：
    - 爬取博客列表页的文章信息
    - 自动识别并跟踪分页链接
    - 支持请求头伪装和延时防封
    - 完善的异常处理机制
    """
    
    # 默认请求头，模拟浏览器访问
    DEFAULT_HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }
    
    def __init__(
        self,
        delay_range: tuple = (1, 3),
        timeout: int = 30,
        max_retries: int = 3,
        headers: Optional[Dict[str, str]] = None
    ):
        """
        初始化爬虫
        
        Args:
            delay_range: 请求间隔延时范围（秒），默认1-3秒随机
            timeout: 请求超时时间（秒）
            max_retries: 最大重试次数
            headers: 自定义请求头，默认使用内置请求头
        """
        self.delay_range = delay_range
        self.timeout = timeout
        self.max_retries = max_retries
        self.headers = headers or self.DEFAULT_HEADERS
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
    def _random_delay(self) -> None:
        """随机延时，防止请求过于频繁"""
        delay = random.uniform(self.delay_range[0], self.delay_range[1])
        time.sleep(delay)
        
    def _make_request(self, url: str) -> Optional[requests.Response]:
        """
        发送HTTP请求，带重试机制
        
        Args:
            url: 目标URL
            
        Returns:
            成功返回Response对象，失败返回None
        """
        for attempt in range(self.max_retries):
            try:
                self._random_delay()
                logger.info(f"正在请求: {url} (尝试 {attempt + 1}/{self.max_retries})")
                
                response = self.session.get(
                    url,
                    timeout=self.timeout,
                    allow_redirects=True
                )
                response.raise_for_status()
                response.encoding = response.apparent_encoding
                
                return response
                
            except requests.exceptions.Timeout:
                logger.warning(f"请求超时: {url}")
            except requests.exceptions.ConnectionError:
                logger.warning(f"连接错误: {url}")
            except requests.exceptions.HTTPError as e:
                logger.warning(f"HTTP错误 {e.response.status_code}: {url}")
                if e.response.status_code == 404:
                    return None
            except requests.exceptions.RequestException as e:
                logger.warning(f"请求异常: {e}")
                
            if attempt < self.max_retries - 1:
                wait_time = (attempt + 1) * 2
                logger.info(f"{wait_time}秒后重试...")
                time.sleep(wait_time)
                
        logger.error(f"请求失败，已达最大重试次数: {url}")
        return None
        
    def _extract_text(self, element: Any, default: str = '') -> str:
        """
        安全提取元素文本
        
        Args:
            element: BeautifulSoup元素
            default: 默认值
            
        Returns:
            提取的文本或默认值
        """
        if element is None:
            return default
        return element.get_text(strip=True) if hasattr(element, 'get_text') else str(element).strip()
        
    def _get_absolute_url(self, base_url: str, relative_url: str) -> str:
        """
        将相对URL转换为绝对URL
        
        Args:
            base_url: 基础URL
            relative_url: 相对URL
            
        Returns:
            绝对URL
        """
        return urljoin(base_url, relative_url)
        
    def parse_list_page(
        self,
        html: str,
        base_url: str,
        selectors: Dict[str, str]
    ) -> List[BlogPost]:
        """
        解析列表页，提取文章信息
        
        Args:
            html: 页面HTML内容
            base_url: 页面基础URL，用于拼接相对链接
            selectors: CSS选择器配置，包含以下键：
                - article_container: 文章容器选择器
                - title: 标题选择器
                - publish_time: 发布时间选择器
                - author: 作者选择器
                - summary: 摘要选择器
                - detail_link: 详情页链接选择器
                
        Returns:
            BlogPost对象列表
        """
        posts = []
        soup = BeautifulSoup(html, 'html.parser')
        
        # 查找所有文章容器
        articles = soup.select(selectors.get('article_container', 'article'))
        
        if not articles:
            # 尝试其他常见容器
            articles = soup.select('.post, .entry, .blog-post, .article-item')
            
        logger.info(f"找到 {len(articles)} 篇文章")
        
        for article in articles:
            try:
                # 提取标题
                title_elem = article.select_one(selectors.get('title', 'h1, h2, h3, .title, .entry-title'))
                title = self._extract_text(title_elem, '无标题')
                
                # 提取发布时间
                time_elem = article.select_one(selectors.get('publish_time', '.date, .time, .published, .post-date, time'))
                publish_time = self._extract_text(time_elem, '未知时间')
                
                # 提取作者
                author_elem = article.select_one(selectors.get('author', '.author, .byline, .writer'))
                author = self._extract_text(author_elem, '未知作者')
                
                # 提取摘要
                summary_elem = article.select_one(selectors.get('summary', '.summary, .excerpt, .description, .content p'))
                summary = self._extract_text(summary_elem, '')
                # 限制摘要长度
                if len(summary) > 300:
                    summary = summary[:300] + '...'
                    
                # 提取详情页链接
                link_elem = article.select_one(selectors.get('detail_link', 'a'))
                detail_url = ''
                if link_elem and link_elem.get('href'):
                    detail_url = self._get_absolute_url(base_url, link_elem['href'])
                
                # 如果标题不为空，则添加到结果
                if title and title != '无标题':
                    post = BlogPost(
                        title=title,
                        publish_time=publish_time,
                        author=author,
                        summary=summary,
                        detail_url=detail_url
                    )
                    posts.append(post)
                    
            except Exception as e:
                logger.warning(f"解析单篇文章时出错: {e}")
                continue
                
        return posts
        
    def find_next_page(
        self,
        html: str,
        base_url: str,
        next_page_selector: Optional[str] = None
    ) -> Optional[str]:
        """
        查找下一页链接
        
        Args:
            html: 页面HTML内容
            base_url: 页面基础URL
            next_page_selector: 自定义下一页选择器
            
        Returns:
            下一页URL或None
        """
        soup = BeautifulSoup(html, 'html.parser')
        
        # 尝试使用自定义选择器
        if next_page_selector:
            next_link = soup.select_one(next_page_selector)
            if next_link and next_link.get('href'):
                return self._get_absolute_url(base_url, next_link['href'])
        
        # 常见分页链接模式
        next_patterns = [
            'a[rel="next"]',
            '.next a',
            '.pagination .next a',
            '.page-next a',
            'a:contains("下一页")',
            'a:contains("Next")',
            '.pagination a[title="下一页"]',
            '.pagination a[title="Next"]'
        ]
        
        for pattern in next_patterns:
            try:
                next_link = soup.select_one(pattern)
                if next_link and next_link.get('href'):
                    next_url = self._get_absolute_url(base_url, next_link['href'])
                    # 避免循环
                    if next_url != base_url:
                        return next_url
            except Exception:
                continue
                
        # 尝试从分页数字链接中推断
        pagination_links = soup.select('.pagination a, .page-numbers a, .pager a')
        current_found = False
        
        for link in pagination_links:
            if current_found and link.get('href'):
                return self._get_absolute_url(base_url, link['href'])
            # 标记当前页（通常有active类或无法点击）
            if 'active' in link.get('class', []) or 'current' in link.get('class', []):
                current_found = True
                
        return None
        
    def crawl(
        self,
        start_url: str,
        selectors: Optional[Dict[str, str]] = None,
        max_pages: int = 10,
        next_page_selector: Optional[str] = None,
        custom_parser: Optional[Callable[[str, str], List[BlogPost]]] = None
    ) -> List[BlogPost]:
        """
        爬取博客文章主方法
        
        Args:
            start_url: 起始URL
            selectors: CSS选择器配置
            max_pages: 最大爬取页数
            next_page_selector: 下一页链接选择器
            custom_parser: 自定义解析函数，接收(html, base_url)参数
            
        Returns:
            所有爬取到的BlogPost列表
        """
        all_posts = []
        current_url = start_url
        page_count = 0
        
        # 默认选择器
        default_selectors = {
            'article_container': 'article',
            'title': 'h1, h2, h3, .title, .entry-title',
            'publish_time': '.date, .time, .published, .post-date, time',
            'author': '.author, .byline, .writer',
            'summary': '.summary, .excerpt, .description, .content p',
            'detail_link': 'a'
        }
        selectors = selectors or default_selectors
        
        logger.info(f"开始爬取: {start_url}")
        logger.info(f"最大页数限制: {max_pages}")
        
        while current_url and page_count < max_pages:
            page_count += 1
            logger.info(f"\n正在处理第 {page_count} 页: {current_url}")
            
            # 发送请求
            response = self._make_request(current_url)
            if not response:
                logger.error(f"无法获取页面: {current_url}")
                break
                
            html = response.text
            
            # 解析页面
            try:
                if custom_parser:
                    posts = custom_parser(html, current_url)
                else:
                    posts = self.parse_list_page(html, current_url, selectors)
                    
                logger.info(f"本页提取到 {len(posts)} 篇文章")
                all_posts.extend(posts)
                
            except Exception as e:
                logger.error(f"解析页面时出错: {e}")
                break
                
            # 查找下一页
            if page_count < max_pages:
                next_url = self.find_next_page(html, current_url, next_page_selector)
                if next_url:
                    # 避免重复爬取同一页
                    if next_url == current_url:
                        logger.info("下一页与当前页相同，停止爬取")
                        break
                    current_url = next_url
                else:
                    logger.info("未找到下一页链接，爬取结束")
                    break
            else:
                logger.info(f"已达到最大页数限制 ({max_pages})")
                break
                
        logger.info(f"\n爬取完成！共 {page_count} 页，{len(all_posts)} 篇文章")
        return all_posts
