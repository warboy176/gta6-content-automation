# I Built A GTA 6 Clipping Machine Run By 7 AI Agents

An Instagram post went around claiming a "GTA 6 clipping machine run by 7 AI agents" - Scout, Moment Hunter, Clipper, Hook Writer, Editor, Publisher, Growth Bot. Free, but only if you comment "GTA7" and wait for a DM with prompts and a setup guide. I don't like gating free code behind a comment, so I rebuilt it in the open: seven small Python scripts, chained together, that actually run.

Here's what it does. Scout watches a folder for your recordings. Moment Hunter uses ffmpeg's freeze detection to find the stretches of video that aren't a menu or a loading screen, and scores them by how long the action runs. Clipper cuts those stretches into separate files. Hook Writer asks a local or OpenAI-compatible model for a hook and caption per clip, and falls back to a plain template if no model answers. Editor burns in the caption and a punch-in crop. Publisher copies each finished clip into a per-platform folder with a manifest - title, caption, hashtags, whether it still needs a vertical recrop - ready for a human to upload. Growth Bot takes real view/like/share numbers, once you have them, and tells you which clip style is actually winning.

What it is not: it doesn't scrape Twitch or any logged-in feed (there's no free, rules-respecting way to do that), it doesn't auto-post to TikTok or Reels or Shorts (no account automation, no credentials baked in), and Moment Hunter is a motion heuristic, not an AI judge of what's exciting. The README spells out exactly where the heuristics break down.

Everything is on GitHub: https://github.com/warboy176/gta6-content-automation. Clone it, run `pip install -r requirements.txt`, drop your own recordings in `./input`, and run `python3 pipeline.py run`. `python3 selftest.py` proves the whole chain works on a synthetic clip with no footage or API key needed.

If something in here turns out to be worth building properly - a real tracked zoom, platform-specific crop presets, smarter moment scoring - a paid V2 might happen. Not before then.

Witness me.
