# GitHub Trending AI Daily Bot

每日自动采集 GitHub 热门 AI 项目并发送邮件报告。

## 功能

- 🔄 每日定时采集 GitHub Trending 项目
- 🤖 AI 智能分析项目亮点
- 📧 自动发送邮件报告
- 📊 历史数据记录与统计

## 技术栈

- Python 3.10
- Docker & Docker Compose
- GitHub API
- MiMo AI API (智能分析)
- SMTP (邮件发送)

## 项目结构

```
├── app/
│   ├── main.py              # 主入口
│   ├── config.yaml          # 配置文件
│   ├── collector/
│   │   └── github.py        # GitHub 数据采集
│   ├── analyzer/
│   │   └── summarizer.py    # AI 分析总结
│   ├── reporter/
│   │   └── email_sender.py  # 邮件发送
│   └── data/
│       └── history.json     # 历史记录
└── docker-compose.yml       # Docker 部署
```

## 快速开始

### 1. 配置环境变量

复制 `config.yaml.example` 为 `config.yaml`，填入你的配置：

```yaml
analyzer:
  api_key: your_api_key
  model: mimo-v2.5-pro

email:
  sender_email: your_email@gmail.com
  sender_password: your_app_password
  receiver_email: recipient@email.com
```

### 2. Docker 部署

```bash
docker compose up -d
```

### 3. 查看日志

```bash
docker logs -f ai_dev_sandbox
```

## 工作流程

```
定时触发 (每日 9:51)
    ↓
GitHub API 采集热门项目
    ↓
AI 分析项目亮点与价值
    ↓
生成 Markdown 报告
    ↓
发送邮件通知
```

## 服务器部署

- **服务器**: 阿里云 ECS
- **容器**: Docker Compose
- **定时任务**: Crontab (每日 9:51)

## License

MIT
