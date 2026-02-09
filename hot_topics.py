#!/usr/bin/env python3
"""
Hot Topics Digest - Morning and Evening content roundup

Usage:
  python hot_topics.py --morning      # Morning digest
  python hot_topics.py --evening     # Evening digest  
  python hot_topics.py --test       # Quick test
"""

import json
import os
import re
import subprocess
import sys
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime
from html import unescape
from pathlib import Path

# Configuration
CONFIG_FILE = os.path.expanduser("~/.openclaw/skills/hot-topics/config.json")
OUTPUT_DIR = os.path.expanduser("~/.openclaw/skills/hot-topics/output/")
REDDIT_TOKEN_FILE = os.path.expanduser("~/.openclaw/skills/hot-topics/.reddit_token")

# Reddit API Configuration
REDDIT_CLIENT_ID = os.environ.get("REDDIT_CLIENT_ID", "")
REDDIT_CLIENT_SECRET = os.environ.get("REDDIT_CLIENT_SECRET", "")
REDDIT_USER_AGENT = "Sylphi-HotTopics/1.0 (Script)"

# Default sources
DEFAULT_CONFIG = {
    "reddit": ["ArtificialIntelligence", "MachineLearning", "LocalLLaMA", "quant", "algotrading"],
    "github_trending": True,
    "hacker_news": True
}


def load_config():
    """Load configuration."""
    if not os.path.exists(CONFIG_FILE):
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
        with open(CONFIG_FILE, 'w') as f:
            json.dump(DEFAULT_CONFIG, f, indent=2)
        return DEFAULT_CONFIG

    with open(CONFIG_FILE, 'r') as f:
        return json.load(f)


def get_reddit_token():
    """获取 Reddit access_token - 使用 client credentials 流程."""
    global REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET

    # 先从环境变量读取
    REDDIT_CLIENT_ID = os.environ.get("REDDIT_CLIENT_ID", REDDIT_CLIENT_ID)
    REDDIT_CLIENT_SECRET = os.environ.get("REDDIT_CLIENT_SECRET", REDDIT_CLIENT_SECRET)

    # 检查是否有缓存的 token
    if os.path.exists(REDDIT_TOKEN_FILE):
        try:
            with open(REDDIT_TOKEN_FILE, 'r') as f:
                token_data = json.load(f)
                # Token 有效期 1 小时，检查是否快过期
                if token_data.get("expires_at", 0) > datetime.now().timestamp() + 300:
                    return token_data.get("access_token")
        except:
            pass

    # 需要凭证才能获取 token
    if not REDDIT_CLIENT_ID or not REDDIT_CLIENT_SECRET:
        print("  ⚠️ Reddit: 请设置环境变量 REDDIT_CLIENT_ID 和 REDDIT_CLIENT_SECRET", file=sys.stderr)
        return None

    try:
        import base64
        auth = base64.b64encode(f"{REDDIT_CLIENT_ID}:{REDDIT_CLIENT_SECRET}".encode()).decode()

        data = "grant_type=client_credentials"
        headers = {
            "Authorization": f"Basic {auth}",
            "User-Agent": REDDIT_USER_AGENT,
            "Content-Type": "application/x-www-form-urlencoded"
        }

        req = urllib.request.Request(
            "https://www.reddit.com/api/v1/access_token",
            data=data.encode(),
            headers=headers,
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=10) as response:
            result = json.loads(response.read().decode())
            access_token = result.get("access_token")

            # 缓存 token
            if access_token:
                expires_at = datetime.now().timestamp() + result.get("expires_in", 3600)
                with open(REDDIT_TOKEN_FILE, 'w') as f:
                    json.dump({
                        "access_token": access_token,
                        "expires_at": expires_at
                    }, f)

            return access_token
    except Exception as e:
        print(f"  ⚠️ Reddit token error: {e}", file=sys.stderr)
        return None


def fetch_reddit_api(url, limit=3):
    """使用 Reddit API 获取数据（认证版）."""
    token = get_reddit_token()
    if not token:
        return None

    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "User-Agent": REDDIT_USER_AGENT
        }
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        print(f"  ⚠️ Reddit API error: {e}", file=sys.stderr)
        return None


