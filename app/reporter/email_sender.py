# -*- coding: utf-8 -*-
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from loguru import logger

class EmailSender:
    def __init__(self, config):
        self.config = config
        self.smtp_server = config["email"]["smtp_server"]
        self.smtp_port = 465  # 使用 SSL 端口
        self.sender_email = config["email"]["sender_email"]
        self.sender_password = config["email"]["sender_password"]
        self.receiver_email = config["email"]["receiver_email"]

    def send(self, report):
        logger.info("sending email")
        if not report:
            return False
        try:
            msg = MIMEMultipart("alternative")
            today = datetime.now().strftime("%Y-%m-%d")
            msg["Subject"] = "GitHub Trending Daily " + today
            msg["From"] = self.sender_email
            msg["To"] = self.receiver_email
            # summarizer 已经生成完整 HTML，直接使用
            msg.attach(MIMEText(report, "html", "utf-8"))
            logger.info("sending to " + self.receiver_email)
            # 使用 SSL 连接（465端口）
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, self.receiver_email, msg.as_string())
            logger.info("email sent")
            return True
        except Exception as e:
            logger.error("email failed: %s" % e)
            return False
