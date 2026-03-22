# 博客文章爬虫工具

基于 Python + BeautifulSoup4 + requests 开发的博客文章爬虫，支持自动分页、数据导出和异常处理。

## 功能特性

- 自动爬取文章标题、发布时间、作者、摘要、详情页链接
- 智能分页识别，自动跟踪下一页
- 结果导出为 CSV 文件（UTF-8 编码，兼容 Excel）
- 请求头伪装 + 随机延时，降低被封风险
- 完善的异常处理：网络错误、解析失败友好提示
- 模块化设计，易于扩展和维护

## 项目结构

```
BlogCrawler/
├── crawler.py      # 爬虫核心模块
├── storage.py      # 数据存储模块
├── main.py         # 主程序入口
├── README.md       # 使用说明
└── output/         # 输出目录（自动生成）
```

## 环境要求

- Python 3.8+
- 依赖包：
  ```
  beautifulsoup4
  requests
  ```

## 安装依赖

```bash
pip install beautifulsoup4 requests
```

## 快速开始

### 1. 运行演示（无需外部URL）

```bash
python main.py --demo
```

演示模式会：
1. 创建本地示例HTML文件
2. 启动本地HTTP服务器
3. 自动爬取示例数据
4. 保存结果到 `output/demo_result.csv`

### 2. 爬取指定博客

```bash
python main.py --url "https://example.com/blog"
```

### 3. 高级用法

```bash
# 爬取多页，限制最大5页
python main.py --url "https://example.com/blog" --max-pages 5

# 指定输出文件名
python main.py --url "https://example.com/blog" --output myblog.csv

# 调整请求间隔（防封）
python main.py --url "https://example.com/blog" --delay-min 2 --delay-max 5

# 自定义CSS选择器（适配特定网站）
python main.py --url "https://example.com/blog" \
  --selector-title "h1.entry-title" \
  --selector-time ".post-date" \
  --selector-author ".author-name"
```

## 命令行参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--demo` | 运行本地演示模式 | - |
| `--url` | 目标博客列表页URL | - |
| `--max-pages` | 最大爬取页数 | 10 |
| `--output` | 输出CSV文件名 | 自动生成 |
| `--output-dir` | 输出目录 | `./output` |
| `--delay-min` | 最小请求间隔（秒） | 1.0 |
| `--delay-max` | 最大请求间隔（秒） | 3.0 |
| `--selector-title` | 标题CSS选择器 | `h1, h2, h3, .title` |
| `--selector-time` | 发布时间选择器 | `.date, .time, time` |
| `--selector-author` | 作者选择器 | `.author, .byline` |
| `--selector-summary` | 摘要选择器 | `.summary, .excerpt` |
| `--selector-link` | 链接选择器 | `a` |

## 代码示例

### 基础用法

```python
from crawler import BlogCrawler
from storage import DataStorage

# 初始化
crawler = BlogCrawler()
storage = DataStorage()

# 爬取数据
posts = crawler.crawl(
    start_url="https://example.com/blog",
    max_pages=5
)

# 保存结果
storage.save_to_csv(posts)
```

### 自定义选择器

```python
# 针对特定网站配置选择器
selectors = {
    'article_container': 'article.post-item',
    'title': 'h2.entry-title a',
    'publish_time': 'time.entry-date',
    'author': 'span.author vcard',
    'summary': 'div.entry-summary p',
    'detail_link': 'h2.entry-title a'
}

posts = crawler.crawl(
    start_url="https://example.com/blog",
    selectors=selectors,
    max_pages=3
)
```

### 自定义解析函数

```python
def custom_parser(html: str, base_url: str) -> List[BlogPost]:
    """自定义页面解析逻辑"""
    from bs4 import BeautifulSoup
    
    soup = BeautifulSoup(html, 'html.parser')
    posts = []
    
    # 自定义解析逻辑
    for item in soup.select('.custom-article'):
        post = BlogPost(
            title=item.select_one('.title').text,
            publish_time=item.select_one('.date').text,
            author=item.select_one('.author').text,
            summary=item.select_one('.desc').text,
            detail_url=item.select_one('a')['href']
        )
        posts.append(post)
    
    return posts

# 使用自定义解析器
posts = crawler.crawl(
    start_url="https://example.com/blog",
    custom_parser=custom_parser,
    max_pages=5
)
```

## 输出格式

CSV文件包含以下字段：

| 字段 | 说明 |
|------|------|
| 标题 | 文章标题 |
| 发布时间 | 文章发布日期/时间 |
| 作者 | 文章作者 |
| 摘要 | 文章摘要/简介 |
| 详情页链接 | 文章完整内容的URL |

## 常见问题

### Q: 如何适配特定网站？

A: 使用浏览器开发者工具（F12）查看文章元素的CSS类名，然后通过命令行参数或代码中的 `selectors` 配置。

### Q: 爬取速度太慢？

A: 可以调整延时参数，但建议保持合理的请求间隔（至少1秒），避免对目标服务器造成压力。

```bash
python main.py --url "..." --delay-min 0.5 --delay-max 1
```

### Q: 遇到反爬机制？

A: 可以尝试：
1. 增大延时范围
2. 使用代理（需修改 `crawler.py` 添加代理支持）
3. 更换 User-Agent

### Q: 如何爬取需要登录的网站？

A: 目前版本不支持登录，可以：
1. 手动获取 Cookie 后修改 `crawler.py` 添加 Cookie
2. 使用 Selenium 等工具处理登录

## 注意事项

1. 请遵守目标网站的 robots.txt 规则
2. 合理控制爬取频率，不要对服务器造成过大压力
3. 仅供学习研究使用，请勿用于非法用途
4. 尊重版权，爬取的内容请勿商用

## 扩展开发

### 添加代理支持

在 `crawler.py` 的 `__init__` 方法中添加：

```python
self.proxies = {
    'http': 'http://proxy.example.com:8080',
    'https': 'https://proxy.example.com:8080'
}
```

在 `_make_request` 中使用：

```python
response = self.session.get(url, proxies=self.proxies, ...)
```

### 添加数据库存储

在 `storage.py` 中添加：

```python
import sqlite3

class DatabaseStorage:
    def save_to_sqlite(self, posts: List[BlogPost], db_path: str):
        conn = sqlite3.connect(db_path)
        # ... 实现存储逻辑
```

## License

MIT License
