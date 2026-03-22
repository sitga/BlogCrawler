#!/usr/bin/env python3
"""
博客文章爬虫工具主程序入口
"""

import argparse
import sys

from blog_crawler import BlogCrawler
from data_saver import DataSaver


def main():
    """
    主函数：解析命令行参数并执行爬取任务
    """
    parser = argparse.ArgumentParser(
        description='博客文章爬虫工具 - 自动爬取博客列表页的文章信息',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python main.py -u "https://example.com/blog"
  python main.py -u "https://example.com/blog/page/1" -p 5
  python main.py -u "https://example.com/blog" -o my_articles.csv
        """
    )

    parser.add_argument(
        '-u', '--url',
        required=True,
        help='目标博客列表页的URL（必填）'
    )

    parser.add_argument(
        '-p', '--pages',
        type=int,
        default=10,
        help='最大爬取页数（默认：10页）'
    )

    parser.add_argument(
        '-o', '--output',
        default='blog_articles.csv',
        help='输出CSV文件名（默认：blog_articles.csv）'
    )

    parser.add_argument(
        '-d', '--delay',
        type=float,
        nargs=2,
        default=[1.0, 3.0],
        metavar=('MIN', 'MAX'),
        help='请求延迟范围（秒），格式：-d 1 3 表示1-3秒随机延迟（默认：1.0 3.0）'
    )

    parser.add_argument(
        '-t', '--timeout',
        type=int,
        default=10,
        help='请求超时时间（秒，默认：10秒）'
    )

    args = parser.parse_args()

    print("=" * 70)
    print("博客文章爬虫工具 v1.0")
    print("=" * 70)

    if not args.url.startswith(('http://', 'https://')):
        print("[错误] URL必须以 http:// 或 https:// 开头")
        sys.exit(1)

    try:
        crawler = BlogCrawler(
            delay_range=(args.delay[0], args.delay[1]),
            timeout=args.timeout
        )

        articles = crawler.crawl(
            start_url=args.url,
            max_pages=args.pages
        )

        DataSaver.print_summary(articles)

        if articles:
            DataSaver.save_to_csv(articles, args.output)

    except KeyboardInterrupt:
        print("\n[用户中断] 爬取任务被用户终止")
        sys.exit(0)
    except Exception as e:
        print(f"[严重错误] 爬取过程中发生未知错误: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
