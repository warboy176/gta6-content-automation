"""HOOK WRITER: writes a hook and caption for a clip.

Calls any OpenAI-compatible chat endpoint (Ollama by default - see config.py)
to write the hook. If the endpoint can't be reached, or replies with
something that isn't the JSON we asked for, it falls back to a template so
the pipeline keeps moving instead of breaking.
"""
import json

import requests

from config import FORGE_API_KEY, FORGE_ENDPOINT, FORGE_MODEL, FORGE_TIMEOUT

HASHTAGS = ["#GTA6", "#gaming", "#clips", "#shorts"]

TEMPLATES = [
    "This GTA 6 moment broke the internet.",
    "Nobody expected THIS in GTA 6.",
    "The clip every GTA 6 fan needs to see.",
    "GTA 6 just did something wild.",
    "Wait for it - GTA 6 gameplay.",
]

PROMPT = (
    "Write ONE short scroll-stopping hook sentence (under 12 words) and ONE short "
    "caption (under 25 words) for a GTA 6 gameplay clip running from {start}s to "
    "{end}s. Respond with ONLY JSON: {{\"hook\": \"...\", \"caption\": \"...\"}}"
)


def _template_hook(moment, index):
    hook = TEMPLATES[index % len(TEMPLATES)]
    caption = f"GTA 6 clip #{index + 1} - {moment.get('duration', 0)}s of raw gameplay. #GTA6 #gaming"
    return {"hook": hook, "caption": caption, "hashtags": HASHTAGS, "source": "template"}


def _parse_json_reply(raw):
    try:
        start = raw.index("{")
        end = raw.rindex("}") + 1
        data = json.loads(raw[start:end])
        if data.get("hook") and data.get("caption"):
            return {"hook": data["hook"], "caption": data["caption"]}
    except (ValueError, KeyError, json.JSONDecodeError):
        pass
    return None


def generate_hook(moment, index=0, call_fn=None):
    """call_fn(prompt) -> raw text. Inject this in tests to avoid real network calls."""
    prompt = PROMPT.format(start=moment.get("start", 0), end=moment.get("end", 0))

    if call_fn is not None:
        raw = call_fn(prompt)
    else:
        raw = _call_forge(prompt)

    parsed = _parse_json_reply(raw) if raw else None
    if parsed is None:
        return _template_hook(moment, index)
    parsed["hashtags"] = HASHTAGS
    parsed["source"] = "model"
    return parsed


def _call_forge(prompt):
    try:
        response = requests.post(
            FORGE_ENDPOINT,
            headers={"Authorization": f"Bearer {FORGE_API_KEY}", "Content-Type": "application/json"},
            json={
                "model": FORGE_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
            },
            timeout=FORGE_TIMEOUT,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except (requests.RequestException, KeyError, IndexError, ValueError):
        return None


if __name__ == "__main__":
    print(generate_hook({"start": 0, "end": 10, "duration": 10}))
