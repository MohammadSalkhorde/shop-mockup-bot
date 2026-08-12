# 🤖 Insta Web Mockup & Direct Lead Bot

[](https://www.python.org/)
[suspicious link removed]
[](https://ai.google.dev/)
[](https://www.google.com/search?q=LICENSE)
[](http://makeapullrequest.com)

An automated Telegram bot that transforms Instagram online-shop screenshots into compelling sales outreach messages and tailored 8K web design prompts using **Google Gemini 3.5 Flash**. Designed with an intelligent multi-key rotation mechanism to handle high-traffic API rate limits seamlessly.

---

## ✨ Features

* 📸 **Vision AI Analysis** - Extracts key brand details (niche, products, styling, visual palette) directly from Instagram profile screenshots.
* 💬 **High-Converting Outreach** - Generates persuasive direct message proposals highlighting high sales conversion, 24/7 automated web storefronts, and low-cost infrastructure setup.
* 🎨 **8K Mockup Prompt Generation** - Produces structured, photorealistic UI/UX website prompts optimized for Persian/RTL e-commerce concepts.
* 🔄 **Multi-Token Rotation System** - Thread-safe API key management that dynamically switches tokens upon encountering `429 Rate Limit` errors.
* ⏳ **Smart Rate-Limit Notifications** - Real-time Telegram status updates alerting users during key failovers and providing precise cooldown timers if all quotas are temporarily exhausted.

---

## 🚀 Quick Start

### Prerequisites

* Python 3.10 or higher
* Telegram Bot Token (from [@BotFather](https://t.me/BotFather))
* One or more Google Gemini API Keys (from [Google AI Studio](https://aistudio.google.com/))

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/MohammadSalkhorde/insta-web-mockup-bot.git
cd insta-web-mockup-bot

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install required dependencies
pip install python-telegram-bot google-genai pillow

# 4. Set environment variables
export TELEGRAM_TOKEN="your_telegram_bot_token"
export GEMINI_API_KEY_1="your_first_gemini_api_key"
export GEMINI_API_KEY_2="your_second_gemini_api_key"  # Optional

# 5. Run the bot
python main.py

```

---

## 🔧 Configuration

The application reads Telegram tokens and Gemini API keys directly from environment variables. You can configure multiple Gemini keys to enable failover rotation:

```python
# List of Gemini API Keys for fallback rotation
GEMINI_API_KEYS = [
    os.getenv("GEMINI_API_KEY_1"),
    os.getenv("GEMINI_API_KEY_2"),
    os.getenv("GEMINI_API_KEY_3"),
]

```

---

## 📱 How It Works

1. **Send Screenshot**: Users upload an Instagram shop profile screenshot to the Telegram bot.
2. **Sales Copy & Extraction**: The bot invokes Gemini 3.5 Flash to generate a Persian outreach script and extracts key brand metadata as JSON.
3. **Structured UI Prompting**: The extracted variables are populated into an ultra-detailed, RTL-optimized e-commerce UI mockup template.
4. **Token Management**: If an API key hits rate limits mid-execution, `TokenManager` switches to the next available token without failing the user request.

---

## 🏗️ Project Structure

```
insta-web-mockup-bot/
├── main.py              # Core application entry point, handlers, and TokenManager
├── requirements.txt     # Python dependency manifest
├── README.md            # Project documentation
└── LICENSE              # Licensing terms

```

---

## 🛠️ Tech Stack

| Technology | Role |
| --- | --- |
| **Python 3.10+** | Base Language |
| **python-telegram-bot** | Asynchronous Telegram API Framework |
| **google-genai** | Official Google Gemini SDK |
| **Pillow (PIL)** | In-memory Image Processing |

---

## 📝 License

This project is licensed under the **MIT License** - see the [LICENSE](https://www.google.com/search?q=LICENSE) file for details.

---

## 📧 Contact

* **Author**: Mohammad Salkhorde
* **Email**: m.salkhorde444@gmail.com
* **Telegram**: [@md80b](https://t.me/md80b)
* **GitHub**: [@MohammadSalkhorde](https://github.com/MohammadSalkhorde)