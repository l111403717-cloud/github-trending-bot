# -*- coding: utf-8 -*-
"""
主入口文件 - GitHub Trending AI Daily Bot

功能：每日自动采集 GitHub 热门 AI 项目，用 AI 分析后发送邮件报告

流程：
1. 加载配置文件
2. 从 GitHub 采集热门项目
3. 用 AI 分析项目亮点
4. 发送邮件报告
"""
import os
import yaml
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from loguru import logger

# 加载 .env 环境变量
load_dotenv()

# 配置日志：每天最多 10MB，保留 30 天
logger.add("logs/app.log", rotation="10 MB", retention="30 days", level="INFO", encoding="utf-8")


def load_config():
    """加载配置文件 config.yaml"""
    config_path = Path(__file__).parent / "config.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return config


def collect_data(config):
    """第一步：从 GitHub 采集热门项目数据"""
    from collector.github import GitHubCollector
    return GitHubCollector(config).collect()


def analyze_data(data, config):
    """第二步：用 AI 分析项目亮点，生成报告"""
    from summarizer import AISummarizer
    return AISummarizer(config).analyze(data)


def send_report(report, config):
    """第三步：发送邮件报告"""
    from reporter.email_sender import EmailSender
    return EmailSender(config).send(report)


def run_daily_task():
    """执行每日定时任务"""
    logger.info("========== 开始执行每日任务 ==========")
    try:
        # 加载配置
        config = load_config()

        # 第一步：采集数据
        logger.info("📥 第一步：正在采集 GitHub 热门项目...")
        data = collect_data(config)
        if not data:
            logger.error("❌ 采集失败：没有获取到数据")
            return False
        logger.info(f"✅ 采集完成：共 {len(data)} 个项目")

        # 第二步：AI 分析
        logger.info("🤖 第二步：正在用 AI 分析项目...")
        report = analyze_data(data, config)
        if not report:
            logger.error("❌ 分析失败")
            return False
        logger.info("✅ AI 分析完成")

        # 第三步：发送邮件
        logger.info("📧 第三步：正在发送邮件...")
        success = send_report(report, config)
        if success:
            logger.info("🎉 任务完成！邮件已发送")
        else:
            logger.error("❌ 邮件发送失败")
        return success

    except Exception as e:
        logger.error(f"❌ 任务异常：{e}")
        return False


# 程序入口
if __name__ == "__main__":
    run_daily_task()
