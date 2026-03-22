"""
博客文章爬虫 - 主程序入口

提供命令行界面和示例用法，开箱即用。
"""

import argparse
import logging
import sys
from typing import Optional

from crawler import BlogCrawler
from storage import DataStorage

# 配置日志输出格式
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def create_demo_html() -> None:
    """
    创建示例HTML文件用于本地测试
    
    生成一个模拟的博客列表页面，方便用户测试爬虫功能。
    """
    html_content = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>示例博客 - 第1页</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
        article { border-bottom: 1px solid #ddd; padding: 20px 0; }
        h2 { color: #333; }
        .meta { color: #666; font-size: 14px; }
        .summary { color: #555; margin-top: 10px; }
        .pagination { margin-top: 30px; text-align: center; }
        .pagination a { margin: 0 10px; }
    </style>
</head>
<body>
    <h1>示例博客列表</h1>
    
    <article>
        <h2><a href="/post/1.html">Python 入门教程：从零开始学习编程</a></h2>
        <div class="meta">
            <span class="author">作者：张三</span> | 
            <span class="date">2024-01-15</span>
        </div>
        <p class="summary">
            Python 是一种简单易学、功能强大的编程语言。本文将带你从零开始，
            了解 Python 的基本语法、数据类型和控制流程，帮助你快速入门编程世界。
        </p>
    </article>
    
    <article>
        <h2><a href="/post/2.html">Web 开发最佳实践：前后端分离架构详解</a></h2>
        <div class="meta">
            <span class="author">作者：李四</span> | 
            <span class="date">2024-01-14</span>
        </div>
        <p class="summary">
            前后端分离已成为现代 Web 开发的主流架构模式。本文深入探讨 RESTful API 设计、
            前端框架选型以及前后端协作的最佳实践。
        </p>
    </article>
    
    <article>
        <h2><a href="/post/3.html">数据结构与算法：二叉树遍历详解</a></h2>
        <div class="meta">
            <span class="author">作者：王五</span> | 
            <span class="date">2024-01-13</span>
        </div>
        <p class="summary">
            二叉树是计算机科学中最重要的数据结构之一。本文详细讲解前序、中序、后序遍历算法，
            并提供 Python 实现代码示例。
        </p>
    </article>
    
    <article>
        <h2><a href="/post/4.html">机器学习入门：线性回归原理与实现</a></h2>
        <div class="meta">
            <span class="author">作者：赵六</span> | 
            <span class="date">2024-01-12</span>
        </div>
        <p class="summary">
            线性回归是机器学习中最基础的算法。本文从数学原理出发，
            使用 Python 和 NumPy 实现简单的线性回归模型。
        </p>
    </article>
    
    <article>
        <h2><a href="/post/5.html">Docker 容器化部署实战指南</a></h2>
        <div class="meta">
            <span class="author">作者：孙七</span> | 
            <span class="date">2024-01-11</span>
        </div>
        <p class="summary">
            Docker 让应用部署变得简单高效。本文介绍 Dockerfile 编写、镜像构建、
            容器管理以及 Docker Compose 多容器编排的实战经验。
        </p>
    </article>
    
    <div class="pagination">
        <span>第 1 页</span>
        <a href="demo_page2.html">下一页 →</a>
    </div>
</body>
</html>'''
    
    html_page2 = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>示例博客 - 第2页</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
        article { border-bottom: 1px solid #ddd; padding: 20px 0; }
        h2 { color: #333; }
        .meta { color: #666; font-size: 14px; }
        .summary { color: #555; margin-top: 10px; }
        .pagination { margin-top: 30px; text-align: center; }
        .pagination a { margin: 0 10px; }
    </style>
</head>
<body>
    <h1>示例博客列表</h1>
    
    <article>
        <h2><a href="/post/6.html">Git 版本控制工作流详解</a></h2>
        <div class="meta">
            <span class="author">作者：周八</span> | 
            <span class="date">2024-01-10</span>
        </div>
        <p class="summary">
            Git 是现代软件开发不可或缺的工具。本文介绍 Git 分支策略、
            常用命令以及团队协作的工作流程。
        </p>
    </article>
    
    <article>
        <h2><a href="/post/7.html">数据库设计原则与优化技巧</a></h2>
        <div class="meta">
            <span class="author">作者：吴九</span> | 
            <span class="date">2024-01-09</span>
        </div>
        <p class="summary">
            良好的数据库设计是应用性能的基础。本文分享数据库规范化设计、
            索引优化以及查询性能调优的实用技巧。
        </p>
    </article>
    
    <article>
        <h2><a href="/post/8.html">React Hooks 深度解析</a></h2>
        <div class="meta">
            <span class="author">作者：郑十</span> | 
            <span class="date">2024-01-08</span>
        </div>
        <p class="summary">
            React Hooks 改变了我们编写组件的方式。本文深入讲解 useState、
            useEffect 等常用 Hooks 的原理和最佳实践。
        </p>
    </article>
    
    <div class="pagination">
        <a href="demo.html">← 上一页</a>
        <span>第 2 页</span>
    </div>
</body>
</html>'''
    
    import os
    demo_dir = './demo_site'
    if not os.path.exists(demo_dir):
        os.makedirs(demo_dir)
        
    with open(f'{demo_dir}/demo.html', 'w', encoding='utf-8') as f:
        f.write(html_content)
        
    with open(f'{demo_dir}/demo_page2.html', 'w', encoding='utf-8') as f:
        f.write(html_page2)
        
    logger.info(f"示例文件已创建: {demo_dir}/")


def run_demo() -> None:
    """
    运行本地演示
    
    创建示例HTML文件并使用爬虫进行测试。
    """
    import os
    from http.server import HTTPServer, SimpleHTTPRequestHandler
    import threading
    import time
    
    # 创建示例文件
    create_demo_html()
    
    # 启动本地HTTP服务器
    demo_dir = os.path.abspath('./demo_site')
    os.chdir(demo_dir)
    
    server = HTTPServer(('localhost', 8000), SimpleHTTPRequestHandler)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    logger.info("本地演示服务器已启动: http://localhost:8000")
    time.sleep(1)
    
    # 运行爬虫
    crawler = BlogCrawler(delay_range=(0.5, 1))
    storage = DataStorage()
    
    # 自定义选择器匹配示例页面结构
    selectors = {
        'article_container': 'article',
        'title': 'h2',
        'publish_time': '.date',
        'author': '.author',
        'summary': '.summary',
        'detail_link': 'h2 a'
    }
    
    try:
        posts = crawler.crawl(
            start_url='http://localhost:8000/demo.html',
            selectors=selectors,
            max_pages=2
        )
        
        if posts:
            filepath = storage.save_to_csv(posts, filename='demo_result.csv')
            logger.info(f"演示完成！结果保存至: {filepath}")
        else:
            logger.warning("未爬取到任何数据")
            
    except Exception as e:
        logger.error(f"演示运行出错: {e}")
    finally:
        server.shutdown()


def main():
    """
    主函数 - 命令行入口
    
    支持以下用法：
    1. 运行演示: python main.py --demo
    2. 爬取指定URL: python main.py --url <URL>
    3. 高级用法: python main.py --url <URL> --max-pages 5 --output result.csv
    """
    parser = argparse.ArgumentParser(
        description='博客文章爬虫工具 - 自动爬取博客文章并保存为CSV',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用示例:
  # 运行本地演示
  python main.py --demo
  
  # 爬取指定博客列表页
  python main.py --url "https://example.com/blog"
  
  # 爬取多页并指定输出文件名
  python main.py --url "https://example.com/blog" --max-pages 5 --output myblog.csv
  
  # 使用自定义选择器（适合特定网站）
  python main.py --url "https://example.com/blog" --selector-title "h1.entry-title"
        '''
    )
    
    parser.add_argument(
        '--demo',
        action='store_true',
        help='运行本地演示模式（无需外部URL）'
    )
    
    parser.add_argument(
        '--url',
        type=str,
        help='目标博客列表页URL'
    )
    
    parser.add_argument(
        '--max-pages',
        type=int,
        default=10,
        help='最大爬取页数（默认: 10）'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='输出CSV文件名（默认自动生成）'
    )
    
    parser.add_argument(
        '--output-dir',
        type=str,
        default='./output',
        help='输出目录（默认: ./output）'
    )
    
    parser.add_argument(
        '--delay-min',
        type=float,
        default=1.0,
        help='最小请求间隔秒数（默认: 1）'
    )
    
    parser.add_argument(
        '--delay-max',
        type=float,
        default=3.0,
        help='最大请求间隔秒数（默认: 3）'
    )
    
    parser.add_argument(
        '--selector-title',
        type=str,
        default='h1, h2, h3, .title, .entry-title',
        help='标题CSS选择器'
    )
    
    parser.add_argument(
        '--selector-time',
        type=str,
        default='.date, .time, .published, .post-date, time',
        help='发布时间CSS选择器'
    )
    
    parser.add_argument(
        '--selector-author',
        type=str,
        default='.author, .byline, .writer',
        help='作者CSS选择器'
    )
    
    parser.add_argument(
        '--selector-summary',
        type=str,
        default='.summary, .excerpt, .description, .content p',
        help='摘要CSS选择器'
    )
    
    parser.add_argument(
        '--selector-link',
        type=str,
        default='a',
        help='详情页链接CSS选择器'
    )
    
    args = parser.parse_args()
    
    # 运行演示模式
    if args.demo:
        logger.info("=" * 50)
        logger.info("运行本地演示模式")
        logger.info("=" * 50)
        run_demo()
        return
    
    # 检查URL参数
    if not args.url:
        parser.print_help()
        print("\n错误: 请提供 --url 参数或使用 --demo 运行演示")
        sys.exit(1)
    
    # 构建选择器配置
    selectors = {
        'article_container': 'article',
        'title': args.selector_title,
        'publish_time': args.selector_time,
        'author': args.selector_author,
        'summary': args.selector_summary,
        'detail_link': args.selector_link
    }
    
    # 初始化组件
    crawler = BlogCrawler(
        delay_range=(args.delay_min, args.delay_max)
    )
    storage = DataStorage(output_dir=args.output_dir)
    
    logger.info("=" * 50)
    logger.info("博客文章爬虫启动")
    logger.info("=" * 50)
    logger.info(f"目标URL: {args.url}")
    logger.info(f"最大页数: {args.max_pages}")
    logger.info(f"请求间隔: {args.delay_min}-{args.delay_max}秒")
    
    try:
        # 执行爬取
        posts = crawler.crawl(
            start_url=args.url,
            selectors=selectors,
            max_pages=args.max_pages
        )
        
        # 保存结果
        if posts:
            filepath = storage.save_to_csv(posts, filename=args.output)
            logger.info("=" * 50)
            logger.info("爬取完成！")
            logger.info(f"总文章数: {len(posts)}")
            logger.info(f"结果文件: {filepath}")
            logger.info("=" * 50)
        else:
            logger.warning("未爬取到任何数据，请检查URL和选择器配置")
            
    except KeyboardInterrupt:
        logger.info("\n用户中断操作")
    except Exception as e:
        logger.error(f"运行出错: {e}")
        raise


if __name__ == '__main__':
    main()
