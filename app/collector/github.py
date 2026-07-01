# -*- coding: utf-8 -*-
"""
GitHub 数据采集器

功能：
1. 从 GitHub API 获取最近 7 天的热门项目
2. 按关键词分类：AI 相关、酷炫项目、其他
3. 随机选择项目，避免重复
4. 保存历史记录
"""
import json, requests, random
from datetime import datetime, timezone, timedelta
from pathlib import Path
from loguru import logger

# 北京时间时区 (UTC+8)
CST = timezone(timedelta(hours=8))

# AI 相关关键词 - 用于筛选 AI 项目
AI_KEYWORDS = [
    "llm", "gpt", "claude", "gemini", "ai", "machine-learning",
    "deep-learning", "neural", "transformer", "diffusion",
    "voice-clone", "text-to-speech", "image-generation",
    "agent", "rag", "embedding", "fine-tune", "lora", "chatbot"
]

# 酷炫项目关键词 - 用于筛选有趣项目
COOL_KEYWORDS = [
    "voice clone", "one-click", "browser agent", "ai assistant",
    "image upscale", "video generation", "3d", "magic",
    "instant", "no-code", "docker", "one-liner", "self-hosted",
    "openai", "anthropic", "stable-diffusion", "whisper", "tts",
    "upscale", "restore", "enhance", "generate"
]


class GitHubCollector:
    """GitHub 热门项目采集器"""

    def __init__(self, config):
        self.config = config
        # GitHub API 请求头
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "AI-Daily-Bot"
        }
        # 历史记录文件路径
        self.history_file = Path(config["storage"]["history_file"])

    def _get_target_count(self):
        """获取目标采集数量（默认 30 个）"""
        return 30

    def _is_ai_project(self, repo):
        """判断是否是 AI 相关项目"""
        name = repo.get("name", "") or ""
        desc = repo.get("desc", "") or ""
        text = (name + " " + desc).lower()
        return any(kw in text for kw in AI_KEYWORDS)

    def _is_cool_project(self, repo):
        """判断是否是酷炫项目"""
        name = repo.get("name", "") or ""
        desc = repo.get("desc", "") or ""
        text = (name + " " + desc).lower()
        return any(kw in text for kw in COOL_KEYWORDS)

    def collect(self):
        """
        主采集函数

        流程：
        1. 调用 GitHub API 获取热门项目
        2. 按关键词分类（AI > 酷炫 > 其他）
        3. 随机打乱顺序
        4. 保存到历史记录
        """
        logger.info("🔍 开始采集 GitHub Trending 项目...")
        target = self._get_target_count()

        # 获取所有热门项目
        all_data = self._get_trending()
        if not all_data:
            logger.warning("⚠️ 没有获取到任何数据")
            return []

        # 按类型分类
        ai_posts = [r for r in all_data if self._is_ai_project(r)]
        cool_posts = [r for r in all_data if self._is_cool_project(r)]
        others = [r for r in all_data if r not in ai_posts and r not in cool_posts]

        # 随机打乱每个分类
        random.shuffle(ai_posts)
        random.shuffle(cool_posts)
        random.shuffle(others)

        # 合并：AI 项目优先，然后是酷炫项目，最后是其他
        final = ai_posts + cool_posts + others
        final = final[:target]

        # 保存历史记录
        if final:
            self._save(final)

        logger.info(f"✅ 采集完成：{len(ai_posts)} 个 AI 项目，{len(cool_posts)} 个酷炫项目，{len(final) - len(ai_posts) - len(cool_posts)} 个其他项目")
        return final

    def _get_trending(self):
        """调用 GitHub API 获取热门项目"""
        results = []
        try:
            url = "https://api.github.com/search/repositories"
            # 计算 7 天前的日期
            week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")

            # 搜索参数：最近 7 天创建的 AI 相关项目，按星标数排序
            params = {
                "q": "ai OR llm OR chatbot OR voice-clone OR image-generation created:>" + week_ago,
                "sort": "stars",
                "order": "desc",
                "per_page": 30,
                "page": 1
            }

            logger.info("🌐 正在请求 GitHub API...")
            r = requests.get(url, params=params, headers=self.headers, timeout=30)

            if r.status_code == 200:
                for item in r.json().get("items", []):
                    results.append({
                        "name": item.get("full_name"),           # 项目全名
                        "stars": item.get("stargazers_count"),   # 星标数
                        "desc": item.get("description", ""),     # 描述
                        "url": item.get("html_url"),             # GitHub 链接
                        "lang": item.get("language"),            # 编程语言
                        "topics": item.get("topics", []),        # 标签
                        "time": datetime.now().isoformat(),       # 采集时间
                        "source": "github"                       # 数据来源
                    })
                logger.info(f"📦 获取到 {len(results)} 个项目")
            else:
                logger.warning(f"⚠️ API 请求失败：{r.status_code}")

        except Exception as e:
            logger.warning(f"❌ 请求异常：{e}")

        return results

    def _save(self, data):
        """保存采集数据到历史记录文件"""
        try:
            # 确保目录存在
            self.history_file.parent.mkdir(parents=True, exist_ok=True)

            # 读取历史记录
            history = []
            if self.history_file.exists():
                with open(self.history_file, "r", encoding="utf-8") as f:
                    history = json.load(f)

            # 添加今天的记录
            today = datetime.now().strftime("%Y-%m-%d")
            history.append({
                "date": today,
                "data": data,
                "count": len(data)
            })

            # 只保留最近 30 天的记录
            history = history[-30:]

            # 写入文件
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump(history, f, ensure_ascii=False, indent=2)

            logger.info(f"💾 历史记录已保存：{self.history_file}")

        except Exception as e:
            logger.error(f"❌ 保存失败：{e}")
