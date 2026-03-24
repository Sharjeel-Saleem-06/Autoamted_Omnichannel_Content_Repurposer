# Glossary — Omnichannel Content Repurposer

Definitions for interview and onboarding. Each term includes how it applies to this repository.

---

## AI Agent

An autonomous or semi-autonomous software component that perceives context (for example, a transcript), applies a policy (system prompt plus model), and produces an outcome (text or structured data). In this project, each specialist (Blog, Twitter, LinkedIn, Editor) is implemented as a Python class that calls the Anthropic Messages API with a dedicated persona and returns channel-specific artifacts.

---

## Agentic AI

Systems where models are organized to pursue goals over multiple steps, often with tools, state, and explicit roles rather than a single question-and-answer turn. This project is agentic in the narrow sense of a **multi-step pipeline**: the same source material flows through specialized “agents,” each with different objectives and constraints, coordinated by LangGraph rather than one monolithic completion.

---

## Multi-Agent System

An architecture where several agents collaborate or sequence work toward a shared objective. Here, four agents run **in order** on **shared state** (transcript, video ID, and accumulated outputs). The Editor agent consumes all prior outputs plus the transcript, acting as a cross-channel quality and packaging layer.

---

## LLM (Large Language Model)

A neural model trained to predict and generate human language at scale, used for drafting and transforming content. All generative steps in this project use **Claude** via the Anthropic API; the application code does not host a model locally.

---

## Claude

Anthropic’s family of LLMs. This project pins **`claude-haiku-4-5-20251001`** in `src/config.py` for a strong balance of speed, quality, and cost across four sequential calls per pipeline run.

---

## Anthropic API

The HTTP API surface (Python SDK: `anthropic`) used to send **system prompts**, **user messages**, and receive completions with **usage metadata** (input/output tokens). `BaseContentAgent` centralizes client creation, message structure, token aggregation, and cost estimation.

---

## LangGraph

A library for building stateful graphs of nodes (steps) and edges (control flow), commonly used for agentic workflows. This project compiles a **`StateGraph`** that runs Blog → Twitter → LinkedIn → Editor and returns a final state dictionary.

---

## StateGraph

A LangGraph graph type keyed off a **state schema** (here, `ContentState`). Each node returns a **partial update** to that state; the framework merges updates between steps. Entry point is `blog_agent`; terminal state is reached after `editor_agent`.

---

## Prompt Engineering

The practice of designing instructions, structure, and examples so models behave reliably within product constraints. This codebase encodes prompt engineering in `src/prompts/system_prompts.py`: roles, rules, output contracts, and reasoning hints per agent.

---

## Role Prompting

Assigning an expert identity (“SEO blog writer,” “viral social strategist,” etc.) to bias tone, depth, and priorities. Every agent prompt opens with an XML `<role>` block to anchor behavior before tasks and rules are specified.

---

## XML Tags

Delimiters like `<role>`, `<task>`, `<rules>`, `<output_format>`, and `<transcript>` that segment prompts for both human readability and model attention. User content wraps the source in `<transcript>`; the Editor receives `<blog_post>`, `<tweets>`, `<linkedin_post>`, and `<video_id>` as additional structured context.

---

## Chain-of-Thought (CoT)

Instructions that ask the model to reason before or while producing the final answer (for example, “think step by step: identify thesis, extract points, then structure”). Blog, Twitter, LinkedIn, and Editor prompts include explicit stepwise reasoning guidance to improve planning and adherence to structure.

---

## Structured Output

Requiring the model to return machine-parseable shapes (JSON) with defined fields. The Twitter and Editor agents use JSON-only contracts; `BaseContentAgent.generate_json` parses responses and applies fallbacks when formatting drifts.

---

## Tokens

The units APIs use to measure text length and bill usage. `BaseContentAgent` accumulates `input_tokens` and `output_tokens` from each `messages.create` response and exposes them in per-agent stats for observability and cost estimation.

---

## Cost Estimation

Approximating spend from token counts and published per-million rates. This project uses a simple Haiku-style estimate in `_estimate_cost`: **$1 / 1M input tokens** and **$5 / 1M output tokens** (see `base_agent.py`), surfaced per agent and as a pipeline total in the CLI stats table.

---

## Orchestration

Coordinating when each agent runs, what it reads, and how outputs compose. LangGraph orchestrates the **fixed sequential pipeline**; `run_pipeline` initializes state and `invoke` executes the compiled graph.

---

## Shared State

A single object (here, `ContentState`) passed through the graph so downstream nodes see upstream results without ad hoc globals. Fields include `transcript`, `video_id`, `blog_post`, `tweets`, `linkedin_post`, `final_package`, and `agent_stats`.

---

## Supervisor Pattern

A common multi-agent design where a **router** or “supervisor” model decides which worker to invoke next. This repository implements a **linear supervisor-free chain** (always Blog → Twitter → LinkedIn → Editor). The term is relevant for interviews: you can contrast this fixed graph with a dynamic supervisor you might add for routing, retries, or human-in-the-loop.

---

## System Prompt

Instructions sent separately from the user message in the Messages API, typically stable per agent. Each agent class passes one of the constants in `system_prompts.py` as `system=` when calling `client.messages.create`.

---

## Messages API

