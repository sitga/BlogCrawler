import time
import random
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


class BlogCrawler:
    """
    博客文章爬虫类，支持爬取博客列表页的文章信息并自动识别下一页
    """

    def __init__(self, delay_range: tuple = (1, 3), timeout: int = 10):
        """
        初始化爬虫

        :param delay_range: 请求延迟范围（秒），格式为(最小延迟, 最大延迟)
        :param timeout: 请求超时时间（秒）
        """
        self.delay_range = delay_range
        self.timeout = timeout
        self.session = self._init_session()

    def _init_session(self) -> requests.Session:
        """
        初始化请求会话，设置请求头伪装
        """
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        return session

    def _random_delay(self) -> None:
        """
        随机延迟，防止请求过于频繁被封禁
        """
        delay = random.uniform(self.delay_range[0], self.delay_range[1])
        time.sleep(delay)

    def _fetch_page(self, url: str) -> Optional[str]:
        """
        发起HTTP请求获取页面内容

        :param url: 目标URL
        :return: 页面HTML内容，失败时返回None
        """
        try:
            self._random_delay()
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"[网络错误] 请求 {url} 失败: {str(e)}")
            return None

    def _parse_article(self, article_tag: BeautifulSoup, base_url: str) -> Optional[Dict[str, str]]:
        """
        解析单篇文章的信息

        :param article_tag: 包含文章的HTML标签
        :param base_url: 基础URL，用于拼接相对链接
        :return: 文章信息字典，包含title、publish_time、author、summary、url字段
        """
        try:
            title = self._extract_title(article_tag)
            article_url = self._extract_url(article_tag, base_url)
            publish_time = self._extract_publish_time(article_tag)
            author = self._extract_author(article_tag, article_url or '')
            summary = self._extract_summary(article_tag)

            if not title or not article_url:
                return None

            return {
                'title': title.strip(),
                'publish_time': publish_time.strip() if publish_time else '',
                'author': author.strip() if author else '',
                'summary': summary.strip() if summary else '',
                'url': article_url
            }
        except Exception as e:
            print(f"[解析警告] 解析单篇文章失败: {str(e)}")
            return None

    def _extract_title(self, article_tag: BeautifulSoup) -> Optional[str]:
        """提取文章标题"""
        title_selectors = [
            'h1 a', 'h2 a', 'h3 a', '.title a', '.entry-title a',
            '.post-title a', 'article-title a', 'h1', 'h2', 'h3'
        ]
        for selector in title_selectors:
            tag = article_tag.select_one(selector)
            if tag and tag.get_text(strip=True):
                return tag.get_text(strip=True)
        return None

    def _extract_url(self, article_tag: BeautifulSoup, base_url: str) -> Optional[str]:
        """提取文章链接"""
        link_selectors = [
            'h1 a', 'h2 a', 'h3 a', '.title a', '.entry-title a',
            '.post-title a', '.read-more a', 'a[href*="post"]', 'a'
        ]
        for selector in link_selectors:
            tag = article_tag.select_one(selector)
            if tag and tag.get('href'):
                href = tag.get('href')
                return urljoin(base_url, href)
        return None

    def _extract_publish_time(self, article_tag: BeautifulSoup) -> Optional[str]:
        """提取发布时间"""
        time_selectors = [
            '.date', '.time', '.publish-date', '.post-date',
            '.entry-date', '.meta-date', 'time', '[class*="date"]',
            '[class*="time"]', '.meta', '.post-time', '.article-time',
            '.post-info-time', '.post-meta-time', '.pub-time',
            '.post-date-time', '.create-time', '.update-time',
            '.post_item_date', '.article-footer span', '.post-meta-item',
            '.post-meta-date', '.article-meta', '.post-info',
            'span[class*="date"]', 'span[class*="time"]',
            '.post-foot', '.article-info'
        ]
        for selector in time_selectors:
            tags = article_tag.select(selector)
            for tag in tags:
                text = tag.get_text(strip=True)
                if text and len(text) > 4:
                    if self._looks_like_datetime(text):
                        return self._clean_time_text(text)

        texts = article_tag.find_all(text=True, recursive=True)
        for text in texts:
            text = text.strip()
            if 6 <= len(text) <= 30:
                if self._looks_like_datetime(text):
                    return self._clean_time_text(text)

        siblings = []
        current = article_tag
        for _ in range(3):
            if current.previous_sibling:
                siblings.append(current.previous_sibling)
            if current.next_sibling:
                siblings.append(current.next_sibling)
            current = current.parent if current.parent else current

        return None

    def _looks_like_datetime(self, text: str) -> bool:
        """判断文本是否看起来像日期时间"""
        import re

        if len(text) < 6 or len(text) > 40:
            return False

        if re.search(r'\d{4}[-/]\d{1,2}[-/]\d{1,2}', text):
            return True

        if re.search(r'\d{4}年\d{1,2}月\d{1,2}日', text):
            return True

        if re.search(r'\d{1,2}月\d{1,2}日', text) and not re.search(r'^\d{1,2}/\d{1,2}$', text.strip()):
            return True

        if re.search(r'\d{1,2}:\d{1,2}(:\d{1,2})?', text):
            return True

        has_date_chars = any(c in text for c in ['年', '月', '日', '-', '/'])
        has_time_chars = ':' in text
        digit_count = sum(1 for c in text if c.isdigit())

        slash_count = text.count('/')
        if slash_count >= 2 and not re.search(r'\d{4}/\d{1,2}/\d{1,2}', text):
            return False

        return digit_count >= 4 and (has_date_chars or has_time_chars)

    def _clean_time_text(self, text: str) -> str:
        """清理时间文本，去除多余字符"""
        import re
        text = text.replace('发布于', '').replace('发布时间', '').strip()
        text = text.replace('时间:', '').replace('日期:', '').strip()
        text = text.replace('更新于', '').replace('创建于', '').strip()

        patterns = [
            r'\d{4}[-/]\d{1,2}[-/]\d{1,2}(?:\s+\d{1,2}:\d{1,2})?',
            r'\d{4}年\d{1,2}月\d{1,2}日(?:\s*\d{1,2}:\d{1,2})?',
            r'\d{1,2}[-/]\d{1,2}(?:\s+\d{1,2}:\d{1,2})?'
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group()

        return text[:30]

    def _extract_author(self, article_tag: BeautifulSoup, article_url: str = '') -> Optional[str]:
        """提取作者信息"""
        author_blacklist = {
            '分类', '目录', '首页', '归档', '标签', '评论', '阅读',
            '原创', '转载', '置顶', '推荐', '热门', '最新', '相关',
            '发布', '时间', '日期', '作者', '编辑', '来源', '出处',
            '编辑推荐', '特别头条', '【编辑推荐】', '【特别头条】'
        }

        author_selectors = [
            '.author', '.post-author', '.entry-author', '.meta-author',
            '.byline', '[class*="author"]', '.post-item-author',
            '.nickname', '.username', '.post-user', '.article-author',
            '.post-footer a', '.post-meta a',
            '.user-name', '.writer', '.article_writer', '.post-writer',
            '.post-user-name', '.author-name', '.fn', '.url',
            '.post-item-foot a', '.article-info a', '.post-info a',
            '.postby a', '.authorname', '.author-name'
        ]
        for selector in author_selectors:
            tags = article_tag.select(selector)
            for tag in tags:
                text = tag.get_text(strip=True)
                if text and 2 <= len(text) <= 20:
                    text = self._clean_author_text(text)
                    if text and text not in author_blacklist:
                        if not self._looks_like_datetime(text):
                            if not any(c in text for c in ['/', '\\', 'http', 'www', '：', ':', '【', '】', '[', ']']):
                                return text

        if article_url:
            author_from_url = self._extract_author_from_url(article_url)
            if author_from_url:
                return author_from_url

        texts = article_tag.find_all(text=True, recursive=True)
        candidates = []
        for text in texts:
            text = text.strip()
            if 2 <= len(text) <= 15:
                text = self._clean_author_text(text)
                if text and text not in author_blacklist:
                    if not self._looks_like_datetime(text):
                        if not any(c in text for c in ['/', '\\', ':', '：', '年', '月', '日', '【', '】', '[', ']']):
                            candidates.append(text)

        if candidates:
            for candidate in candidates:
                if len(candidate) >= 2 and not candidate.isdigit():
                    return candidate

        return None

    def _extract_author_from_url(self, url: str) -> Optional[str]:
        """从URL中提取作者信息，如 cnblogs.com/wmyskxz/p/123.html -> wmyskxz"""
        from urllib.parse import urlparse
        import re

        parsed = urlparse(url)
        path = parsed.path

        patterns = [
            r'/([a-zA-Z0-9_-]+)/p/\d+',
            r'/blog/([a-zA-Z0-9_-]+)/',
            r'/author/([a-zA-Z0-9_-]+)/',
            r'/user/([a-zA-Z0-9_-]+)/',
            r'^/([a-zA-Z0-9_-]+)/$',
        ]

        for pattern in patterns:
            match = re.search(pattern, path)
            if match:
                author = match.group(1)
                if author and len(author) >= 2 and not author.isdigit():
                    return author

        return None

    def _clean_author_text(self, text: str) -> str:
        """清理作者文本"""
        replacements = [
            ('by', ''), ('By', ''), ('发布', ''), ('Posted', ''),
            ('作者：', ''), ('作者:', ''), ('编辑：', ''), ('编辑:', ''),
            ('@', ''), ('by ', ''), ('By ', '')
        ]
        result = text
        for old, new in replacements:
            result = result.replace(old, new)
        return result.strip()

    def _extract_summary(self, article_tag: BeautifulSoup) -> Optional[str]:
        """提取文章摘要"""
        summary_selectors = [
            '.summary', '.excerpt', '.entry-summary', '.post-excerpt',
            '.description', '.abstract', 'p'
        ]
        for selector in summary_selectors:
            tags = article_tag.select(selector)
            for tag in tags:
                text = tag.get_text(strip=True)
                if text and len(text) > 10:
                    return text[:200] + '...' if len(text) > 200 else text
        return None

    def _find_next_page(self, soup: BeautifulSoup, base_url: str, current_page: int) -> Optional[str]:
        """
        查找下一页链接

        :param soup: BeautifulSoup对象
        :param base_url: 基础URL
        :param current_page: 当前页码
        :return: 下一页URL，没有下一页时返回None
        """
        next_selectors = [
            '.next a', '.next-page a', '.pagination .next a',
            '.pager .next a', 'a[rel="next"]', '.page-nav a.next',
            '.page-next a', '.nextpage a', '#nextpage a',
            '.more a', '.load-more a', '.pagination-next a',
            'a.next', 'a#next', '.next-btn a'
        ]

        for selector in next_selectors:
            next_tag = soup.select_one(selector)
            if next_tag and next_tag.get('href'):
                return urljoin(base_url, next_tag.get('href'))

        pagination_selectors = [
            '.pagination a', '.page-nav a', '.pagenavi a',
            '.pager a', '.page-numbers a', '.wp-pagenavi a',
            '.pages a', '.page-list a', '#page-nav a'
        ]

        for selector in pagination_selectors:
            pagination_tags = soup.select(selector)
            for tag in pagination_tags:
                text = tag.get_text(strip=True)
                if text in ['下一页', '›', '»', 'next', 'Next', '>', '>>', '下页']:
                    href = tag.get('href')
                    if href:
                        return urljoin(base_url, href)
                if text.isdigit() and int(text) == current_page + 1:
                    href = tag.get('href')
                    if href:
                        return urljoin(base_url, href)

        for tag in soup.find_all('a', string=lambda t: t and '下一页' in t):
            href = tag.get('href')
            if href:
                return urljoin(base_url, href)

        return None

    def _find_article_containers(self, soup: BeautifulSoup) -> List[BeautifulSoup]:
        """
        查找包含文章列表的容器

        :param soup: BeautifulSoup对象
        :return: 文章容器标签列表
        """
        container_selectors = [
            'article', '.post', '.entry', '.article-item',
            '.list-item', '.post-item', '.excerpt', '.archive-item',
            '.content-list li', '.posts li', '.article',
            '.item', '.blog-item', '.post-list-item', '.feed-item',
            '[class*="post"]', '[class*="article"]', '[class*="entry"]',
            'ul li', 'ol li', '#post-list li', '.archive-list li',
            '.module-list-item', '.news-item', '.blog-list-item',
            '#main li', '.content li', '.post-item', '#article-list li',
            '.post-block', '.article-block', '.post-preview',
            '.blog-post', '.recent-post li', '.popular-post li',
            '.post-content', '.article-content', '.entry-content'
        ]

        for selector in container_selectors:
            containers = soup.select(selector)
            if containers and len(containers) >= 3:
                if self._looks_like_article(containers[0]):
                    return containers

        for selector in container_selectors:
            containers = soup.select(selector)
            if containers and len(containers) >= 1:
                if self._looks_like_article(containers[0]):
                    return containers

        return []

    def _looks_like_article(self, container: BeautifulSoup) -> bool:
        """
        判断一个容器是否看起来像文章容器
        """
        if container.select_one('h1, h2, h3, h4, .title, .post-title'):
            return True
        links = container.select('a[href]')
        if len(links) >= 1:
            for link in links:
                href = link.get('href', '')
                if len(href) > 10 and not href.startswith('#'):
                    return True
        return False

    def crawl_page(self, url: str, current_page: int = 1) -> tuple[List[Dict[str, str]], Optional[str]]:
        """
        爬取单页的文章列表

        :param url: 目标页面URL
        :param current_page: 当前页码
        :return: (文章列表, 下一页URL)，失败时返回(空列表, None)
        """
        print(f"[爬虫信息] 正在爬取第 {current_page} 页: {url}")

        html_content = self._fetch_page(url)
        if not html_content:
            return [], None

        try:
            soup = BeautifulSoup(html_content, 'lxml')
        except Exception as e:
            print(f"[解析错误] 页面解析失败: {str(e)}")
            return [], None

        article_containers = self._find_article_containers(soup)
        articles = []
        seen_urls = set()

        if article_containers:
            for container in article_containers:
                article_data = self._parse_article(container, url)
                if article_data and article_data['url'] not in seen_urls:
                    articles.append(article_data)
                    seen_urls.add(article_data['url'])

        if not articles:
            print(f"[信息] 尝试备用策略，直接查找文章链接")
            articles = self._fallback_article_detection(soup, url)

        print(f"[爬虫信息] 第 {current_page} 页共找到 {len(articles)} 篇文章")

        next_page_url = self._find_next_page(soup, url, current_page)

        return articles, next_page_url

    def _fallback_article_detection(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
        """
        备用策略：直接从页面中查找看起来像文章的链接，并尝试从父节点提取更多信息
        """
        articles = []
        seen_urls = set()

        all_links = soup.select('a[href]')
        for link in all_links:
            href = link.get('href', '')
            full_url = urljoin(base_url, href)

            if full_url in seen_urls:
                continue

            if self._is_likely_article_url(full_url, base_url):
                title = link.get_text(strip=True)
                if title and len(title) > 5:
                    search_area = self._expand_search_area(link)
                    publish_time = ''
                    author = ''
                    summary = ''

                    if search_area:
                        publish_time = self._extract_publish_time(search_area) or ''
                        author = self._extract_author(search_area, full_url) or ''
                        summary = self._extract_summary(search_area) or ''

                    if not publish_time:
                        publish_time = self._find_time_near_link(link) or ''

                    articles.append({
                        'title': title,
                        'publish_time': publish_time,
                        'author': author,
                        'summary': summary,
                        'url': full_url
                    })
                    seen_urls.add(full_url)

        return articles[:20]

    def _find_time_near_link(self, link_tag: BeautifulSoup, max_distance: int = 5) -> Optional[str]:
        """在链接附近搜索时间信息"""
        import re

        current = link_tag
        for _ in range(max_distance):
            if current:
                text = current.get_text() if hasattr(current, 'get_text') else str(current)
                matches = re.findall(r'(\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{4}年\d{1,2}月\d{1,2}日|\d{1,2}月\d{1,2}日|\d+-\d+-\d+)', text)
                for match in matches:
                    if self._looks_like_datetime(match):
                        return self._clean_time_text(match)

            if current.next_sibling:
                current = current.next_sibling
            else:
                break

        parent = link_tag.parent
        if parent:
            text = parent.get_text() if hasattr(parent, 'get_text') else str(parent)
            matches = re.findall(r'(\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{4}年\d{1,2}月\d{1,2}日|\d{1,2}月\d{1,2}日)', text)
            for match in matches:
                if self._looks_like_datetime(match):
                    return self._clean_time_text(match)

        return None

    def _expand_search_area(self, link_tag: BeautifulSoup) -> Optional[BeautifulSoup]:
        """
        扩展搜索区域，从链接的父节点向上搜索更大的范围
        """
        current = link_tag
        for _ in range(8):
            current = current.parent
            if current and current.name in ['div', 'article', 'li', 'section', 'tr']:
                return current
        return None

    def _is_likely_article_url(self, url: str, base_url: str) -> bool:
        """判断URL是否可能是文章链接"""
        if not url.startswith(('http://', 'https://')):
            return False

        parsed_url = urlparse(url)
        parsed_base = urlparse(base_url)

        if parsed_url.netloc != parsed_base.netloc:
            return False

        path = parsed_url.path
        if len(path) < 5:
            return False

        article_indicators = ['/article/', '/post/', '/blog/', '/news/', '/p/',
                              '/archives/', '/2024/', '/2025/', '/2026/',
                              '-blog-', '-article-', '/thread-']

        for indicator in article_indicators:
            if indicator in url:
                return True

        if path.endswith(('.html', '.htm', '.shtml')) and len(path) > 10:
            return True

        if any(c.isdigit() for c in path) and '-' in path[5:]:
            return True

        return False

    def crawl(self, start_url: str, max_pages: int = 10) -> List[Dict[str, str]]:
        """
        从起始URL开始爬取，支持多页

        :param start_url: 起始页面URL
        :param max_pages: 最大爬取页数
        :return: 所有文章的列表
        """
        all_articles = []
        current_url = start_url
        page_count = 0

        print(f"[爬虫信息] 开始爬取，起始URL: {start_url}，最大页数: {max_pages}")

        while current_url and page_count < max_pages:
            page_count += 1
            articles, next_url = self.crawl_page(current_url, page_count)
            all_articles.extend(articles)

            if not next_url:
                print("[爬虫信息] 已到达最后一页")
                break

            current_url = next_url

        print(f"[爬虫信息] 爬取完成！共爬取 {len(all_articles)} 篇文章，涉及 {page_count} 页")
        return all_articles
