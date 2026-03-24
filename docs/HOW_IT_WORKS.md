# How It Works

A detailed step-by-step walkthrough of the Omnichannel Content Repurposer pipeline.

---

## High-Level Flow

```
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│  YouTube │────▶│   Blog   │────▶│ Twitter  │────▶│ LinkedIn │────▶│  Editor  │
│  Video   │     │  Agent   │     │  Agent   │     │  Agent   │     │  Agent   │
└──────────┘     └──────────┘     └──────────┘     └──────────┘     └──────────┘
     │                │                │                │                │
  Transcript      Blog Post       5 Tweets       LinkedIn Post      Final QA
  Extraction      (Markdown)      (JSON)         (Plain Text)       Package
```

---

## Step 1: Transcript Extraction

**File:** `src/tools/youtube.py`

When you provide a YouTube URL:

1. **URL Parsing**: Regex extracts the 11-character video ID from various URL formats (`youtube.com/watch?v=`, `youtu.be/`, etc.)
2. **Transcript Fetch**: The `youtube-transcript-api` library fetches the video's captions directly from YouTube's servers. No Google API key is needed.
3. **Text Assembly**: Individual caption segments (with timestamps) are joined into a continuous text string.
4. **Metadata**: Word count and video duration are calculated.

**Output:**
```python
{
    "video_id": "dQw4w9WgXcQ",
    "transcript": "Full transcript text...",
    "duration_seconds": 480.0,
    "word_count": 1250
}
```

**For demos**, a built-in `SAMPLE_TRANSCRIPT` about AI and multi-agent systems is available, so no internet connection is needed.

---

## Step 2: LangGraph Pipeline Initialization

**File:** `src/graph/workflow.py`

The pipeline is built using **LangGraph's StateGraph**:

```python
class ContentState(TypedDict):
    transcript: str           # Input from YouTube
    video_id: str             # For file naming
    blog_post: str            # Written by Blog Agent
    tweets: dict              # Written by Twitter Agent
    linkedin_post: str        # Written by LinkedIn Agent
    final_package: dict       # Compiled by Editor Agent
    agent_stats: Annotated[list, operator.add]  # Accumulated metrics
```

**Key Design Decisions:**
- **Sequential execution**: Blog → Twitter → LinkedIn → Editor. Each agent reads the transcript independently (not building on previous agents' work), ensuring each output is uniquely optimized for its platform.
- **Shared state**: All agents write to the same state dict. The `agent_stats` field uses `Annotated[list, operator.add]` to automatically append (not overwrite) each agent's metrics.
- **Editor as final gate**: The Editor receives ALL previous outputs and performs cross-channel consistency checks.

---

## Step 3: Blog Agent

**File:** `src/agents/blog_agent.py`  
**Prompt:** `BLOG_AGENT_PROMPT` in `system_prompts.py`

**What it does:**
1. Receives the raw transcript in `<transcript>` XML tags
2. Identifies the core thesis and key arguments
3. Structures them into an SEO-optimized blog post with:
   - H1 headline (SEO-friendly)
   - TL;DR / Key Takeaways section
   - H2/H3 subheadings for scannability
   - Hook paragraph + conclusion with CTA
4. Returns clean markdown (800-1200 words)

**Prompt Engineering Techniques:**
- Role Prompting: "expert content strategist and SEO blog writer with 10 years"
- XML Tags: `<role>`, `<task>`, `<rules>`, `<output_format>`
- CoT: "Think step by step: identify the core thesis, extract key points, then structure"

---

## Step 4: Twitter Agent

**File:** `src/agents/twitter_agent.py`  
**Prompt:** `TWITTER_AGENT_PROMPT`

**What it does:**
1. Identifies the 5 most tweet-worthy insights from the transcript
2. Crafts each as a standalone tweet (NOT a thread)
3. Enforces <280 character limit per tweet
4. Varies hook types: bold claims, questions, lists, surprising stats, contrarian takes
5. Returns structured JSON

**Output:**
```json
{
  "tweets": [
    {"id": 1, "text": "Tweet text", "character_count": 145, "hook_type": "bold_claim"},
    ...
  ]
}
```

**Prompt Engineering Techniques:**
- Structured Output: Explicit JSON schema in `<output_format>`
- Platform Constraints: "Each tweet MUST be under 280 characters"
- Format Mixing: "Use at least one tweet with a list, one with a question, one with a bold statement"

---

## Step 5: LinkedIn Agent

**File:** `src/agents/linkedin_agent.py`  
**Prompt:** `LINKEDIN_AGENT_PROMPT`

**What it does:**
1. Finds the most LinkedIn-worthy angle from the transcript
2. Crafts a thought leadership post with:
   - Strong hook (first 2 lines = critical for "See more" threshold)
   - Short paragraphs (1-2 sentences for scanability)
   - Personal/professional angle
   - Engagement question at the end
   - 3-5 relevant hashtags
3. Returns plain text (150-250 words)

**Prompt Engineering Techniques:**
- Role Prompting: "LinkedIn thought leadership ghostwriter for C-suite executives"
- Platform-specific rules: "first 2 lines are critical — they appear before 'See more'"
- Constraint handling: "Maximum 3 emojis in the entire post"

---

## Step 6: Editor Agent (Quality Assurance)

**File:** `src/agents/editor_agent.py`  
**Prompt:** `EDITOR_AGENT_PROMPT`

**What it does:**
1. Receives ALL previous outputs (blog, tweets, LinkedIn) plus the original transcript
2. Verifies factual consistency across all channels
3. Checks platform compliance (tweet lengths, LinkedIn word count)
4. Assigns a quality score (1-10)
5. Compiles everything into the final content package

**Output:**
```json
{
  "quality_score": 9,
  "quality_notes": "Excellent consistency across all channels...",
  "blog_post": "...",
  "tweets": [...],
  "linkedin_post": "...",
  "source_video_id": "abc123",
  "word_counts": {"blog": 1050, "linkedin": 210, "tweets_avg": 180}
}
```

This is the **supervisor pattern** — one agent that reviews and coordinates the work of all specialists.

---

## Step 7: Output & Metrics

After the pipeline completes:

1. **Console Display**: Blog (truncated), all tweets, LinkedIn post, quality score
2. **File Output**: Each content piece saved to `output/` folder
3. **Metrics Table**: Per-agent token usage, latency, and cost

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

---

## Data Flow Diagram

```
User Input: YouTube URL or "demo"
    │
    ├── [demo mode] ──▶ Built-in SAMPLE_TRANSCRIPT
    │
    └── [real mode] ──▶ youtube-transcript-api
                              │
                              ▼
                     Raw Transcript Text
                              │
              ┌───────────────┼───────────────┐
              │               │               │
         Blog Agent    Twitter Agent   LinkedIn Agent
         (Markdown)    (JSON tweets)   (Plain text)
              │               │               │
              └───────────────┼───────────────┘
                              │
                       Editor Agent
                     (QA + compile)
                              │
                              ▼
                    Final Content Package
                    ├── blog.md
                    ├── tweets.json
                    ├── linkedin.txt
                    └── full_package.json
```

---

## JD Alignment

| Step | JD Requirement Covered |
|------|----------------------|
| Transcript Tool | "Integrate Claude with APIs and enterprise systems" |
| Agent Prompts | "Create and optimize advanced prompt engineering frameworks" |
| LangGraph Pipeline | "Architect multi-step agent workflows" |
| Shared State | "Memory handling" in orchestration |
| Editor QA | "Evaluation metrics for LLM-based systems" |
| Cost Tracking | "Cost estimation and performance monitoring" |
| Structured JSON | "Structured outputs for programmatic parsing" |
