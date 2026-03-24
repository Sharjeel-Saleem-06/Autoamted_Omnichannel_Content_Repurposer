from .base_agent import BaseContentAgent
from ..prompts.system_prompts import EDITOR_AGENT_PROMPT


class EditorAgent(BaseContentAgent):
    def __init__(self):
        super().__init__(name="editor", system_prompt=EDITOR_AGENT_PROMPT)

    def run(self, transcript: str, blog: str, tweets: dict, linkedin: str, video_id: str) -> dict:
        """Review all content and compile final package."""
        extra = (
            f"<blog_post>\n{blog}\n</blog_post>\n\n"
            f"<tweets>\n{tweets}\n</tweets>\n\n"
            f"<linkedin_post>\n{linkedin}\n</linkedin_post>\n\n"
            f"<video_id>{video_id}</video_id>"
        )
        return self.generate_json(transcript, extra_context=extra)
