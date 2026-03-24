"""
Omnichannel Content Repurposer — Main Entry Point

A multi-agent AI system that transforms YouTube video transcripts into
platform-optimized content: blog posts, tweets, and LinkedIn posts.

Usage:
    python -m src.main                          # Interactive menu
    python -m src.main repurpose <YOUTUBE_URL>  # Full pipeline on a real video
    python -m src.main demo                     # Demo with built-in sample
    python -m src.main transcript <YOUTUBE_URL> # Just fetch transcript
"""
import sys
import os
import time
import json
import argparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import MODEL_NAME, OUTPUT_DIR
from src.agents import BlogAgent, TwitterAgent, LinkedInAgent, EditorAgent
from src.tools.youtube import get_transcript, SAMPLE_TRANSCRIPT
from src.graph.workflow import run_pipeline


BANNER = r"""
 ██████╗ ███╗   ███╗███╗   ██╗██╗ ██████╗██╗  ██╗ █████╗ ███╗   ██╗
██╔═══██╗████╗ ████║████╗  ██║██║██╔════╝██║  ██║██╔══██╗████╗  ██║
██║   ██║██╔████╔██║██╔██╗ ██║██║██║     ███████║███████║██╔██╗ ██║
██║   ██║██║╚██╔╝██║██║╚██╗██║██║██║     ██╔══██║██╔══██║██║╚██╗██║
╚██████╔╝██║ ╚═╝ ██║██║ ╚████║██║╚██████╗██║  ██║██║  ██║██║ ╚████║
 ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═══╝╚═╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝

      Content Repurposer  [Powered by Claude]
      YouTube → Blog + Tweets + LinkedIn
"""


def print_header(title: str):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_stats_table(stats_list: list[dict]):
    print("\n  Agent Performance Metrics:")
    print("  " + "-" * 56)
    print(f"  {'Agent':<14} {'Tokens':>8} {'Latency':>10} {'Cost (USD)':>12}")
    print("  " + "-" * 56)
    total_tokens = 0
    total_cost = 0.0
    for s in stats_list:
        total_tokens += s["total_tokens"]
        total_cost += s["estimated_cost_usd"]
        print(f"  {s['agent']:<14} {s['total_tokens']:>8} {s['latency_ms']:>8}ms ${s['estimated_cost_usd']:>10.4f}")
    print("  " + "-" * 56)
    print(f"  {'TOTAL':<14} {total_tokens:>8} {'':>10} ${total_cost:>10.4f}")
    print(f"\n  Model: {MODEL_NAME}")


