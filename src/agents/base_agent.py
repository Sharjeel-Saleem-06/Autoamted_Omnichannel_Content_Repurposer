"""
Base agent for content generation with Anthropic API.

Provides direct Claude API calling, token tracking, and cost estimation.
Reusable by all specialist content agents.
"""
import json
import time
import anthropic

from ..config import ANTHROPIC_API_KEY, MODEL_NAME, MAX_TOKENS


class BaseContentAgent:
    def __init__(self, name: str, system_prompt: str):
        self.name = name
        self.system_prompt = system_prompt
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        self.token_usage = {"input": 0, "output": 0}
        self.latency_ms = 0

    def generate(self, transcript: str, extra_context: str = "") -> str:
        """Send transcript to Claude and return raw response text."""
        start = time.time()

        content = f"<transcript>\n{transcript}\n</transcript>"
        if extra_context:
            content += f"\n\n<additional_context>\n{extra_context}\n</additional_context>"

        response = self.client.messages.create(
            model=MODEL_NAME,
            max_tokens=MAX_TOKENS,
            system=self.system_prompt,
            messages=[{"role": "user", "content": content}]
        )

        self.token_usage["input"] += response.usage.input_tokens
        self.token_usage["output"] += response.usage.output_tokens
        self.latency_ms = int((time.time() - start) * 1000)

        return response.content[0].text

    def generate_json(self, transcript: str, extra_context: str = "") -> dict:
        """Send transcript and parse JSON response."""
        raw = self.generate(transcript, extra_context)
        return self._parse_json(raw)

    def _parse_json(self, raw: str) -> dict:
        text = raw.strip()
        if text.startswith("```"):
            lines = text.split("\n")[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            text = "\n".join(lines)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start != -1 and end > start:
                try:
                    return json.loads(text[start:end])
                except json.JSONDecodeError:
                    pass
            return {"error": "Failed to parse JSON", "_raw": text[:500]}

    def get_stats(self) -> dict:
        return {
            "agent": self.name,
            "model": MODEL_NAME,
            "input_tokens": self.token_usage["input"],
            "output_tokens": self.token_usage["output"],
            "total_tokens": self.token_usage["input"] + self.token_usage["output"],
            "latency_ms": self.latency_ms,
            "estimated_cost_usd": self._estimate_cost(),
        }

    def _estimate_cost(self) -> float:
        input_cost = self.token_usage["input"] * 1.0 / 1_000_000
        output_cost = self.token_usage["output"] * 5.0 / 1_000_000
        return round(input_cost + output_cost, 6)
