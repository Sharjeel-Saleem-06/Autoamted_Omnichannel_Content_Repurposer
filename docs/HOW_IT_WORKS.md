# How It Works — Omnichannel Content Repurposer

End-to-end explanation of the pipeline: ingestion, LangGraph state, specialist agents, editor QA, and artifacts on disk. Aligned with `src/tools/youtube.py`, `src/graph/workflow.py`, `src/agents/*`, and `src/main.py`.

---

## High-level flow (ASCII)

```
                    ┌─────────────────────────────────────┐
                    │  Operator (CLI)                     │
                    │  demo | repurpose URL | transcript  │
                    └─────────────────┬───────────────────┘
                                      │
              ┌───────────────────────┴────────────────────────┐
              │                                                │
              ▼                                                ▼
    ┌──────────────────┐                           ┌──────────────────┐
    │ youtube.py       │                           │ SAMPLE_TRANSCRIPT│
    │ get_transcript() │                           │ (demo only)      │
    └────────┬─────────┘                           └────────┬─────────┘
             │ transcript + video_id + metadata             │
             └────────────────────┬──────────────────────────┘
                                  ▼
                    ┌─────────────────────────────┐
                    │ LangGraph StateGraph        │
                    │ ContentState                │
                    └─────────────┬───────────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        ▼                         ▼                         ▼
   ┌─────────┐              ┌──────────┐             ┌────────────┐
   │ Blog    │ ──────────▶  │ Twitter  │ ────────▶ │ LinkedIn   │
   │ Agent   │              │ Agent    │             │ Agent      │
   └─────────┘              └──────────┘             └─────┬──────┘
                                                             │
                                                             ▼
                                                    ┌────────────────┐
                                                    │ Editor Agent   │
                                                    │ (QA + package) │
                                                    └────────┬───────┘
                                                             │
                                                             ▼
                                                    ┌────────────────┐
                                                    │ output/        │
                                                    │ {id}_*.md/json │
                                                    └────────────────┘
```

---

## Step 1: YouTube transcript extraction

**Where:** `src/tools/youtube.py` (`extract_video_id`, `get_transcript`).

**URL parsing:** `extract_video_id` accepts common YouTube URL shapes and bare 11-character IDs using regex (for example `v=`, `/v/`, `youtu.be/`). Invalid input raises `ValueError` with a clear message.

**API call:** `YouTubeTranscriptApi()` is used to `fetch(video_id, languages=[language, "en"])` when possible; on failure the code retries `fetch(video_id)` without a language filter to maximize caption availability.

**Segment assembly:** Fetched items are normalized to `{"text", "start", "duration"}`. The full transcript is ` " ".join(segment["text"] ...) `. Duration is approximated from the last segment’s `start + duration`. Word count uses a simple split on whitespace.

**CLI wiring:** `repurpose` and `transcript` commands call `get_transcript` before any LangGraph work (`main.py`).

---

## Step 2: LangGraph pipeline initialization

**Where:** `src/graph/workflow.py`.

**ContentState (TypedDict):** Fields include `transcript`, `video_id`, `blog_post`, `tweets`, `linkedin_post`, `final_package`, and `agent_stats`.

**Shared state design:** Every node reads `transcript` (and the Editor reads all channel outputs). Nodes return **partial updates** only for fields they own, plus a one-element list for `agent_stats`.

**Reducer for metrics:** `agent_stats: Annotated[list, operator.add]` ensures each node appends its stats dict instead of overwriting prior agents’ telemetry—critical for a per-step cost and latency table.

**Graph construction:** `StateGraph(ContentState)` adds four nodes, sets `blog_agent` as the entry point, and chains edges to `END`. The graph is **compiled once per `run_pipeline` invocation** inside `run_pipeline` (simple and explicit for demos; production might cache the compiled app).

**Invocation:** `run_pipeline(transcript, video_id)` seeds empty strings/dicts and `agent_stats: []`, then `app.invoke(...)`.

---

## Step 3: Blog agent

**Where:** `src/agents/blog_agent.py` + `BLOG_AGENT_PROMPT` in `system_prompts.py`.

**SEO-oriented techniques (prompt-level):** H1 headline, TL;DR / key takeaways block, hierarchical H2/H3 structure, conclusion with CTA, and standalone readability (no need to watch the video). Length target **800–1200 words** reduces thin content risk.

**Prompt approach:** XML sections (`<role>`, `<task>`, `<rules>`, `<output_format>`) plus explicit **chain-of-thought** (“identify thesis → extract points → structure”). The user message wraps the source in `<transcript>` via `BaseContentAgent.generate`.

**Output format:** Raw **markdown** returned as a string; stored in state as `blog_post`.

---

