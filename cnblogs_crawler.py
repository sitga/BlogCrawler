"""
博客园精华区专用爬虫

针对博客园页面结构定制的爬虫配置。
"""

import logging
from typing import List, Dict, Any
from bs4 import BeautifulSoup

from crawler import BlogCrawler, BlogPost
from storage import DataStorage

logger = logging.getLogger(__name__)


def parse_cnblogs_page(html: str, base_url: str) -> List[BlogPost]:
    """
    自定义解析博客园精华区页面
    
    根据博客园页面结构特点定制的解析函数
    """
    posts = []
    soup = BeautifulSoup(html, 'html.parser')
    
    # 博客园文章列表项 - 使用正确的类名 .post-item
    articles = soup.select('.post-item')
    
    logger.info(f"找到 {len(articles)} 篇文章")
    
    for article in articles:
        try:
            # 提取标题 - 使用 .post-item-title
            title_elem = article.select_one('.post-item-title')
            title = title_elem.get_text(strip=True) if title_elem else '无标题'
            
            # 提取详情页链接
            detail_url = ''
            if title_elem and title_elem.get('href'):
                detail_url = title_elem['href']
            
            # 提取摘要 - 使用 .post-item-summary
            summary_elem = article.select_one('.post-item-summary')
            summary = ''
            if summary_elem:
                # 移除图片，只保留文本
                for img in summary_elem.find_all('img'):
                    img.decompose()
                summary = summary_elem.get_text(strip=True)
                if len(summary) > 300:
                    summary = summary[:300] + '...'
            
            # 提取作者 - 使用 .post-item-author span
            author_elem = article.select_one('.post-item-author span')
            author = author_elem.get_text(strip=True) if author_elem else '未知作者'
            
            # 提取发布时间 - 使用 .post-meta-item span
            time_elem = article.select_one('.post-meta-item span')
            publish_time = time_elem.get_text(strip=True) if time_elem else '未知时间'
            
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
                logger.debug(f"提取文章: {title[:30]}...")
                    
        except Exception as e:
            logger.warning(f"解析单篇文章时出错: {e}")
            continue
                
    return posts


def find_cnblogs_next_page(html: str, base_url: str) -> str:
    """
    查找博客园的下一页链接
    
    博客园分页格式：/pick/2, /pick/3 等
    """
    from urllib.parse import urljoin
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # 查找分页区域 - 使用 .pager
    pager = soup.select_one('.pager')
    if not pager:
        logger.debug("未找到分页区域")
        return None
    
    # 查找当前页码
    current = pager.select_one('.current')
    if not current:
        logger.debug("未找到当前页码")
        return None
    
    try:
        current_page = int(current.get_text(strip=True))
        next_page_num = current_page + 1
    except ValueError:
        logger.debug("无法解析当前页码")
        return None
    
    # 查找下一页链接
    next_link = pager.select_one(f'a[href="/pick/{next_page_num}"]')
    if next_link:
        return urljoin(base_url, f'/pick/{next_page_num}')
    
    # 备用方案：直接构造下一页URL
    return urljoin(base_url, f'/pick/{next_page_num}')


def crawl_cnblogs(max_pages: int = 5, output_file: str = None) -> str:
    """
    爬取博客园精华区
    
    Args:
        max_pages: 最大爬取页数
        output_file: 输出文件名
        
    Returns:
        保存的文件路径
    """
    logger.info("=" * 50)
    logger.info("开始爬取博客园精华区")
    logger.info("=" * 50)
    
    # 初始化爬虫
    crawler = BlogCrawler(
        delay_range=(1, 2),  # 博客园需要更友好的爬取间隔
        timeout=30,
        max_retries=3
    )
    
    storage = DataStorage()
    all_posts = []
    
    current_url = 'https://www.cnblogs.com/pick/'
    page_count = 0
    
    while current_url and page_count < max_pages:
        page_count += 1
        logger.info(f"\n正在处理第 {page_count} 页: {current_url}")
        
        # 发送请求
        response = crawler._make_request(current_url)
        if not response:
            logger.error(f"无法获取页面: {current_url}")
            break
        
        html = response.text
        
        # 使用自定义解析函数
        try:
            posts = parse_cnblogs_page(html, current_url)
            logger.info(f"本页提取到 {len(posts)} 篇文章")
            all_posts.extend(posts)
        except Exception as e:
            logger.error(f"解析页面时出错: {e}")
            break
        
        # 查找下一页
        if page_count < max_pages:
            next_url = find_cnblogs_next_page(html, current_url)
            if next_url:
                current_url = next_url
            else:
                logger.info("未找到下一页链接，爬取结束")
                break
        else:
            logger.info(f"已达到最大页数限制 ({max_pages})")
            break
    
    logger.info(f"\n爬取完成！共 {page_count} 页，{len(all_posts)} 篇文章")
    
    # 保存结果
    if all_posts:
        filepath = storage.save_to_csv(
            all_posts, 
            filename=output_file or 'cnblogs_pick.csv'
        )
        logger.info(f"结果已保存: {filepath}")
        return filepath
    else:
        logger.warning("未爬取到任何数据")
        return ""


if __name__ == '__main__':
    import sys
    
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[logging.StreamHandler(sys.stdout)]
    )
    
    # 爬取博客园精华区
    crawl_cnblogs(max_pages=3)