def save_output(result: dict, video_id: str):
    """Save all generated content to the output/ folder."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    blog = result.get("blog_post", "")
    if blog:
        path = os.path.join(OUTPUT_DIR, f"{video_id}_blog.md")
        with open(path, "w") as f:
            f.write(blog)
        print(f"  Saved: {path}")

    tweets = result.get("tweets", {})
    if tweets:
        path = os.path.join(OUTPUT_DIR, f"{video_id}_tweets.json")
        with open(path, "w") as f:
            json.dump(tweets, f, indent=2)
        print(f"  Saved: {path}")

    linkedin = result.get("linkedin_post", "")
    if linkedin:
        path = os.path.join(OUTPUT_DIR, f"{video_id}_linkedin.txt")
        with open(path, "w") as f:
            f.write(linkedin)
        print(f"  Saved: {path}")

    pkg = result.get("final_package", {})
    if pkg:
        path = os.path.join(OUTPUT_DIR, f"{video_id}_full_package.json")
        with open(path, "w") as f:
            json.dump(pkg, f, indent=2)
        print(f"  Saved: {path}")


def cmd_repurpose(args):
    """Full pipeline on a real YouTube video."""
    print_header("OMNICHANNEL CONTENT REPURPOSER")
    print(f"\n  Video: {args.url}")
    print(f"  Model: {MODEL_NAME}")

    print(f"\n  Fetching transcript from YouTube...")
    try:
        data = get_transcript(args.url)
    except Exception as e:
        print(f"\n  Error: {e}")
        return

    print(f"  Video ID    : {data['video_id']}")
    print(f"  Language    : {data.get('language', 'en')}")
    print(f"  Duration    : {data['duration_seconds']:.0f}s")
    print(f"  Word count  : {data['word_count']}")
    print(f"\n  Starting content generation pipeline...\n")

    start = time.time()
    result = run_pipeline(data["transcript"], data["video_id"])
    elapsed = time.time() - start

    _display_results(result, elapsed)
    save_output(result, data["video_id"])


def cmd_demo(args=None):
    """Demo with built-in sample transcript."""
    print_header("DEMO — Sample Transcript")
    print(f"\n  Using built-in AI industry transcript")
    print(f"  Model: {MODEL_NAME}")
    print(f"\n  Starting content generation pipeline...\n")

    start = time.time()
    result = run_pipeline(SAMPLE_TRANSCRIPT["transcript"], SAMPLE_TRANSCRIPT["video_id"])
    elapsed = time.time() - start

    _display_results(result, elapsed)
    save_output(result, SAMPLE_TRANSCRIPT["video_id"])


def cmd_transcript(args):
    """Just fetch and display a YouTube transcript."""
    print_header("YOUTUBE TRANSCRIPT FETCHER")
    print(f"\n  Fetching: {args.url}")

    try:
        data = get_transcript(args.url)
    except Exception as e:
        print(f"\n  Error: {e}")
        return

    print(f"  Video ID    : {data['video_id']}")
    print(f"  Duration    : {data['duration_seconds']:.0f}s")
    print(f"  Word count  : {data['word_count']}")
    print(f"\n  Transcript (first 500 chars):\n")
    print(f"  {data['transcript'][:500]}...")


def _display_results(result: dict, elapsed: float):
    # Blog
    print_header("BLOG POST")
    blog = result.get("blog_post", "No blog generated")
    print()
    for line in blog.split("\n")[:30]:
        print(f"  {line}")
    if blog.count("\n") > 30:
        print(f"\n  ... ({len(blog.split())} total words, truncated)")

    # Tweets
    print_header("TWEETS (5)")
    tweets = result.get("tweets", {})
    tweet_list = tweets.get("tweets", []) if isinstance(tweets, dict) else []
    for t in tweet_list:
        print(f"\n  [{t.get('id', '?')}] {t.get('text', '?')}")
        print(f"      ({t.get('character_count', len(t.get('text', '')))} chars)")

    # LinkedIn
    print_header("LINKEDIN POST")
    linkedin = result.get("linkedin_post", "No LinkedIn post generated")
    print()
    print(f"  {linkedin[:600]}")

    # Editor quality
    pkg = result.get("final_package", {})
    if pkg and "quality_score" in pkg:
        print_header("EDITOR QUALITY REVIEW")
        print(f"\n  Score: {pkg['quality_score']}/10")
        print(f"  Notes: {pkg.get('quality_notes', 'N/A')}")

    # Stats
    print_stats_table(result.get("agent_stats", []))
    print(f"\n  Total pipeline time: {elapsed:.1f}s")


def cmd_interactive(args=None):
    print(BANNER)
    print("  Choose a mode:\n")
    print("  [1] Repurpose a YouTube Video  — paste a URL, get blog + tweets + LinkedIn")
    print("  [2] Demo (Sample Transcript)   — see the pipeline with built-in content")
    print("  [3] Fetch Transcript Only      — just download a video's transcript")
    print("  [q] Quit\n")

    choice = input("  Enter choice (1-3, q): ").strip()

    if choice == "1":
        url = input("  Paste YouTube URL: ").strip()
        cmd_repurpose(argparse.Namespace(url=url))
    elif choice == "2":
        cmd_demo()
    elif choice == "3":
        url = input("  Paste YouTube URL: ").strip()
        cmd_transcript(argparse.Namespace(url=url))
    elif choice == "q":
        print("  Goodbye!")
    else:
        print("  Invalid choice.")


def main():
    parser = argparse.ArgumentParser(description="Omnichannel Content Repurposer")
    subparsers = parser.add_subparsers(dest="command")

    rp = subparsers.add_parser("repurpose", help="Repurpose a YouTube video")
    rp.add_argument("url", help="YouTube video URL")

    subparsers.add_parser("demo", help="Demo with sample transcript")

    tp = subparsers.add_parser("transcript", help="Fetch transcript only")
    tp.add_argument("url", help="YouTube video URL")

    args = parser.parse_args()

    if args.command == "repurpose":
        cmd_repurpose(args)
    elif args.command == "demo":
        cmd_demo()
    elif args.command == "transcript":
        cmd_transcript(args)
    else:
        cmd_interactive()


if __name__ == "__main__":
    main()