## Step 4: Twitter agent

**Where:** `src/agents/twitter_agent.py` + `TWITTER_AGENT_PROMPT`.

**280-character constraints:** Rules require each tweet under 280 characters; the Editor pass double-checks. Prompt demands **five standalone** tweets (not a dependent thread).

**Hook types:** The JSON schema includes `hook_type` with enumerated styles: bold claim, question, list, surprising stat, contrarian—enforcing variety beyond generic social copy.

**JSON output:** The model must return JSON only; `generate_json` parses via `BaseContentAgent._parse_json` with markdown-fence stripping and brace-slice fallback. Parsed structure is stored under `tweets` (typically `{"tweets": [...]}`).

---

## Step 5: LinkedIn agent

**Where:** `src/agents/linkedin_agent.py` + `LINKEDIN_AGENT_PROMPT`.

**Algorithm-oriented patterns (prompt-level):** Strong first lines (preview before “See more”), **short paragraphs**, line breaks for scanability, professional/personal framing (“In my experience…”), closing **question for comments**, **3–5 hashtags**, **150–250 words**, and **≤3 emojis** total.

**Output format:** Plain text only—no markdown headers—mirroring how posts appear in-feed.

---

## Step 6: Editor agent

**Where:** `src/agents/editor_agent.py` + `EDITOR_AGENT_PROMPT`.

**QA responsibilities:** Compare all outputs against the transcript for factual consistency, ensure no cross-channel contradictions, re-verify tweet length caps and LinkedIn length band, and produce `quality_notes`.

**Cross-channel consistency:** The Editor receives `<blog_post>`, `<tweets>`, `<linkedin_post>`, and `<video_id>` as `additional_context` alongside the transcript, so it can judge alignment and tone drift holistically.

**Quality scoring:** Returns `quality_score` (1–10) and embeds full artifacts plus `word_counts` in JSON—useful as a single handoff artifact for humans or downstream automation.

---

## Step 7: Output and metrics

**File saving (`save_output` in `main.py`):** Under `output/`, the CLI writes:

| Artifact | Filename pattern |
|----------|-------------------|
| Blog | `{video_id}_blog.md` |
| Tweets | `{video_id}_tweets.json` |
| LinkedIn | `{video_id}_linkedin.txt` |
| Full package | `{video_id}_full_package.json` |

Demo runs use `video_id` **`demo_sample`**, producing `demo_sample_*` files (see existing `output/demo_sample_*` examples).

**Stats table:** `_display_results` / `print_stats_table` aggregate `agent_stats`: per-agent **tokens**, **latency (ms)**, **estimated USD**, plus **TOTAL** and **model name** (`claude-haiku-4-5-20251001` from `config.py`).

---

## Data flow diagram

```
transcript (str)
    │
    ├──────────────────────────────────────────────────────────────┐
    │                                                              │
    ▼                                                              │
 blog_post (md string)                                            │
    │                                                              │
    │         transcript still in state                            │
    ▼                                                              │
 tweets (dict / JSON structure)                                   │
    │                                                              │
    ▼                                                              │
 linkedin_post (plain text)                                        │
    │                                                              │
    ▼                                                              │
 final_package (dict: score, notes, echoes + word_counts)          │
    │                                                              │
    ▼                                                              │
 agent_stats ([{agent, tokens, latency, cost}, ...])  ◀───────────┘
    (appended each step via operator.add)
```

---

## JD alignment table

| Typical job description signal | How this project demonstrates it |
|--------------------------------|----------------------------------|
| Production-minded LLM integration | Centralized Anthropic client, token usage capture, error-aware transcript fetch |
| Advanced prompt engineering | Role prompting, XML structure, CoT hints, channel-specific rules, JSON contracts |
| Multi-step / agentic workflows | Four distinct agents with separate system prompts and outputs |
| Orchestration framework experience | LangGraph `StateGraph`, shared `ContentState`, reducers for telemetry |
| Cost / performance awareness | Per-call latency, token totals, estimated USD in CLI table |
| External data integration | YouTube captions via `youtube-transcript-api` without OAuth/API key |
| Structured outputs | JSON for tweets and editor package; defensive JSON parsing |
| Observability | `agent_stats` list merged across the graph for transparent runs |

---

## Mental model for interviews

1. **Ingestion is cheap and key-gated only for Claude** — YouTube captions are fetched without a Google API key; spend is predictable (four Haiku calls per run).  
2. **Separation of concerns beats one mega-prompt** — each node optimizes for a different objective function (SEO depth vs. brevity vs. professional narrative vs. QA).  
3. **State is the contract** — TypedDict + reducers document how data and metrics flow, which is easier to extend (new node, new field) than unstructured globals.
