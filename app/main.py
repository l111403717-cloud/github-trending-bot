# -*- coding: utf-8 -*-
import os
import yaml
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from loguru import logger

load_dotenv()
logger.add("logs/app.log", rotation="10 MB", retention="30 days", level="INFO", encoding="utf-8")

def load_config():
    config_path = Path(__file__).parent / "config.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return config

def collect_data(config):
    from collector.github import GitHubCollector
    return GitHubCollector(config).collect()

def analyze_data(data, config):
    from summarizer import AISummarizer
    return AISummarizer(config).analyze(data)

def send_report(report, config):
    from reporter.email_sender import EmailSender
    return EmailSender(config).send(report)

def run_daily_task():
    logger.info("start daily task")
    try:
        config = load_config()
        logger.info("step 1: collect data")
        data = collect_data(config)
        if not data:
            logger.error("no data collected")
            return False
        logger.info("collected %d items" % len(data))
        logger.info("step 2: AI analysis")
        report = analyze_data(data, config)
        if not report:
            logger.error("analysis failed")
            return False
        logger.info("step 3: send email")
        success = send_report(report, config)
        if success:
            logger.info("task done!")
        else:
            logger.error("email failed")
        return success
    except Exception as e:
        logger.error("task failed: %s" % e)
        return False

if __name__ == "__main__":
    run_daily_task()
