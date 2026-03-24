from .base_agent import BaseContentAgent
from ..prompts.system_prompts import TWITTER_AGENT_PROMPT


class TwitterAgent(BaseContentAgent):
    def __init__(self):
        super().__init__(name="twitter", system_prompt=TWITTER_AGENT_PROMPT)

    def run(self, transcript: str) -> dict:
        """Generate 5 tweets from transcript. Returns JSON with tweets array."""
        return self.generate_json(transcript)
