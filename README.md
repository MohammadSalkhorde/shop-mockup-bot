<div align="center">

<img src="./banner.svg" alt="Shop Mockup Bot" width="100%">

![Python](https://img.shields.io/badge/Python-1e293b?style=for-the-badge) ![python-telegram-bot](https://img.shields.io/badge/python--telegram--bot-1e293b?style=for-the-badge) ![Gemini API](https://img.shields.io/badge/Gemini%20API-1e293b?style=for-the-badge) ![Pillow](https://img.shields.io/badge/Pillow-1e293b?style=for-the-badge)

</div>

## Overview

A Telegram bot that reads a screenshot of an online shop profile with Google Gemini, then writes an outreach message and a website mockup prompt.

## Features

- Extracts niche, products and visual style from the screenshot
- Drafts a Persian outreach message
- Produces a right-to-left e-commerce mockup prompt
- Rotates API keys on rate limits and reports cooldown times

## Quick start

```bash
git clone https://github.com/MohammadSalkhorde/shop-mockup-bot.git
cd shop-mockup-bot
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python bot.py
```

## Configuration

Set these environment variables:

| Variable | Purpose |
| --- | --- |
| `TELEGRAM_TOKEN` | Token from @BotFather |
| `GEMINI_API_KEY_1` | Gemini API key |
| `GEMINI_API_KEY_2` | Optional second key |
| `GEMINI_API_KEY_3` | Optional third key |

## License

Released under the [MIT License](./LICENCE).

---

<div align="center">

Built by [**Mohammad Salkhorde**](https://github.com/MohammadSalkhorde), Python Backend Developer

[LinkedIn](https://www.linkedin.com/in/mohammad-salkhorde/) | [Email](mailto:m.salkhorde444@gmail.com)

</div>
