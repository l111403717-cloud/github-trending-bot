# -*- coding: utf-8 -*-
import json, requests, random
from datetime import datetime, timezone, timedelta
from pathlib import Path
from loguru import logger

# 截止时间：北京时间 2026-06-27 23:59:00
CST = timezone(timedelta(hours=8))
DEADLINE_CST = datetime(2026, 6, 27, 23, 59, 0, tzinfo=CST)

AI_KEYWORDS = [
    "llm", "gpt", "claude", "gemini", "ai", "machine-learning",
    "deep-learning", "neural", "transformer", "diffusion",
    "voice-clone", "text-to-speech", "image-generation",
    "agent", "rag", "embedding", "fine-tune", "lora", "chatbot"
]

COOL_KEYWORDS = [
    "voice clone", "one-click", "browser agent", "ai assistant",
    "image upscale", "video generation", "3d", "magic",
    "instant", "no-code", "docker", "one-liner", "self-hosted",
    "openai", "anthropic", "stable-diffusion", "whisper", "tts",
    "upscale", "restore", "enhance", "generate"
]


class GitHubCollector:
    def __init__(self, config):
        self.config = config
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "AI-Daily-Bot"
        }
        self.history_file = Path(config["storage"]["history_file"])

    def _is_deadline_passed(self):
        return datetime.now(CST) >= DEADLINE_CST

    def _get_target_count(self):
        if self._is_deadline_passed():
            count = random.randint(3, 4)
            logger.info("极简模式: %d 项目" % count)
            return count
        else:
            logger.info("狂欢模式: 50 项目")
            return 50

    def _is_ai_project(self, repo):
        name = repo.get("name", "") or ""
        desc = repo.get("desc", "") or ""
        text = (name + " " + desc).lower()
        return any(kw in text for kw in AI_KEYWORDS)

    def _is_cool_project(self, repo):
        name = repo.get("name", "") or ""
        desc = repo.get("desc", "") or ""
        text = (name + " " + desc).lower()
        return any(kw in text for kw in COOL_KEYWORDS)

    def collect(self):
        logger.info("collecting GitHub Trending")
        target = self._get_target_count()
        all_data = self._get_trending()
        if not all_data:
            logger.warning("no data fetched")
            return []

        # 分类筛选
        ai_posts = [r for r in all_data if self._is_ai_project(r)]
        cool_posts = [r for r in all_data if self._is_cool_project(r)]
        others = [r for r in all_data if r not in ai_posts and r not in cool_posts]

        random.shuffle(ai_posts)
        random.shuffle(cool_posts)
        random.shuffle(others)

        final = ai_posts + cool_posts + others
        final = final[:target]

        if final:
            self._save(final)
        logger.info("collected %d repos" % len(final))
        return final

    def _get_trending(self):
        results = []
        try:
            url = "https://api.github.com/search/repositories"
            week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
            params = {
                "q": "ai OR llm OR chatbot OR voice-clone OR image-generation created:>" + week_ago,
                "sort": "stars",
                "order": "desc",
                "per_page": 30,
                "page": 1
            }
            logger.info("fetching GitHub API...")
            r = requests.get(url, params=params, headers=self.headers, timeout=30)
            if r.status_code == 200:
                for item in r.json().get("items", []):
                    results.append({
                        "name": item.get("full_name"),
                        "stars": item.get("stargazers_count"),
                        "desc": item.get("description", ""),
                        "url": item.get("html_url"),
                        "lang": item.get("language"),
                        "topics": item.get("topics", []),
                        "time": datetime.now().isoformat(),
                        "source": "github"
                    })
            else:
                logger.warning("fetch failed: %s" % r.status_code)
        except Exception as e:
            logger.warning("fetch failed: %s" % e)
        return results

    def _save(self, data):
        try:
            self.history_file.parent.mkdir(parents=True, exist_ok=True)
            history = []
            if self.history_file.exists():
                with open(self.history_file, "r", encoding="utf-8") as f:
                    history = json.load(f)
            today = datetime.now().strftime("%Y-%m-%d")
            history.append({"date": today, "data": data, "count": len(data)})
            history = history[-30:]
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump(history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error("save failed: %s" % e)
