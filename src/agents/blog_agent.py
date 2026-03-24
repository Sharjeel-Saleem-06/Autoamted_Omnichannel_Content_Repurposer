from .base_agent import BaseContentAgent
from ..prompts.system_prompts import BLOG_AGENT_PROMPT


class BlogAgent(BaseContentAgent):
    def __init__(self):
        super().__init__(name="blog", system_prompt=BLOG_AGENT_PROMPT)

    def run(self, transcript: str) -> str:
        """Generate a blog post from transcript. Returns markdown text."""
        return self.generate(transcript)