Anthropic’s chat-style interface (`messages.create`) with roles (`user`), `system`, `model`, `max_tokens`, and structured `content`. All agents share the same API pattern; only the system prompt and user payload differ.

---

## JSON Schema

A declarative description of JSON structure. This project documents expected JSON **in prose inside prompts** (field names and types) rather than enforcing API-level JSON schema validation; parsing and graceful degradation happen in `_parse_json`.

---

## Content Repurposing

Transforming one primary asset (a video transcript) into multiple derivative formats tuned to distribution channels. The Omnichannel Content Repurposer automates repurposing into long-form blog markdown, short-form tweets, and a LinkedIn narrative post, then packages them for handoff.

---

## Omnichannel

Publishing coherent messaging across multiple platforms while respecting each channel’s norms. The system optimizes for **blog SEO and structure**, **Twitter brevity and hooks**, and **LinkedIn scanability and professional tone**, then reconciles them in the Editor step.

---

## YouTube Transcript API

The Python package **`youtube-transcript-api`**, used in `src/tools/youtube.py` to fetch captions **without a YouTube Data API key**. The code extracts a video ID, fetches segments, and joins text into a single transcript string plus metadata (duration, word count).

---

## SEO (Search Engine Optimization)

Practices that make content discoverable and readable for search engines and users (headings, keywords, clear structure). The Blog agent prompt explicitly requires an SEO-friendly H1, hierarchical H2/H3 sections, and substantive body content rather than thin summary.

---

## Blog Agent

The first graph node. It turns the transcript into an **800–1200 word** markdown article with TL;DR, hooks, and CTAs. Output is stored in state as `blog_post` and also echoed inside the Editor’s `final_package` JSON.

---

## Twitter Agent

The second node. It produces **exactly five** standalone tweets under **280 characters**, with varied **hook types** and hashtags, returned as JSON under `tweets` with metadata like `character_count` and `hook_type`.

---

## LinkedIn Agent

The third node. It outputs a **150–250 word** plain-text post optimized for LinkedIn’s feed: hook-first lines, short paragraphs, professional angle, closing question, and limited emoji use.

---

## Editor Agent

The fourth node. It receives the **transcript** plus **all generated channel outputs**, validates constraints (lengths, consistency with source), assigns a **quality score**, and returns a **final JSON package** that includes the full artifacts and `word_counts`.

---

## Quality Score

A numeric rating (prompted as **1–10**) in the Editor’s JSON reflecting cross-channel consistency, adherence to constraints, and editorial judgment. The CLI prints this score and `quality_notes` when present.

---

## Platform Constraints

Hard or soft limits that shape generation: Twitter character cap, LinkedIn word target, blog length band, hashtag counts, emoji limits. Prompts encode these; the Editor prompt explicitly re-checks tweet length and LinkedIn word count.

---

## Hook

An opening line or pattern designed to stop scrolling and drive reads or engagement. Twitter prompts require strong hooks (bold claim, question, list, stat, contrarian); LinkedIn stresses the **first two lines** before “See more.”

---

## Content Package

The consolidated deliverable: blog markdown, tweet objects, LinkedIn text, quality metadata, and provenance (`source_video_id`), serialized as **`{video_id}_full_package.json`** under `output/`, plus sibling files for each format.

---

## TypedDict

A Python typing construct used to document keys and value types for dictionaries. `ContentState` is a `TypedDict` describing the LangGraph state shape for static clarity and maintainability.

---

## Annotated (typing)

`typing.Annotated` attaches metadata to types. Here, `agent_stats: Annotated[list, operator.add]` tells LangGraph to **merge** list updates by **concatenation** across nodes instead of replacing the list outright.

---

## operator.add (reducer)

Used as the **reducer** for `agent_stats` so each node can return `{"agent_stats": [single_stat_dict]}` and the framework appends to the running list. This pattern is idiomatic for per-step telemetry in LangGraph state.

---

## youtube-transcript-api (implementation detail)

The concrete library imported as `YouTubeTranscriptApi`. The tool tries a preferred language (`en` by default), then falls back to an unfiltered fetch, raising a clear `RuntimeError` if captions are unavailable.

---

## Video ID

The 11-character identifier for a YouTube video, parsed from URLs (`watch?v=`, `youtu.be/`, etc.) or accepted as a bare ID. It labels output files and is passed through state for package metadata.

---

## CLI (Command-Line Interface)

`src/main.py` exposes subcommands `repurpose`, `demo`, and `transcript`, and falls back to an **interactive menu** when no subcommand is given. This is the primary operator surface for demos and batch use.

---

## Demo Mode

Runs the pipeline on `SAMPLE_TRANSCRIPT` embedded in `youtube.py` with `video_id` **`demo_sample`**, avoiding network calls and API keys for YouTube. Still requires `ANTHROPIC_API_KEY` for Claude.

---

## Transcript Mode

Fetches and prints transcript metadata and a preview only—**no LLM calls**—useful for validating URLs and caption availability before spending on generation.

---

## Hallucination (risk context)

When generated content invents facts not grounded in the source. The Editor prompt instructs factual alignment with the transcript; production systems would add retrieval, citations, or automated checks beyond this sample.

---

## Latency

Time elapsed for a model round-trip. `BaseContentAgent` records `latency_ms` per call for the stats table, useful when discussing performance tuning, batching, or model tier choices in interviews.
