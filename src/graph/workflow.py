"""
Multi-Agent Content Repurposing Pipeline using LangGraph StateGraph.

Architecture:
  START → [Blog Agent] → [Twitter Agent] → [LinkedIn Agent] → [Editor Agent] → END

Each agent reads the transcript from shared state, generates platform-specific
content, and the Editor compiles the final quality-checked package.

JD Coverage:
- "Architect multi-step agent workflows including reasoning chains, memory handling"
- "Multi-step agent workflows with orchestration frameworks"
"""
from typing import TypedDict, Annotated
import operator
import json

from langgraph.graph import StateGraph, END

from ..agents.blog_agent import BlogAgent
from ..agents.twitter_agent import TwitterAgent
from ..agents.linkedin_agent import LinkedInAgent
from ..agents.editor_agent import EditorAgent


class ContentState(TypedDict):
    """Shared state for the content repurposing pipeline."""
    transcript: str
    video_id: str
    blog_post: str
    tweets: dict
    linkedin_post: str
    final_package: dict
    agent_stats: Annotated[list, operator.add]


_blog = BlogAgent()
_twitter = TwitterAgent()
_linkedin = LinkedInAgent()
_editor = EditorAgent()


def blog_node(state: ContentState) -> dict:
    print("  [1/4] Blog Agent writing article...")
    result = _blog.run(state["transcript"])
    stats = _blog.get_stats()
    word_count = len(result.split())
    print(f"        Generated {word_count} words ({stats['total_tokens']} tokens, ${stats['estimated_cost_usd']:.4f})")
    return {"blog_post": result, "agent_stats": [stats]}


def twitter_node(state: ContentState) -> dict:
    print("  [2/4] Twitter Agent crafting tweets...")
    result = _twitter.run(state["transcript"])
    stats = _twitter.get_stats()
    tweet_count = len(result.get("tweets", []))
    print(f"        Generated {tweet_count} tweets ({stats['total_tokens']} tokens, ${stats['estimated_cost_usd']:.4f})")
    return {"tweets": result, "agent_stats": [stats]}


def linkedin_node(state: ContentState) -> dict:
    print("  [3/4] LinkedIn Agent writing post...")
    result = _linkedin.run(state["transcript"])
    stats = _linkedin.get_stats()
    word_count = len(result.split())
    print(f"        Generated {word_count} words ({stats['total_tokens']} tokens, ${stats['estimated_cost_usd']:.4f})")
    return {"linkedin_post": result, "agent_stats": [stats]}


def editor_node(state: ContentState) -> dict:
    print("  [4/4] Editor Agent reviewing & compiling...")
    result = _editor.run(
        transcript=state["transcript"],
        blog=state["blog_post"],
        tweets=json.dumps(state["tweets"]),
        linkedin=state["linkedin_post"],
        video_id=state["video_id"],
    )
    stats = _editor.get_stats()
    score = result.get("quality_score", "?")
    print(f"        Quality score: {score}/10 ({stats['total_tokens']} tokens, ${stats['estimated_cost_usd']:.4f})")
    return {"final_package": result, "agent_stats": [stats]}


def build_content_graph():
    graph = StateGraph(ContentState)

    graph.add_node("blog_agent", blog_node)
    graph.add_node("twitter_agent", twitter_node)
    graph.add_node("linkedin_agent", linkedin_node)
    graph.add_node("editor_agent", editor_node)

    graph.set_entry_point("blog_agent")
    graph.add_edge("blog_agent", "twitter_agent")
    graph.add_edge("twitter_agent", "linkedin_agent")
    graph.add_edge("linkedin_agent", "editor_agent")
    graph.add_edge("editor_agent", END)

    return graph.compile()


def run_pipeline(transcript: str, video_id: str = "unknown") -> dict:
    app = build_content_graph()
    return app.invoke({
        "transcript": transcript,
        "video_id": video_id,
        "blog_post": "",
        "tweets": {},
        "linkedin_post": "",
        "final_package": {},
        "agent_stats": [],
    })
