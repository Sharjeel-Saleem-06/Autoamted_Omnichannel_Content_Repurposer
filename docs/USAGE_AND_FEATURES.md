# Usage & Features

Complete guide on how to run the Omnichannel Content Repurposer and what it can do.

---

## Prerequisites

- **Python 3.10+**
- **Anthropic API key** (with Claude access)
- **Internet connection** (for YouTube transcripts; not needed for demo mode)

---

## Setup

```bash
# 1. Enter the project
cd Omnichannel_Content_Repurposer

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate       # macOS/Linux
# venv\Scripts\activate        # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your Anthropic API key
```

---

## Commands

### 1. Interactive Menu (Default)

```bash
python -m src.main
```

Launches a numbered menu where you can choose any mode. Best for demos.

### 2. Demo Mode (Built-in Sample)

```bash
python -m src.main demo
```

- Uses a pre-loaded transcript about AI and multi-agent systems
- No internet needed
- Cost: ~$0.03
- Time: ~55 seconds
- Generates: blog + 5 tweets + LinkedIn post + quality review

### 3. Repurpose a Real YouTube Video

```bash
python -m src.main repurpose "https://www.youtube.com/watch?v=VIDEO_ID"
```

- Fetches the video's transcript automatically
- Runs all 4 agents on the real content
- Cost: ~$0.03-0.08 (depends on transcript length)
- Saves all output to `output/` folder

### 4. Fetch Transcript Only (Free)

```bash
python -m src.main transcript "https://www.youtube.com/watch?v=VIDEO_ID"
```

- Just downloads and displays the transcript
- No Claude API call (completely free)
- Useful for verifying a video has captions

---

## Features

### Multi-Agent Architecture
- 4 specialized AI agents, each with a unique expert persona
- Sequential pipeline orchestrated by LangGraph StateGraph
- Shared state enables the Editor to cross-reference all outputs

### Advanced Prompt Engineering
Every agent uses Claude-optimized techniques:
- **Role Prompting**: Distinct expert personas for each platform
- **XML Tags**: `<role>`, `<task>`, `<rules>`, `<output_format>` for structure
- **Chain-of-Thought**: Step-by-step reasoning instructions
- **Structured Output**: Enforced JSON for tweets and editor
- **Platform Constraints**: Character limits, word counts, SEO rules

### Quality Assurance
The Editor Agent reviews all content for:
- Factual consistency with the source transcript
- Cross-channel consistency (no contradictions)
- Platform compliance (tweet length, LinkedIn word count)
- Overall quality score (1-10 scale)

### Cost Tracking
Every run displays a detailed metrics table:
- Per-agent token usage (input + output)
- Per-agent latency (milliseconds)
- Per-agent cost in USD
- Total pipeline cost

### Output Management
Generated content is saved to `output/`:
- `{video_id}_blog.md` — Full blog post in markdown
- `{video_id}_tweets.json` — 5 tweets with metadata
- `{video_id}_linkedin.txt` — LinkedIn post
- `{video_id}_full_package.json` — Complete package from Editor

---

## Recommended Demo Flow (for Interviews)

1. **Start with the interactive menu** → shows professional CLI
2. **Run demo mode** → shows all 4 agents working, quality score, cost table
3. **Run a real YouTube video** → proves real-world integration
4. **Show the output files** → blog.md, tweets.json, linkedin.txt
5. **Walk through the prompts** → open `src/prompts/system_prompts.py`
6. **Show the workflow graph** → open `src/graph/workflow.py`
7. **Highlight the metrics table** → token tracking, cost estimation

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `TranscriptsDisabled` | The video has no captions. Try a different video. |
| `No transcript found` | Try adding `?lang=en` or use a video with English captions |
| `401 Unauthorized` | Check your `ANTHROPIC_API_KEY` in `.env` |
| JSON parse errors | The model occasionally outputs malformed JSON. Re-run the command. |
| High latency | Normal: ~15-20s per agent. Total pipeline ~55-70s. |
