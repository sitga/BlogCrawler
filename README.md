# BlogCrawler - 博客文章爬虫工具

一个开箱即用的博客文章爬虫工具，使用 Python + BeautifulSoup4 + Requests 开发，支持自动爬取博客列表页的文章信息。

## ✨ 功能特性

- 📝 **自动爬取**：文章标题、发布时间、作者、摘要、详情页链接
- 🔄 **分页支持**：自动识别下一页链接，支持多页爬取
- 💾 **数据保存**：将结果保存为 CSV 文件（Excel 可直接打开）
- 🛡️ **防封策略**：请求头伪装 + 随机延时，降低被封禁风险
- ❌ **异常处理**：网络错误、页面解析失败时提供友好提示
- 🎯 **开箱即用**：无需复杂配置，安装依赖后即可使用

## 📋 环境要求

- Python 3.7+
- pip（Python 包管理工具）

## 🚀 快速开始

### 1. 安装依赖

```bash
cd BlogCrawler
pip install -r requirements.txt
```

### 2. 基础使用

```bash
# 爬取指定博客（默认参数）
python main.py -u "https://your-blog-url.com/blog"

# 指定爬取页数和输出文件名
python main.py -u "https://your-blog-url.com/blog" -p 5 -o my_articles.csv
```

## 📖 详细使用说明

### 命令行参数

| 参数 | 简写 | 说明 | 默认值 | 示例 |
|------|------|------|--------|------|
| `--url` | `-u` | 目标博客列表页URL（必填） | - | `-u "https://example.com/blog"` |
| `--pages` | `-p` | 最大爬取页数 | 10 | `-p 20` |
| `--output` | `-o` | 输出CSV文件名 | blog_articles.csv | `-o result.csv` |
| `--delay` | `-d` | 请求延迟范围（秒），两个参数分别为最小和最大延迟 | 1.0 3.0 | `-d 2 5` |
| `--timeout` | `-t` | 请求超时时间（秒） | 10 | `-t 15` |

### 使用示例

#### 示例1：基础爬取
```bash
python main.py -u "https://www.ruanyifeng.com/blog/"
```
爬取阮一峰的网络日志，默认最多10页，结果保存到 `blog_articles.csv`

#### 示例2：指定爬取页数
```bash
python main.py -u "https://blog.csdn.net/" -p 5
```
爬取CSDN博客首页5页内容

#### 示例3：自定义输出文件名
```bash
python main.py -u "https://www.cnblogs.com/" -o cnblogs_articles.csv
```
爬取博客园文章并保存到指定文件名

#### 示例4：调整请求频率
```bash
python main.py -u "https://juejin.cn/" -d 2 5 -t 15
```
设置2-5秒随机延迟，超时时间15秒，适合反爬较严格的网站

## 📂 文件结构说明

```
BlogCrawler/
├── main.py          # 主程序入口，命令行参数解析
├── blog_crawler.py  # 爬虫核心模块，包含爬取逻辑
├── data_saver.py    # 数据保存模块，CSV文件处理
├── requirements.txt # 项目依赖列表
└── README.md        # 使用说明文档
```

## 🎯 支持的博客类型

本工具具有良好的通用性，支持绝大多数采用标准HTML结构的博客网站，包括但不限于：

- 独立博客（如 Wordpress、Typecho 等）
- 技术博客平台（CSDN、博客园、掘金、思否等）
- 资讯类网站的文章列表
- 个人博客站点

**注意**：对于动态加载（JavaScript 渲染）的内容，需要配合 Selenium 或 Playwright 使用。

## ⚙️ 高级配置

### 修改选择器以适配特定网站

如果默认选择器无法正确解析目标网站，可以修改 `blog_crawler.py` 中的相关选择器：

```python
# 修改标题选择器（_extract_title 方法）
title_selectors = [
    'h1 a', 'h2 a', '.your-custom-selector a'  # 添加自定义选择器
]
```

### 模块调用示例

你也可以在自己的Python代码中直接调用爬虫模块：

```python
from blog_crawler import BlogCrawler
from data_saver import DataSaver

# 创建爬虫实例
crawler = BlogCrawler(delay_range=(1, 3))

# 开始爬取
articles = crawler.crawl(
    start_url="https://example.com/blog",
    max_pages=5
)

# 保存结果
DataSaver.save_to_csv(articles, "my_articles.csv")
```

## ❓ 常见问题

### Q1: 爬取结果为空怎么办？

A: 可能的原因和解决方法：
1. 检查URL是否正确，确保是文章列表页而非详情页
2. 尝试增加延迟时间：`-d 3 6`
3. 目标网站可能有反爬机制，可以尝试更换User-Agent
4. 目标网站是动态加载的（JavaScript渲染），需要使用Selenium等工具

### Q2: 编码问题导致CSV乱码？

A: 本工具使用 `utf-8-sig` 编码保存CSV文件，Excel打开一般不会乱码。如果仍有问题：
1. 尝试用WPS打开
2. 或在Excel中选择"数据"->"从文本/CSV导入"，选择UTF-8编码

### Q3: 如何停止爬取？

A: 按 `Ctrl + C` 可以安全终止爬取过程。

## 📜 开源协议

MIT License

## 🤝 贡献说明

欢迎提交 Issue 和 Pull Request 来改进这个工具！
