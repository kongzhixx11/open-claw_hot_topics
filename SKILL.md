# Hot Topics Digest Skill

Daily digest of trending content from X (Twitter), Reddit, and AI communities.

## Overview

Delivers personalized hot topics digest twice daily:
- **Morning**: 9:00 AM (before work)
- **Evening**: 7:00 PM (after work)

## Content Sources

### X (Twitter)
- Trending AI topics
- Open source projects
- Tech industry news

### Reddit
- r/ArtificialIntelligence
- r/MachineLearning
- r/LocalLLaMA
- r/quant
- r/algotrading

### Other Sources
- Hacker News (YC)
- GitHub Trending
- AI newsletters

## Commands

### Get Morning Digest

```
/hot_morning
```

Get today's morning digest with:
- X trending AI topics
- Reddit top posts
- GitHub trending projects
- Quant learning resources

### Get Evening Digest

```
/hot_evening
```

Get today's evening digest with:
- Evening roundup
- New discoveries since morning
- Extended reading list

### Get Full Digest

```
/hot_full
```

Get complete daily digest with everything.

### Configure Sources

```
/hot_config --add-reddit r/programming
/hot_config --remove-reddit r/artificial
/hot_config --list
```

Show and modify configured sources.

### Get Specific Topic

```
/hot_ai         # AI news only
/hot_quant      # Quant resources only
/hot_opensource # Open source only
```

## Integration

### Auto-Push (Cron)

Configure cron to auto-push digests:
- Morning: 9:00 AM
- Evening: 7:00 PM

### Output Format

```
🌅 Morning Hot Topics - {date}

🤖 AI News
• [Topic 1](url) - {votes} votes
• [Topic 2](url) - {votes} votes

💻 Open Source
• [Project 1](url) - {stars} stars
• [Project 2](url) - {stars} stars

📊 Quant Learning
• [Resource 1](url)
• [Resource 2](url)

📈 Industry News
• [News 1](url)
• [News 2](url)
```

## Configuration

### Required APIs (Optional)

For full functionality:
- Twitter API (for X trends)
- Reddit API (for subreddit feeds)

For basic functionality (no API needed):
- RSS feeds (Hacker News, GitHub Trending)
- HTML parsing (Reddit top posts)

### Environment Variables

```
# Optional: API keys for advanced features
export TWITTER_BEARER_TOKEN="your-token"
export REDDIT_CLIENT_ID="your-client-id"
export REDDIT_CLIENT_SECRET="your-secret"
```

## Examples

```
You: /hot_morning
Agent: 🌅 Morning Hot Topics - 2026-02-05

🤖 AI News
• DeepSeek's new model beats GPT-4 (2.3k votes)
• Local LLaMA running on phone (1.8k votes)

💻 Open Source
• llama.cpp updates (5k stars) → github.com/ggerganov/llama.cpp
• vLLM 0.6 released (3k stars)

📊 Quant Learning
• "Advances in Financial ML" book released
• New quant interview questions leaked

You: /hot_evening
Agent: 🌙 Evening Hot Topics - 2026-02-05

📰 Afternoon Updates
• New paper from Anthropic
• Meta releases new benchmark

💡 Deep Dives
• Complete guide to RAG systems
• Backtesting pitfalls to avoid

You: /hot_config --list
Agent: 📋 Configured Sources:
  Reddit: r/ArtificialIntelligence, r/MachineLearning, r/LocalLLaMA, r/quant
  X: AI, Opensource, Technology
  GitHub: Trending daily
```

## Requirements

- Python 3 with requests library
- Optional: API keys for Twitter/Reddit
- Internet connection
