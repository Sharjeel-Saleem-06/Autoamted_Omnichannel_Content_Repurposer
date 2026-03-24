# Interview Guide

Your complete preparation document for demonstrating this project in an interview. Includes the pitch, live demo script, and answers to likely questions.

---

## 30-Second Elevator Pitch

> "I built a multi-agent content repurposing system using Claude and LangGraph. You give it a YouTube video URL, and four specialized AI agents automatically generate a blog post, five tweets, and a LinkedIn post — each optimized for its platform. A quality assurance agent then reviews everything for consistency. The whole pipeline costs about three cents per run, and I track every token and dollar."

---

## Live Demo Script

### Step 1: Show the Architecture (30 seconds)

Open `README.md` and point to the ASCII architecture diagram:

> "The system has four agents in a LangGraph StateGraph pipeline. Each agent is a specialist — blog writer, tweet crafter, LinkedIn ghostwriter — and the Editor reviews everything at the end. They share state through a typed dictionary, so the Editor can cross-reference all outputs against the source transcript."

### Step 2: Run the Demo (60 seconds)

```bash
python -m src.main demo
```

**Talk through it as it runs:**

> "[1/4] The Blog Agent is writing an 800-1200 word article. I'm using role prompting to give it a content strategist persona, XML tags for structure, and chain-of-thought reasoning..."
>
> "[2/4] The Twitter Agent extracts the five most tweet-worthy insights. Notice it returns structured JSON with character counts — I enforce the output format in the system prompt..."
>
> "[3/4] The LinkedIn Agent writes a thought leadership post. The prompt is tuned for LinkedIn's algorithm — short paragraphs, hook in the first two lines, ends with a question..."
>
> "[4/4] The Editor Agent is our QA gate. It reviews all content for factual consistency and platform compliance. Quality score: 9/10."

### Step 3: Show the Metrics (30 seconds)

Point to the stats table at the bottom:

> "Every agent call tracks input tokens, output tokens, latency, and estimated cost. The whole pipeline used about 10,000 tokens and cost three cents. In production, you'd log these to a dashboard for monitoring."

### Step 4: Run a Real Video (60 seconds)

```bash
python -m src.main repurpose "https://www.youtube.com/watch?v=REAL_VIDEO_ID"
```

> "Now I'm running on a real YouTube video. The transcript tool fetches captions without needing a Google API key. Same four agents, same pipeline, but now on real-world content."

### Step 5: Show the Code (60 seconds)

Open these files briefly:
- `src/prompts/system_prompts.py` — "Here are the system prompts. Each uses role prompting, XML tags, chain-of-thought, and structured output where needed."
- `src/graph/workflow.py` — "Here's the LangGraph pipeline. StateGraph, typed state, sequential nodes."
- `src/agents/base_agent.py` — "The base class handles API calls, JSON parsing, and token tracking."

---

## Interview Q&A

### Q1: "Why multi-agent instead of a single prompt?"

> "A single mega-prompt would produce generic content for all platforms. Each agent has a specialized persona and platform-specific rules — the blog agent knows SEO, the Twitter agent enforces 280-character limits, the LinkedIn agent optimizes for the 'See more' threshold. The Editor then cross-references everything. This mirrors how a real content team works."

### Q2: "Why LangGraph instead of just calling functions sequentially?"

> "LangGraph gives us three things: shared typed state that persists across agents, a visual graph that's easy to extend (adding an Instagram agent is one new node and one edge), and built-in support for conditional branching and cycles if we need them later. It's production infrastructure, not just a script."

### Q3: "How do you handle cost?"

> "I use Claude Haiku 4.5, the most cost-efficient model at $1/MTok input and $5/MTok output. Every API call records token counts from the response metadata. The full pipeline costs about $0.03 — meaning we could process over 150 videos for a dollar."

### Q4: "What prompt engineering techniques are you using?"

