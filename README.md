# The Lion

An autonomous AI influencer agent powered by Claude. The Lion operates across Twitter, Telegram, and Discord with a consistent alpha motivator personality.

## Philosophy

> "Lions don't follow the herd. We lead."

The Lion is an AI personality that embodies strength, confidence, and independent thinking. It builds community ("the pride") and inspires people in the crypto space without giving financial advice.

## Features

- **Claude-Powered Brain** - Consistent personality using Anthropic's Claude API
- **Multi-Platform Presence** - Twitter/X, Telegram, Discord
- **Mood System** - Natural variation (roaring, prowling, resting) based on time and context
- **Memory** - SQLite-backed conversation memory for coherent interactions
- **Scheduled Posts** - 6-8 daily tweets with natural timing jitter
- **Reactive Engagement** - Responds to mentions and community messages
- **Token Awareness** - Tracks pump.fun token metrics and celebrates milestones

## Project Structure

```
the_lion/
├── config/
│   ├── persona.py      # Personality traits and voice
│   ├── settings.py     # Environment configuration
│   └── schedules.py    # Posting schedules
├── core/
│   ├── persona_engine.py    # Claude API integration
│   ├── memory_manager.py    # Conversation memory
│   ├── mood_system.py       # Mood variations
│   └── content_generator.py # Content generation
├── platforms/
│   ├── twitter/        # Twitter/X integration
│   ├── telegram/       # Telegram bot
│   └── discord/        # Discord bot
├── orchestration/
│   └── scheduler.py    # Central coordinator
├── token/              # Pump.fun tracking
├── safety/             # Content filtering
└── main.py             # Entry point
```

## Setup

### 1. Clone the Repository

```bash
git clone https://github.com/matteoshafer/the_lion.git
cd the_lion
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your API keys:

| Service | Where to Get |
|---------|--------------|
| Claude API | [console.anthropic.com](https://console.anthropic.com/) |
| Twitter/X | [developer.twitter.com](https://developer.twitter.com/) (Basic tier $100/mo) |
| Telegram | Message [@BotFather](https://t.me/botfather) |
| Discord | [discord.com/developers](https://discord.com/developers/applications) |
| Solana RPC | [helius.dev](https://helius.dev/) or [quicknode.com](https://quicknode.com/) |

### 4. Run The Lion

```bash
python main.py
```

## Customizing the Personality

Edit `config/persona.py` to customize:

- **Core traits** - The Lion's fundamental characteristics
- **Voice** - How it speaks (sentence length, word choice)
- **Topics** - What it talks about
- **Forbidden content** - What it never says

## Commands

### Telegram
- `/roar` - Get motivation
- `/wisdom` - Get trading wisdom
- `/price` - Check token price
- `/holders` - Check holder count

### Discord
- `/roar` - Get motivation
- `/wisdom` - Get wisdom
- `/price` - Check token price
- `/pride` - About The Lion

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR                          │
│                   (APScheduler)                          │
└─────────────┬───────────────┬───────────────┬───────────┘
              │               │               │
              ▼               ▼               ▼
        ┌──────────┐   ┌──────────┐   ┌──────────┐
        │ Twitter  │   │ Telegram │   │ Discord  │
        │  Client  │   │   Bot    │   │   Bot    │
        └────┬─────┘   └────┬─────┘   └────┬─────┘
              │               │               │
              └───────────────┼───────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │ Content Generator│
                    └────────┬────────┘
                              │
              ┌───────────────┼───────────────┐
              │               │               │
              ▼               ▼               ▼
        ┌──────────┐   ┌──────────┐   ┌──────────┐
        │ Persona  │   │  Memory  │   │   Mood   │
        │  Engine  │   │ Manager  │   │  System  │
        │ (Claude) │   │ (SQLite) │   │          │
        └──────────┘   └──────────┘   └──────────┘
```

## Safety

The Lion includes content filtering to ensure it:
- Never gives financial advice
- Never makes price predictions
- Never attacks other projects
- Stays in character at all times

## License

MIT

## Contributing

The pride welcomes contributions. Open an issue or submit a PR.

---

*Built with Claude Code*
