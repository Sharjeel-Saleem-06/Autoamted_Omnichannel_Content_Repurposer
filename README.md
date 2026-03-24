# Omnichannel Content Repurposer

> A multi-agent AI system that transforms YouTube video transcripts into platform-optimized content: blog posts, tweets, and LinkedIn posts — all powered by **Claude (Anthropic API)** and orchestrated with **LangGraph**.

---

## Architecture

```
YouTube URL
    │
    ▼
┌──────────────────┐
│ Transcript Tool   │  youtube-transcript-api (no API key needed)
└──────────────────┘
    │
    ▼  transcript text
┌──────────────────────────────────────────────────┐
│                LangGraph StateGraph              │
│                                                  │
│  ┌─────────┐   ┌──────────┐   ┌──────────────┐  │
│  │  Blog   │──▶│ Twitter  │──▶│  LinkedIn    │  │
│  │  Agent  │   │  Agent   │   │   Agent      │  │
│  └─────────┘   └──────────┘   └──────────────┘  │
│       │              │              │            │
│       ▼              ▼              ▼            │
│  ┌──────────────────────────────────────────┐   │
│  │           Editor Agent (QA)              │   │
│  │   Reviews all content • Quality score    │   │
│  └──────────────────────────────────────────┘   │
└──────────────────────────────────────────────────┘
    │
    ▼
output/
├── {video_id}_blog.md
├── {video_id}_tweets.json
├── {video_id}_linkedin.txt
└── {video_id}_full_package.json
```

---

## Quick Start

```bash
# 1. Clone and enter the project
cd Omnichannel_Content_Repurposer

# 2. Create virtual environment
python -m venv venv && source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment
cp .env.example .env
# Edit .env and add your Anthropic API key

# 5. Run the demo
python -m src.main demo

# 6. Repurpose a real YouTube video
python -m src.main repurpose "https://www.youtube.com/watch?v=VIDEO_ID"
```

---

## Commands

| Command | Description | Cost |
|---------|-------------|------|
| `python -m src.main` | Interactive menu | varies |
| `python -m src.main demo` | Demo with built-in sample | ~$0.03 |
| `python -m src.main repurpose <URL>` | Full pipeline on real video | ~$0.03-0.08 |
| `python -m src.main transcript <URL>` | Just fetch transcript (free) | $0.00 |

---

## Project Structure

```
Omnichannel_Content_Repurposer/
├── src/
│   ├── agents/
│   │   ├── base_agent.py       # BaseContentAgent: API calls, JSON parsing, cost tracking
│   │   ├── blog_agent.py       # Blog writer (800-1200 word SEO article)
│   │   ├── twitter_agent.py    # Tweet crafter (5 standalone tweets, <280 chars)
│   │   ├── linkedin_agent.py   # LinkedIn ghostwriter (150-250 words)
│   │   └── editor_agent.py     # Quality reviewer + package compiler
│   ├── graph/
│   │   └── workflow.py         # LangGraph StateGraph pipeline
│   ├── prompts/
│   │   └── system_prompts.py   # Expert system prompts (4 agents)
│   ├── tools/
│   │   └── youtube.py          # YouTube transcript extractor
│   ├── config.py               # Centralized configuration
│   └── main.py                 # CLI entry point
├── tests/
│   └── sample_transcripts/     # Sample data for demos
├── output/                     # Generated content (gitignored)
├── docs/
│   ├── GLOSSARY.md
│   ├── HOW_IT_WORKS.md
│   ├── USAGE_AND_FEATURES.md
│   └── INTERVIEW_GUIDE.md
├── requirements.txt
├── .env.example
└── README.md
```

---

## Tech Stack

| Technology | Purpose |
|------------|---------|
| **Anthropic Claude API** | LLM for all content generation |
| **claude-haiku-4-5-20251001** | Fast, cost-effective model (~$0.03/run) |
| **LangGraph** | Multi-agent orchestration with shared state |
| **youtube-transcript-api** | Transcript extraction (no API key) |
| **Python 3.10+** | Core language |

---

## Agent Details

| Agent | Role | Output |
|-------|------|--------|
| **Blog Agent** | SEO content strategist | 800-1200 word markdown article |
| **Twitter Agent** | Viral social media strategist | 5 standalone tweets (JSON) |
| **LinkedIn Agent** | Thought leadership ghostwriter | 150-250 word post |
| **Editor Agent** | Editorial director + QA | Quality-scored content package |

---

## Prompt Engineering Techniques Used

- **Role Prompting**: Each agent has a distinct expert persona
- **XML Tags**: `<role>`, `<task>`, `<rules>`, `<output_format>`, `<transcript>`
- **Chain-of-Thought**: "Think step by step" instructions
- **Structured Output**: Enforced JSON schemas for tweets and editor
- **Few-shot Guidance**: Format examples embedded in prompts
- **Platform Constraints**: Character limits, word counts, SEO rules

---

## JD Qualification Coverage

| JD Requirement | Implementation |
|----------------|----------------|
| Production-grade Claude integrations | Direct Anthropic API with error handling, cost tracking |
| Advanced prompt engineering | 4 expert prompts with Role/XML/CoT/JSON techniques |
| Multi-step agent workflows | LangGraph StateGraph: 4-agent sequential pipeline |
| Orchestration frameworks | LangGraph with shared state + Annotated list |
| Cost & performance tracking | Per-agent token counts, latency, USD cost table |
| External API integration | youtube-transcript-api for real video transcripts |
| Structured outputs | Enforced JSON for tweets + editor package |

---

## Documentation

- **[GLOSSARY](docs/GLOSSARY.md)** — Definitions of all technical terms
- **[HOW_IT_WORKS](docs/HOW_IT_WORKS.md)** — Step-by-step workflow mechanism
- **[USAGE & FEATURES](docs/USAGE_AND_FEATURES.md)** — How to run + feature list
- **[INTERVIEW GUIDE](docs/INTERVIEW_GUIDE.md)** — Demo script + Q&A for interview