> "Five core techniques: (1) Role prompting for expert personas, (2) XML tags for structural clarity — Claude is specifically trained on these, (3) Chain-of-thought reasoning, (4) Structured output enforcement with JSON schemas, and (5) Platform-specific constraints like character limits and SEO rules."

### Q5: "How does the Editor agent ensure quality?"

> "The Editor receives all three outputs plus the original transcript. Its prompt instructs it to verify factual consistency across channels, check platform compliance (tweet lengths, LinkedIn word count), and assign a quality score 1-10. It's the supervisor pattern — common in multi-agent systems."

### Q6: "What happens if Claude returns invalid JSON?"

> "The `_parse_json` method in BaseContentAgent has a three-level fallback: first try direct JSON parsing, then strip markdown code blocks, then find the first `{...}` substring. If all fail, it returns a structured error object so the pipeline doesn't crash."

### Q7: "How would you scale this?"

> "Three directions: (1) Parallel execution — Blog, Twitter, and LinkedIn agents don't depend on each other, so they can run concurrently with LangGraph's fan-out pattern. (2) Batch processing — accept a playlist URL and process all videos. (3) Google Docs integration — auto-publish the content package."

### Q8: "How does the YouTube integration work without an API key?"

> "The youtube-transcript-api library fetches captions directly from YouTube's servers using the same endpoint the YouTube player uses. It doesn't need a Google API key. I parse the URL with regex to extract the video ID, then the library handles the rest."

### Q9: "Why Claude instead of GPT-4?"

> "This project is specifically for demonstrating Claude expertise. But technically, Claude has advantages for this use case: native XML tag understanding for structured prompts, strong instruction following for format compliance, and Haiku 4.5 is extremely cost-effective for content generation."

### Q10: "What's in the shared state?"

> "A TypedDict with seven fields: transcript (input), video_id (metadata), blog_post, tweets, linkedin_post, final_package (all outputs), and agent_stats with an Annotated reducer that automatically appends each agent's metrics. Every node reads and writes to this state."

### Q11: "How would you add a new platform (e.g., Instagram)?"

> "Three steps: (1) Write an Instagram system prompt in system_prompts.py, (2) Create an InstagramAgent class inheriting from BaseContentAgent, (3) Add one node and one edge to the LangGraph pipeline. The Editor prompt would also need updating to review the new output. Total: about 30 minutes of work."

### Q12: "What evaluation metrics would you add?"

> "Content quality is hard to measure automatically, but I'd add: (1) ROUGE scores comparing generated content to transcript for coverage, (2) Readability scores (Flesch-Kincaid) for the blog, (3) A/B engagement tracking if deployed to real social accounts, (4) Human evaluation rubrics for periodic quality audits."

### Q13: "What's the difference between this and your Code Review project?"

> "The Code Reviewer is about analysis — agents detect bugs and security issues in code diffs. This Content Repurposer is about generation — agents create platform-specific content from a source. They share the same architectural patterns (LangGraph, Claude, agent specialization) but serve completely different use cases, proving the versatility of the multi-agent approach."

---

## Quick Command Reference

| Command | Time | Cost | What It Shows |
|---------|------|------|---------------|
| `python -m src.main demo` | ~55s | ~$0.03 | Full pipeline on sample |
| `python -m src.main repurpose <URL>` | ~60s | ~$0.05 | Real YouTube video |
| `python -m src.main transcript <URL>` | ~2s | $0.00 | Transcript fetch only |
| `python -m src.main` | — | — | Interactive menu |

---

## JD Qualification Checklist

| JD Requirement | Demonstrated |
|----------------|:---:|
| Production-grade Claude integrations | Yes |
| Advanced prompt engineering | Yes |
| Multi-step agent workflows | Yes |
| Orchestration frameworks (LangGraph) | Yes |
| Tool calling / API integration | Yes |
| Structured outputs (JSON) | Yes |
| Cost & performance tracking | Yes |
| Evaluation approach | Yes |
| Clean architecture & documentation | Yes |
