# AI News Bot

每天自动抓取 X.com 上的 AI 热点新闻，生成摘要和点评。

## 快速开始

### 1. 安装依赖

```bash
cd ai-news-bot
pip install -r requirements.txt
playwright install chromium
playwright install-deps  # Linux 需要
```

### 2. 配置 API Key

```bash
export DEEPSEEK_API_KEY="your-deepseek-api-key"
```

### 3. 登录 X.com

首次使用需要手动登录保存 cookies：

```bash
python login_x.py
```

会打开浏览器，手动登录后按 Enter 保存 cookies。

### 4. 运行

```bash
# 立即运行
python main.py

# 调试模式（不调用 AI）
python main.py --dry-run

# 只抓取部分账号
python main.py --accounts OpenAI AnthropicAI

# 查看某天的输出
python main.py --date 2024-01-16 --skip-scrape
```

## 定时任务

```bash
# 编辑 crontab
crontab -e

# 每天 7:30 执行
30 7 * * * cd /path/to/ai-news-bot && /usr/bin/python3 main.py >> /var/log/ai-news-bot.log 2>&1
```

## 输出示例

```
🔥 GPT-5 下周发布
摘要：OpenAI 宣布 GPT-5 将于下周发布，支持实时视频理解
💬 钱包：你们聊，我先走了
🔗 https://x.com/OpenAI/status/xxx
```

## 文件结构

```
ai-news-bot/
├── main.py           # 主入口
├── scraper.py        # 爬虫模块
├── processor.py      # AI 处理模块
├── config.py         # 配置文件
├── login_x.py        # X.com 登录助手
├── requirements.txt  # 依赖
├── cookies/          # 登录 cookies
└── output/           # 输出目录
```

## 注意事项

1. **Cookies 有效期**：X.com cookies 可能会过期，如果抓取失败请重新运行 `login_x.py`
2. **频率限制**：建议每天只运行 1 次，避免被 X.com 限制
3. **代理**：如果服务器在国内，需要配置代理访问 X.com