def fetch_url(url, timeout=5):
    """Fetch URL content - 快速超时."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Sylphi-HotTopics/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.read().decode('utf-8')
    except Exception as e:
        print(f"  ⚠️ Fetch failed: {url[:50]}... ({e})", file=sys.stderr)
        return None


def get_reddit_top(subreddit, limit=3):
    """获取 V2EX 技术区热门（替代 Reddit）."""
    try:
        import re
        import requests

        r = requests.get(
            'https://www.v2ex.com/feed/tab/tech.xml',
            timeout=15,
            headers={'User-Agent': 'Mozilla/5.0'}
        )

        if r.status_code != 200 or not r.text or '<entry>' not in r.text:
            return []

        # V2EX 格式: <title>xxx</title> (无 CDATA)
        entries = re.findall(r'<entry>(.*?)</entry>', r.text, re.DOTALL)
        posts = []
        seen_urls = set()
        for entry in entries:
            title_match = re.search(r'<title>(.*?)</title>', entry)
            link_match = re.search(r'<link[^>]*href="([^"]+)"[^>]*>', entry)

            if title_match and link_match:
                title = title_match.group(1)
                url = link_match.group(1).split('#')[0]  # 去掉 #reply 部分
                if len(title) > 10 and url not in seen_urls:
                    seen_urls.add(url)
                    posts.append({
                        "title": unescape(title)[:80],
                        "url": url,
                        "score": 0,
                        "comments": 0,
                        "subreddit": "V2EX"
                    })
                    if len(posts) >= limit:
                        break
        return posts
    except Exception as e:
        print(f"  ⚠️ V2EX error: {e}", file=sys.stderr)
        return []


def get_hacker_news_top(limit=5):
    """Get top stories from Hacker News - 快速版本."""
    try:
        data = fetch_url("https://hacker-news.firebaseio.com/v0/topstories.json", timeout=5)
        if not data:
            return []

        import json
        top_ids = json.loads(data)[:limit]

        stories = []
        for story_id in top_ids[:limit]:
            story_data = fetch_url(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json", timeout=3)
            if story_data:
                story = json.loads(story_data)
                if story and story.get("url"):
                    stories.append({
                        "title": story.get("title", "")[:70],
                        "url": story.get("url"),
                        "score": story.get("score", 0)
                    })
        return stories
    except Exception as e:
        print(f"  ⚠️ HN error: {e}", file=sys.stderr)
        return []


def get_github_trending(limit=5):
    """GitHub Trending - 使用 GitHub API 获取实际数据."""
    try:
        # 计算7天前的日期（GitHub API 需要 ISO 8601 格式）
        from datetime import datetime, timedelta
        seven_days_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

        result = subprocess.run(
            ["curl", "-s", "--max-time", "8",
             f"https://api.github.com/search/repositories?q=created:>{seven_days_ago}+stars:>100&sort=stars&order=desc&per_page=10"],
            capture_output=True, text=True, timeout=12
        )
        if result.returncode == 0:
            import json
            data = json.loads(result.stdout)
            if "items" in data:
                repos = data.get("items", [])[:limit]
                return [
                {
                    "name": r.get("full_name", ""),
                    "stars": r.get("stargazers_count", 0),
                    "desc": (r.get("description", "") or "")[:60],
                    "url": r.get("html_url", "")
                }
                for r in repos
            ]
    except Exception as e:
        print(f"GitHub API error: {e}", file=sys.stderr)

    # 降级：返回静态链接
    return []


def format_digest(digest_type="morning"):
    """Generate formatted digest - 优化版本."""
    config = load_config()
    
    header = f"{'🌅' if digest_type == 'morning' else '🌙'} {'Morning' if digest_type == 'morning' else 'Evening'} Hot Topics - {datetime.now().strftime('%Y-%m-%d')}"
    
    output = []
    output.append("=" * 50)
    output.append(header)
    output.append("=" * 50)
    output.append("")
    
    # V2EX - 显示来源
    output.append("## 🤖 AI & Tech News (V2EX)")
    output.append("")

    # V2EX 只获取一次（忽略 subreddit 参数）
    ai_posts = get_reddit_top("V2EX", 6)

    for i, post in enumerate(ai_posts[:6], 1):
        title = post['title']
        url = post['url']
        output.append(f"{i}. [{title}]({url})")
        output.append("")
    
    # Hacker News
    output.append("## 📰 Hacker News Top")
    output.append("")
    
    hn_stories = get_hacker_news_top(5)
    for i, story in enumerate(hn_stories, 1):
        output.append(f"{i}. [{story['title']}]({story['url']})")
        output.append(f"   ⭐ {story['score']} points")
        output.append("")
    
    # GitHub Trending - 显示链接和star数
    output.append("## 💻 GitHub Trending")
    output.append("")
    github_repos = get_github_trending(5)
    if github_repos:
        for i, repo in enumerate(github_repos, 1):
            output.append(f"{i}. [{repo['name']}]({repo['url']}) ⭐ {repo.get('stars', 0)}")
            if repo.get('desc'):
                output.append(f"   {repo['desc']}")
            output.append("")
    else:
        output.append("- [GitHub Trending](https://github.com/trending)")
        output.append("- [Explore](https://github.com/explore)")
        output.append("")
    
    # Closing
    output.append("=" * 50)
    output.append(f"Generated: {datetime.now().strftime('%H:%M')}")
    output.append("=" * 50)
    
    return "\n".join(output)


def save_digest(digest_type="morning"):
    """Save digest to file."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    digest = format_digest(digest_type)
    
    filename = f"{OUTPUT_DIR}/hot_{digest_type}_{datetime.now().strftime('%Y-%m-%d')}.txt"
    with open(filename, 'w') as f:
        f.write(digest)
    
    return digest, filename


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "--morning"
    
    if command == "--morning":
        digest, _ = save_digest("morning")
        print(digest)
    elif command == "--test":
        print("🧪 Testing hot topics fetch...")
        print(f"Reddit: {len(get_reddit_top('MachineLearning', 2))} posts")
        print(f"HN: {len(get_hacker_news_top(3))} stories")
        print(f"GitHub: {len(get_github_trending(3))} repos")
    else:
        digest, _ = save_digest("morning")
        print(digest)
