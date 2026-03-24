# Interview Guide — Omnichannel Content Repurposer

Preparation focused on **defending** design choices with clarity. Pair with live demo (`USAGE_AND_FEATURES.md`) and architecture depth (`HOW_IT_WORKS.md`).

---

## 30-second elevator pitch

“I built an omnichannel content repurposer: it pulls a **YouTube transcript** without any Google API key, then runs a **LangGraph StateGraph** with four **Claude Haiku** steps—Blog, Twitter, LinkedIn, and an **Editor** that QA-checks everything and emits a **scored JSON package**. Shared state is a **TypedDict** with a reducer so **per-agent token, latency, and cost stats** accumulate automatically. It’s a compact example of **specialist agents** plus **structured outputs** and **production-style telemetry**, not a single generic prompt.”

---

## Live demo script (with talking points)

| Step | Action | What to say |
|------|--------|-------------|
| 1 | `python -m src.main transcript "<url>"` | “First I validate captions for free—no LLM spend.” |
| 2 | `python -m src.main demo` | “This hits four graph nodes: blog, tweets, LinkedIn, editor. Watch the `[1/4]`…`[4/4]` progress.” |
| 3 | Scroll CLI blog preview + tweets | “Same source, different objective functions—SEO depth versus 280 characters versus LinkedIn scanability.” |
| 4 | Show quality score line | “Editor isn’t decorative; it re-checks lengths and consistency with the transcript.” |
| 5 | Open `output/demo_sample_full_package.json` | “Single handoff artifact for humans or downstream automation.” |
| 6 | Open `src/graph/workflow.py` | “`ContentState` is the contract; `operator.add` on `agent_stats` is how LangGraph merges telemetry.” |
| 7 | Open `system_prompts.py` (Twitter or Editor) | “XML sections and JSON-only contracts reduce ambiguity; parsing has fallbacks for real-world slop.” |

**If asked “can I see a real video?”** Run `repurpose` on a short public talk and emphasize **variable transcript length** and **cost scaling** with input size.

---

## Q&A — deep mastery

### Why multi-agent for content instead of one shot?

“Channels don’t share the same **loss function**. A blog needs hierarchical SEO structure and depth; Twitter needs **hooks and character physics**; LinkedIn needs **above-the-fold lines** and comment-driving closers. One prompt either averages those goals into mediocre everything, or becomes an unmaintainable rule soup. I split into specialists so each **system prompt** optimizes one surface, then the Editor optimizes **global consistency**. That mirrors how real content teams work—and it keeps prompts testable in isolation.”

### Why not just one big prompt?

“Because **persona, constraints, and output types** differ. Blog is markdown prose; tweets are **JSON with enums** for hook types; LinkedIn is plain text with emoji and hashtag limits; the Editor returns a **package schema** with scores and word counts. Packing that into one call forces the model to context-switch formats mid-generation and increases format errors. Sequencing also lets me attach **per-step metrics**—tokens, latency, dollars—which is how you operate this in production.”

### How does the Editor agent ensure quality?

“It’s given the **transcript plus every channel output** in XML-tagged context. The prompt explicitly requires **factual alignment** with the source, **no cross-channel contradictions**, tweet **under 280 characters**, and LinkedIn in the **150–250 word** band, then outputs `quality_score` and `quality_notes`. It also **echoes** the artifacts in JSON so you have one consolidated deliverable. In a production version I’d add automated validators—regex length checks, JSON schema validation, maybe a second model or rules engine for hard failures.”

### Which prompt engineering techniques did you use, and why each?

- **Role prompting:** Anchors tone and skill level per channel; reduces generic ‘AI voice.’  
- **XML tags:** Separates **role / task / rules / format** so the model attends to constraints predictably.  
- **Chain-of-thought:** ‘Think step by step’ improves **planning** before drafting—especially for structuring a long post and picking five distinct tweet angles.  
- **Structured output:** JSON for tweets and editor reduces parsing ambiguity and enables **downstream tooling**.  
- **Platform constraints in prose:** Hard limits (280 chars, word bands) are repeated where they matter so the model doesn’t ‘forget’ mid-completion.

### What is your cost optimization strategy?

“Default model is **Haiku**—strong quality per dollar for this workload. The pipeline is **four sequential calls**, which is easy to reason about for budgeting. I surface **per-agent token usage and a rough USD estimate** so I can see which node dominates—usually blog and editor on long transcripts. I also expose **`transcript` mode** so operators can validate captions **before** spending. Next steps would be caching embeddings or intermediate summaries for very long videos, or trimming transcript input with chunking.”

### How would you scale this?

“**Horizontally:** queue `repurpose` jobs per video ID with idempotent writes to object storage, not local disk. **Vertically:** batch or parallelize **independent** channels only if I remove the Editor’s dependency on all outputs—or run a fast first pass then a reconciliation pass. **Reliability:** retries with backoff on Anthropic, dead-letter queue for bad JSON, schema validation, and golden tests on prompts. **Governance:** PII scrubbing on transcripts, audit logs, human approval before publish. LangGraph also supports **checkpointing** and more complex graphs if we add human-in-the-loop.”

### Explain the YouTube integration.

