import csv
from typing import List, Dict


class DataSaver:
    """
    数据保存类，用于将爬取到的博客文章数据保存为不同格式的文件
    """

    @staticmethod
    def save_to_csv(articles: List[Dict[str, str]], filename: str = 'blog_articles.csv') -> bool:
        """
        将文章列表保存为CSV文件

        :param articles: 文章列表，每个元素为包含文章信息的字典
        :param filename: 输出文件名
        :return: 保存成功返回True，失败返回False
        """
        if not articles:
            print("[保存警告] 文章列表为空，无法保存到CSV文件")
            return False

        fieldnames = ['title', 'publish_time', 'author', 'summary', 'url']

        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                for article in articles:
                    writer.writerow({
                        'title': article.get('title', ''),
                        'publish_time': article.get('publish_time', ''),
                        'author': article.get('author', ''),
                        'summary': article.get('summary', ''),
                        'url': article.get('url', '')
                    })
            print(f"[保存成功] 数据已保存到文件: {filename}")
            print(f"[保存信息] 共保存 {len(articles)} 篇文章")
            return True
        except IOError as e:
            print(f"[保存错误] 无法写入CSV文件: {str(e)}")
            return False
        except Exception as e:
            print(f"[保存错误] 保存过程中发生未知错误: {str(e)}")
            return False

    @staticmethod
    def print_summary(articles: List[Dict[str, str]]) -> None:
        """
        在控制台打印爬取结果的摘要信息

        :param articles: 文章列表
        """
        if not articles:
            print("\n[摘要信息] 未爬取到任何文章")
            return

        print("\n" + "=" * 80)
        print(f"[爬取摘要] 共爬取到 {len(articles)} 篇文章")
        print("=" * 80)

        for i, article in enumerate(articles[:5], 1):
            print(f"\n第 {i} 篇文章:")
            print(f"  标题: {article.get('title', 'N/A')[:50]}...")
            print(f"  发布时间: {article.get('publish_time', 'N/A')}")
            print(f"  作者: {article.get('author', 'N/A')}")
            print(f"  链接: {article.get('url', 'N/A')}")

        if len(articles) > 5:
            print(f"\n... 还有 {len(articles) - 5} 篇文章未显示")
        print("=" * 80 + "\n")
