# ANDY-Agent: README

A fully autonomous AI bot for generating, editing, and uploading high-performing YouTube Shorts and long-form videos.

## Modules
- trend_discovery.py: Finds trending topics from Google Trends, Reddit, YouTube, Quora, AnswerThePublic
- script_gen.py: AI-powered script, title, tags, and description generator
- assets_gen.py: Downloads/generates images & royalty-free visual assets
- video_edit.py: MoviePy/FFmpeg video composer with captions, effects, and music
- upload.py: Browser-based or API YouTube uploader
- analytics.py: Collects/learns from YouTube Analytics

## Setup
- Place any API keys in `.env` or `andy_agent/config.py`
- Install dependencies:  `pip install -r requirements.txt`

## Usage
Configure settings in `andy_agent/config.py` and run:

```powershell
python -m andy_agent.main
```

---
All code is open-source, using only free APIs and resources.

