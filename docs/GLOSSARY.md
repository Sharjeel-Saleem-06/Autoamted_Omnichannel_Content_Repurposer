# Glossary

Comprehensive definitions of every technical term used in the Omnichannel Content Repurposer project.

---

## A

### Agent (AI Agent)
An autonomous AI system that can perceive its environment, make decisions, and take actions to achieve goals — going beyond simple chat by using tools and multi-step reasoning. In this project, each content generation specialist (Blog, Twitter, LinkedIn, Editor) is an agent.

### Anthropic
The AI safety company that builds Claude. Our project uses the Anthropic Python SDK to call Claude's Messages API directly.

### Anthropic API
The REST/SDK interface for interacting with Claude models. We use `client.messages.create()` to send prompts and receive completions. Pricing is per-token (input + output).

---

## B

### BaseContentAgent
The parent class (`src/agents/base_agent.py`) that all specialist agents inherit from. Handles API calls, JSON parsing, token tracking, and cost estimation.

### Blog Agent
Specialist agent that transforms a video transcript into an 800-1200 word SEO-optimized blog post with headings, key takeaways, and a call-to-action.

---

## C

### Chain-of-Thought (CoT)
A prompt engineering technique where you instruct the model to "think step by step" before producing output. Used in all our agent prompts to improve quality. Example: "Think step by step: identify the core thesis, extract key points, then structure."

### Claude
Anthropic's family of large language models. We use **Claude Haiku 4.5** for cost-efficient content generation (~$0.03 per full pipeline run).

### CLI (Command-Line Interface)
Our main interaction method. The `src/main.py` file provides commands like `demo`, `repurpose`, and `transcript`.

### Content Package
The final output from the Editor Agent: a JSON object containing the blog post, tweets, LinkedIn post, quality score, and word counts.

### Cost Estimation
Each agent tracks input/output tokens and calculates USD cost. Haiku 4.5 pricing: $1.00/MTok input, $5.00/MTok output.

---

## E

### Editor Agent
The QA agent that reviews all generated content for consistency, factual accuracy, and platform compliance. Produces a quality score (1-10) and compiles the final content package.

---

## F

### Few-Shot Prompting
A technique where you include examples in the prompt so the model learns the desired format. Our tweet prompt includes the exact JSON structure expected.

---

## J

### JSON Parsing
The `_parse_json()` method in BaseContentAgent that robustly extracts JSON from Claude's response, handling markdown code blocks, extra text, and edge cases.

---

## L

### LangGraph
A library by LangChain for building multi-agent workflows as directed graphs. We use `StateGraph` to define nodes (agents) and edges (data flow).

### LangGraph StateGraph
The core orchestration primitive. Each node is a function that reads/writes shared state. Edges define execution order. Our graph: Blog → Twitter → LinkedIn → Editor.

### Large Language Model (LLM)
A neural network trained on vast text data that can understand and generate human language. Claude is the LLM powering all agents in this project.

### LinkedIn Agent
Specialist agent that creates a 150-250 word thought leadership post optimized for LinkedIn's algorithm (short paragraphs, hook line, engagement question).

---

## M

### Messages API
Anthropic's primary API endpoint. We send a system prompt + user message and receive a structured response with content and usage metadata.

### Model (claude-haiku-4-5-20251001)
The specific Claude model we use. Haiku is the fastest and cheapest tier — ideal for high-volume content generation while staying within budget.

### Multi-Agent System
An architecture where multiple specialized AI agents collaborate on a task. Our system has 4 agents that each contribute platform-specific content.

---

## O

### Omnichannel
Creating content optimized for multiple platforms (blog, Twitter/X, LinkedIn) from a single source. The core thesis of this project.

### Orchestration
The coordination of multiple agents in a defined workflow. LangGraph handles orchestration by managing state transitions between agent nodes.

---

## P

### Pipeline
The sequential execution of agents: Transcript → Blog → Twitter → LinkedIn → Editor. Each stage enriches the shared state.

### Prompt Engineering
The art and science of crafting instructions for LLMs. This project demonstrates: Role Prompting, XML Tags, CoT, Structured Output, Few-Shot, and platform-specific constraints.

---

## R

### Role Prompting
Assigning a specific expert persona to the model. Example: "You are an expert content strategist and SEO blog writer with 10 years of experience."

---

## S

### Shared State
The `ContentState` TypedDict that all agents read from and write to. Contains transcript, video_id, blog_post, tweets, linkedin_post, final_package, and agent_stats.

### Structured Output
Forcing the model to respond in a specific format (usually JSON). The Twitter and Editor agents use this technique with explicit `<output_format>` instructions.

### System Prompt
The instruction given to Claude that defines its behavior for the entire conversation. Each agent has a unique system prompt in `src/prompts/system_prompts.py`.

---

## T

### Token
The basic unit of text processing for LLMs. Roughly 4 characters = 1 token. We track input tokens (what we send) and output tokens (what Claude generates) for cost calculation.

### Token Tracking
Every agent call records `input_tokens` and `output_tokens` from the API response. These are aggregated in the stats table shown at the end of each run.

### Transcript
The text captions from a YouTube video, extracted using `youtube-transcript-api`. This is the raw input that all agents process.

### Twitter Agent
Specialist agent that generates exactly 5 standalone tweets (under 280 characters each) in JSON format, with varying hook types for engagement.

---

## X

### XML Tags
Claude-specific prompt engineering technique using tags like `<role>`, `<task>`, `<rules>`, `<output_format>` to structure prompts. Claude is specifically trained to understand these boundaries.

---

## Y

### YouTube Transcript API
A Python library that fetches video captions directly from YouTube without requiring a Google API key. Used in `src/tools/youtube.py`.
