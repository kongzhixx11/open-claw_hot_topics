# Hot Topics Digest

Daily morning digest of trending content from AI, Tech, Quant, and Open Source communities.

## Overview

An OpenClaw skill that automatically fetches and summarizes hot topics from multiple sources:
- **V2EX** - Chinese tech community
- **Hacker News** - Tech news and discussions
- **GitHub Trending** - Popular open source projects

## Usage

### As OpenClaw Skill

```bash
/hot_morning      # Morning digest
/hot_evening      # Evening digest
/hot_full         # Full daily digest
/hot_ai           # AI news only
/hot_quant        # Quant resources only
/hot_opensource   # Open source projects only
```

### Command Line

```bash
python3 hot_topics.py --morning    # Morning digest
python3 hot_topics.py --evening    # Evening digest
python3 hot_topics.py --test       # Quick test
```

## Output Example

```
==================================================
🌅 Morning Hot Topics - 2026-02-09
==================================================

## 🤖 AI & Tech News (V2EX)
1. [DeepSeek's new model beats GPT-4](url)
2. [Local LLaMA running on phone](url)

## 📰 Hacker News Top
1. [Show HN: New project](url) ⭐ 500 points
2. [Ask HN: Best practices](url) ⭐ 200 points

## 💻 GitHub Trending
1. [ggerganov/llama.cpp](url) ⭐ 50000
   High-performance LLM inference

==================================================
Generated: 09:15
==================================================
```

## Configuration

### Environment Variables (Optional)

For Reddit API access:
```bash
export REDDIT_CLIENT_ID="your-client-id"
export REDDIT_CLIENT_SECRET="your-secret"
```

### Local Config (`config.json`)

```json
{
  "reddit": ["MachineLearning", "LocalLLaMA", "quant"],
  "x_topics": ["AI", "MachineLearning", "opensource"],
  "github_trending": true,
  "hacker_news": true
}
```

## Cron Setup (Auto-Run)

```bash
# Morning digest at 9:00 AM
0 9 * * * python3 ~/.openclaw/skills/hot-topics/hot_topics.py --morning

# Evening digest at 7:00 PM
0 19 * * * python3 ~/.openclaw/skills/hot-topics/hot_topics.py --evening
```

## Installation for OpenClaw

```bash
# Copy skill files
mkdir -p ~/.openclaw/skills/hot-topics
cp hot_topics.py ~/.openclaw/skills/hot-topics/
cp skill.json ~/.openclaw/skills/hot-topics/
```

## Requirements

- Python 3.7+
- requests library (`pip install requests`)
- curl (for GitHub API)
- Internet connection

## License

MIT
