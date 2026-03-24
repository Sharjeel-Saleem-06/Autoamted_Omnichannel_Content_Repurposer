# Usage & Features

Complete guide on how to run the Omnichannel Content Repurposer and everything it can do.

---

## Prerequisites

- **Python 3.10+**
- **Anthropic API key** with Claude access
- **Internet connection** for YouTube transcript fetching (not needed for demo mode)

---

## Setup

```bash
# 1. Enter the project
cd Omnichannel_Content_Repurposer

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate       # macOS / Linux
# venv\Scripts\activate        # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env and add your Anthropic API key
```

---

## Commands

### 1. Interactive Menu (Default)

```bash
python -m src.main
```

Launches a numbered menu where you choose any mode. Best for live demos.

**What you see:**

```
  [1] Repurpose a YouTube Video  — paste a URL, get blog + tweets + LinkedIn
  [2] Demo (Sample Transcript)   — see the pipeline with built-in content
  [3] Fetch Transcript Only      — just download a video's transcript
  [q] Quit
```

### 2. Demo Mode (Built-in Sample)

```bash
python -m src.main demo
```

- Uses a pre-loaded transcript about AI and multi-agent systems
- No internet connection needed
- Cost: ~$0.03
- Time: ~55 seconds
- Generates: blog post + 5 tweets + LinkedIn post + quality review

**Expected output:**

```
  [1/4] Blog Agent writing article...
        Generated 1220 words (2408 tokens, $0.0095)
  [2/4] Twitter Agent crafting tweets...
        Generated 5 tweets (1136 tokens, $0.0030)
  [3/4] LinkedIn Agent writing post...
        Generated 239 words (992 tokens, $0.0024)
  [4/4] Editor Agent reviewing & compiling...
        Quality score: 9/10 (6129 tokens, $0.0177)
```

### 3. Repurpose a Real YouTube Video

```bash
python -m src.main repurpose "https://www.youtube.com/watch?v=VIDEO_ID"
```

- Fetches the video's transcript automatically from YouTube
- Runs all 4 agents on the real content
- Cost: ~$0.03-0.08 (depends on transcript length)
- Saves all output to `output/` folder
- Works with any YouTube video that has captions enabled

### 4. Fetch Transcript Only (Free)

```bash
python -m src.main transcript "https://www.youtube.com/watch?v=VIDEO_ID"
```

- Just downloads and displays the transcript
- No Claude API call (completely free)
- Shows: video ID, duration, word count, first 500 characters
- Useful for verifying a video has captions before running the full pipeline

---

## Features

### Multi-Agent Architecture
- **4 specialized AI agents**, each with a unique expert persona
- Sequential pipeline orchestrated by **LangGraph StateGraph**
- Shared typed state (`ContentState`) enables the Editor to cross-reference all outputs
- `Annotated[list, operator.add]` reducer for automatic stats accumulation

### Advanced Prompt Engineering
Every agent prompt uses Claude-optimized techniques:

| Technique | Where Used | Why |
|-----------|-----------|-----|
| **Role Prompting** | All 4 agents | Each has a distinct expert persona (10+ year specialists) |
| **XML Tags** | All prompts | `<role>`, `<task>`, `<rules>`, `<output_format>` — Claude is trained on these |
| **Chain-of-Thought** | All agents | "Think step by step" instructions improve reasoning |
| **Structured Output** | Twitter + Editor | Enforced JSON schemas for programmatic parsing |
| **Platform Constraints** | All content agents | Character limits (280), word counts (150-250), SEO rules |
| **Few-shot Guidance** | Twitter Agent | JSON format examples embedded in prompt |

### Quality Assurance (Editor Agent)
The Editor Agent reviews all generated content for:
- Factual consistency with the source transcript
- Cross-channel consistency (no contradictions between blog, tweets, LinkedIn)
- Platform compliance (tweet length < 280 chars, LinkedIn word count 150-250)
- Overall quality score on a 1-10 scale with written assessment

### Cost & Performance Tracking
Every run displays a detailed metrics table:

```
  Agent            Tokens    Latency   Cost (USD)
  --------------------------------------------------------
  blog               2408    18139ms $    0.0095
  twitter            1136     6583ms $    0.0030
  linkedin            992     4588ms $    0.0024
  editor             6129    26539ms $    0.0177
  --------------------------------------------------------
  TOTAL             10665            $    0.0325
```

### Output Management
Generated content is saved to `output/`:
- `{video_id}_blog.md` — Full blog post in markdown
- `{video_id}_tweets.json` — 5 tweets with metadata (character count, hook type)
- `{video_id}_linkedin.txt` — LinkedIn post as plain text
- `{video_id}_full_package.json` — Complete quality-reviewed package from Editor

---

## Recommended Demo Flow (for Interviews)

| Step | Command / Action | Time | Talking Point |
|------|-----------------|------|---------------|
| 1 | `python -m src.main` | 5s | "Professional CLI with interactive menu" |
| 2 | Choose option 2 (Demo) | 55s | Talk through each agent as it runs |
| 3 | Point to metrics table | 10s | "Per-agent token tracking and cost estimation" |
| 4 | `python -m src.main repurpose <URL>` | 60s | "Real YouTube video — same pipeline, real content" |
| 5 | Show `output/` folder | 10s | "All content saved in platform-ready formats" |
| 6 | Open `src/prompts/system_prompts.py` | 30s | "Each prompt uses Role, XML, CoT, Structured Output" |
| 7 | Open `src/graph/workflow.py` | 20s | "LangGraph StateGraph with typed shared state" |

**Total demo time: ~3 minutes**

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `TranscriptsDisabled` | The video has no captions. Try a different video with CC enabled. |
| `No transcript found` | Try a popular video with English captions. Some auto-generated captions also work. |
| `401 Unauthorized` | Check your `ANTHROPIC_API_KEY` in `.env` |
| `Could not extract video ID` | Ensure the URL is a valid YouTube URL format |
| JSON parse errors | Occasionally the model outputs malformed JSON. Re-run — the fallback parser handles most cases. |
| High latency (~60s total) | Normal behavior. Each agent takes ~10-20s. Total pipeline ~55-70s. |
| `ModuleNotFoundError` | Make sure venv is activated and `pip install -r requirements.txt` was run |