“I use **`youtube-transcript-api`**, which scrapes publicly available captions—**no API key**. I normalize URLs to an **11-character video ID**, fetch segments, join text, and compute **duration and word count** for logging. If English isn’t available I fall back to any transcript list. Failures surface as clear **runtime errors** so the CLI doesn’t silently continue.”

### How would you add Instagram (example)?

“I’d add an **`instagram_agent` node**—or a side branch—with a prompt tuned to **visual-first** storytelling: carousel outline or caption with hook, line breaks, CTA, and hashtag strategy, plus character limits for captions. State would gain `instagram_post` or `instagram_carousel`. The **Editor** prompt and JSON schema would include the new channel so QA stays holistic. Graph-wise I’d decide if Instagram must run **after** blog for tone alignment or **in parallel** with Twitter if outputs are independent, then merge before Editor.”

### How would you evaluate quality beyond the Editor score?

“Tri-layer: **automatic** checks (length, JSON validity, banned phrases, reading grade), **model-based** rubric scoring (this Editor step), and **human** spot checks on a labeled set. I’d track **engagement proxies** if published (CTR, saves) and regress prompts when metrics slip. For offline eval I’d freeze transcripts and use **snapshot tests** on structure, plus LLM-as-judge only where human labels are expensive.”

### How is this different from a ‘Code Reviewer’ project?

“That project is typically **diff- or repo-grounded**: static analysis, patch correctness, security smells. This one is **generative omnichannel marketing**: same unstructured **speech→text** input, multiple **tonal and format** targets, and an **editorial** QA layer. The orchestration idea rhymes—steps and state—but the **constraints, outputs, and failure modes** are totally different; here the risk is **hallucinated claims** and **format breakage**, not broken builds.”

### What makes this ‘agentic AI’ versus plain API calls?

“Plain API calls are often **stateless one-offs**. Here, each step is a **role-bound policy** operating on **shared graph state**, with downstream nodes depending on upstream artifacts and a final **meta-agent** reconciling the bundle. It’s not autonomous tool-use in the OpenAI function-calling sense, but it **is** a **multi-step workflow with explicit state and specialization**—the same architectural primitives bigger agent systems use, just scoped to content.”

### How does shared state work in LangGraph here?

“`ContentState` is a **TypedDict**: transcript and video ID are seeded once; each node returns a dict with only the fields it updates—`blog_post`, `tweets`, etc. **`agent_stats`** uses `Annotated[list, operator.add]` so returning `{"agent_stats": [stats]}` **appends** rather than replaces. The Editor reads **the full state** to build its user message. That’s the contract that makes the pipeline easy to extend and debug.”

### What about JSON parsing fallbacks?

“Models sometimes wrap JSON in fences or add chatter. I strip leading ``` fences when present, then **`json.loads`**. If that fails, I scan for the first `{` and last `}` and retry. If still failing, I return a dict with **`error` and a truncated `_raw`** so the run doesn’t crash silently. Production would add automatic **repair** prompt or constrained decoding if available.”

### What production considerations would you raise on day one?

“**Auth and secrets** rotation, **rate limits**, **idempotent job IDs**, **observability** (structured logs, trace IDs per video), **content safety** filters, **legal** rights to repurpose video text, **data retention** policy for transcripts, **cost caps** per tenant, and **human approval** gates before posting. I’d also **version prompts** and model names per deployment.”

### How does this compare to Jasper or Copy.ai?

“Those products are broad **UX and template platforms** with billing, teams, and brand kits. My project is a **narrow, developer-native pipeline** that shows **graph orchestration**, **typed shared state**, **per-step cost telemetry**, and **deterministic CLI contracts**—closer to how you’d embed automation in your own stack. The differentiator isn’t ‘more marketing features,’ it’s **transparent architecture** you can extend with **your** data plane and **your** review workflows.”

---

## Command reference table

| Command | Purpose | Anthropic cost |
|---------|---------|----------------|
| `python -m src.main` | Interactive menu | Varies by choice |
| `python -m src.main demo` | Sample transcript full pipeline | ~few cents (4 calls) |
| `python -m src.main repurpose "<url>"` | Real YouTube full pipeline | Scales with transcript length |
| `python -m src.main transcript "<url>"` | Captions only | $0 |

---

## JD checklist (map your story)

- [ ] **Claude / Anthropic:** Messages API, system vs user content, token usage.  
- [ ] **Prompt engineering:** Role, XML, CoT, structured JSON, channel constraints.  
- [ ] **LangGraph:** `StateGraph`, `ContentState`, compile, `invoke`, reducers.  
- [ ] **Python packaging:** `python -m src.main`, virtualenv, `.env`.  
- [ ] **External integration:** YouTube captions, no API key, failure handling.  
- [ ] **Observability:** Per-agent stats table, latency, estimated cost.  
- [ ] **Outputs:** `output/{video_id}_*` files and full package JSON.  
- [ ] **Tradeoffs:** Sequential graph vs parallel; Haiku vs Sonnet; Editor vs automated validators.  
- [ ] **Integrity:** Grounding to transcript; hallucination risk and mitigations.  

Close with a sentence you own: **“I can diagram the state object and tell you exactly what each node reads and writes—that’s the part I’d extend first.”**
