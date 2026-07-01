# -*- coding: utf-8 -*-
from datetime import datetime
from loguru import logger

class AISummarizer:
    def __init__(self, config):
        self.config = config
        self.provider = config["analyzer"]["provider"]
        self.api_key = config["analyzer"]["api_key"]
        self.api_url = config["analyzer"].get("api_url", "")

    def analyze(self, data):
        logger.info("start AI analysis")
        if not data:
            return None
        try:
            prompt = self._build_prompt(data)
            if self.provider == "mimo":
                report = self._call_mimo(prompt)
            else:
                report = self._call_openai(prompt)
            if report:
                return self._format_report(report, data)
            return self._basic_report(data)
        except Exception as e:
            logger.error("analysis failed: %s" % e)
            return self._basic_report(data)

    def _build_prompt(self, data):
        items = []
        for i, item in enumerate(data[:15], 1):
            name = item.get("name", "")
            stars = item.get("stars", 0)
            desc = item.get("desc", "") or ""
            lang = item.get("lang", "") or ""
            items.append("%d. %s (%d stars) [%s] - %s" % (i, name, stars, lang, desc[:80]))
        text = chr(10).join(items)
        today = datetime.now().strftime("%Y-%m-%d")
        p = "You are a tech trend analyst. Analyze these GitHub trending repos." + chr(10) + chr(10)
        p += "Date: " + today + chr(10) + chr(10) + "Repos:" + chr(10) + text + chr(10) + chr(10)
        p += "Please analyze:" + chr(10)
        p += "1. TOP 5 most notable repos and why" + chr(10)
        p += "2. Key trends (AI, web, dev tools, etc.)" + chr(10)
        p += "3. Recommendations for developers" + chr(10)
        p += "Write in Chinese, use emoji, be concise but insightful."
        return p

    def _call_mimo(self, prompt):
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key, base_url=self.api_url, timeout=60)
            resp = client.chat.completions.create(
                model=self.config["analyzer"]["model"],
                messages=[
                    {"role": "system", "content": "You are a tech trend analyst. Output in Chinese."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8, max_tokens=2000
            )
            msg = resp.choices[0].message
            r = msg.content or ""
            if not r and hasattr(msg, "reasoning_content"):
                r = msg.reasoning_content or ""
            return r if r else None
        except Exception as e:
            logger.error("mimo failed: %s" % e)
            return None

    def _call_openai(self, prompt):
        return None

    def _format_report(self, ai_report, data):
        today = datetime.now().strftime("%Y-%m-%d")
        r = "# GitHub Trending 日报" + chr(10) + chr(10)
        r += "日期: " + today + " | " + str(len(data)) + " 个项目" + chr(10) + chr(10)
        r += "---" + chr(10) + chr(10) + ai_report + chr(10) + chr(10) + "---" + chr(10) + chr(10)
        r += "## 热门项目 TOP 10" + chr(10) + chr(10)
        for i, item in enumerate(data[:10], 1):
            name = item.get("name", "")
            stars = item.get("stars", 0)
            desc = item.get("desc", "") or ""
            lang = item.get("lang", "") or ""
            r += "%d. %s (%d) [%s]" % (i, name, stars, lang) + chr(10)
            if desc:
                r += "   " + desc[:100] + chr(10)
        r += chr(10) + "---" + chr(10) + "AI 自动生成" + chr(10)
        return r

    def _basic_report(self, data):
        today = datetime.now().strftime("%Y-%m-%d")
        r = "# GitHub Trending" + chr(10) + chr(10) + "Date: " + today + chr(10) + chr(10)
        for i, item in enumerate(data[:10], 1):
            r += "%d. %s (%d)" % (i, item.get("name", ""), item.get("stars", 0)) + chr(10)
        return r