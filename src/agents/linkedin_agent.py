from .base_agent import BaseContentAgent
from ..prompts.system_prompts import LINKEDIN_AGENT_PROMPT


class LinkedInAgent(BaseContentAgent):
    def __init__(self):
        super().__init__(name="linkedin", system_prompt=LINKEDIN_AGENT_PROMPT)

    def run(self, transcript: str) -> str:
        """Generate a LinkedIn post from transcript. Returns plain text."""
        return self.generate(transcript)
