<img src="cover.png" alt="gta6-content-automation" width="100%">

# gta6-content-automation

**Seven small scripts that find, cut, caption and package your own GTA 6 clips - no API key required.**

An Instagram account (seb.ai) posted about a "GTA 6 clipping machine run by 7 AI agents" - Scout, Moment Hunter, Clipper, Hook Writer, Editor, Publisher, Growth Bot - and offered to DM the prompts and setup guide to anyone who commented "GTA7". This is a free, open rebuild of that idea: same seven roles, real code, nothing locked behind a comment or a Claude subscription. It does not auto-post anything and it does not watch Twitch for you - see below.

## What it does

Seven scripts, each one agent from the post, chained by `pipeline.py`:

1. **SCOUT** (`scout.py`) - scans a folder of your own recordings and reports what's new.
2. **MOMENT HUNTER** (`moment_hunter.py`) - runs ffmpeg's `freezedetect` to find the non-idle stretches of a video (i.e. not a menu or a loading screen) and scores them by length.
3. **CLIPPER** (`clipper.py`) - cuts those moments into separate .mp4 files with ffmpeg.
4. **HOOK WRITER** (`hook_writer.py`) - asks an LLM for a hook + caption for each clip. Works with any OpenAI-compatible endpoint (Ollama by default, fully local and free); falls back to a template if no model answers.
5. **EDITOR** (`editor.py`) - burns in the hook as a caption and adds a punch-in crop/zoom, with ffmpeg.
6. **PUBLISHER** (`publisher.py`) - copies each edited clip into `output/ready/<platform>/` for TikTok, Reels and Shorts, next to a JSON manifest with the title, caption, hashtags and whether it still needs a vertical recrop.
7. **GROWTH BOT** (`growth_bot.py`) - once you've posted clips and have real view/like/share numbers, ranks which clip "format" (whatever column you tag them with) is winning.

## Run it

```bash
pip install -r requirements.txt

# drop your own .mp4/.mkv recordings into ./input, then:
python3 pipeline.py run --input ./input --output ./output

# after you've manually posted some clips and logged real numbers (see sample_metrics.csv):
python3 pipeline.py report --metrics sample_metrics.csv

# prove it all works on a synthetic clip, no footage or API key needed:
python3 selftest.py
```

Optional: point `HOOK WRITER` at a local model instead of templates by running [Ollama](https://ollama.com) and setting:

```bash
export FORGE_ENDPOINT=http://localhost:11434/v1/chat/completions
export FORGE_MODEL=llama3.2
```

## What it is not

- **Not a Twitch/YouTube scraper.** There is no free, keyless way to monitor someone else's live stream or scrape a logged-in feed, and we won't build the kind that breaks platform rules. SCOUT watches a folder you control.
- **Not an auto-poster.** PUBLISHER stages clips and manifests for you to upload by hand. No platform credentials, no account automation.
- **Not a real "AI judge" of gameplay.** MOMENT HUNTER is a motion heuristic (freeze detection), not a model that understands what's exciting.
- **Not the seven Claude Code agent prompts from the original post.** There was nothing to copy - this is a working rebuild of the same idea in plain Python.

## The honest limits

- If your footage never has a frozen/static frame (no menus, no loading screens), MOMENT HUNTER can't find idle gaps to cut around and will return the whole video as one "moment". Trim your source first, or tune `FREEZE_NOISE_DB` / `FREEZE_MIN_DURATION` in `config.py`.
- HOOK WRITER's templates are generic without a model behind it. Point it at Ollama (or any OpenAI-compatible endpoint) for actually tailored hooks.
- GROWTH BOT only knows what you tell it. There's no live TikTok/Reels/Shorts analytics pull - paste your real numbers into a CSV shaped like `sample_metrics.csv`.
- The zoom in EDITOR is a static center crop, not a tracked, animated zoom on the action.

## How it fits together

| File | Agent | Role |
|---|---|---|
| `scout.py` | Scout | Finds new footage in a folder |
| `moment_hunter.py` | Moment Hunter | Scores non-idle segments of a video |
| `clipper.py` | Clipper | Cuts clips from the source video |
| `hook_writer.py` | Hook Writer | Writes a hook + caption per clip |
| `editor.py` | Editor | Burns in caption and zoom |
| `publisher.py` | Publisher | Stages clips + manifests per platform |
| `growth_bot.py` | Growth Bot | Ranks clip formats from real metrics |
| `pipeline.py` | - | Wires all seven together, CLI entry point |
| `config.py` | - | All tunable settings, via env vars |
| `selftest.py` | - | End-to-end proof, offline and deterministic |
| `sample_metrics.csv` | - | Example data for Growth Bot |

Built by Warboy. Free, and it stays free.
