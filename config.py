import os

# SCOUT: where raw footage shows up, and where finished clips go.
INPUT_DIR = os.getenv("INPUT_DIR", "./input")
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./output")

# MOMENT HUNTER: freezedetect tuning. Lower MIN_MOMENT_SECONDS to catch shorter
# bursts of action; raise FREEZE_MIN_DURATION if normal gameplay is briefly
# flagged as "frozen".
MIN_MOMENT_SECONDS = float(os.getenv("MIN_MOMENT_SECONDS", "1.0"))
MAX_MOMENTS = int(os.getenv("MAX_MOMENTS", "5"))
FREEZE_NOISE_DB = os.getenv("FREEZE_NOISE_DB", "-60dB")
FREEZE_MIN_DURATION = float(os.getenv("FREEZE_MIN_DURATION", "1.0"))

# HOOK WRITER: any OpenAI-compatible chat endpoint. Defaults to a local Ollama
# server. If it can't be reached, hook_writer falls back to templates instead
# of failing.
FORGE_ENDPOINT = os.getenv("FORGE_ENDPOINT", "http://localhost:11434/v1/chat/completions")
FORGE_MODEL = os.getenv("FORGE_MODEL", "llama3.2")
FORGE_API_KEY = os.getenv("FORGE_API_KEY", "ollama")
FORGE_TIMEOUT = float(os.getenv("FORGE_TIMEOUT", "4"))

# PUBLISHER: platforms we prepare manifests for. No posting, no auth tokens.
PLATFORMS = {
    "tiktok": {"aspect": "9:16", "max_seconds": 60},
    "reels": {"aspect": "9:16", "max_seconds": 90},
    "shorts": {"aspect": "9:16", "max_seconds": 60},
}
