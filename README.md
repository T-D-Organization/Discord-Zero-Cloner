# Discord-Zero-Cloner (v2.0 — API v10)

Command-line Discord server cloner built for **Discord API v10** with exact order preservation, full permission overwrite syncing, stickers & server branding support, JSON layout backups, interactive yes/no options, and a clean Red/Green/Blue terminal interface.

## Features

- **Discord API v10**: Uses `https://discord.com/api/v10` with a persistent `requests.Session`, automatic `429` rate-limit handling (`retry_after`), and detailed error reporting.
- **Full Server Settings Cloning**: Copies server name, icon (with animated-to-static fallback), banner, invite splash, description, verification level, notification settings, content filter, locale, AFK timeout, and links AFK/System channels after cloning.
- **Exact Order Cloning**:
  - Roles are sorted by `position` ascending (with optional cloning of bot/managed roles as regular roles and `unicode_emoji` icon fallback) and repositioned via `PATCH /guilds/{id}/roles`.
  - Categories and channels (`text`, `voice`, `announcement`, `stage`, `forum`, `media`) are created in hierarchy order and silently synced via `PATCH /guilds/{id}/channels` (positions only, avoiding `40009`).
- **Hidden Channels & Permission Overwrites**:
  - Maps `@everyone` (`source_guild_id` → `target_guild_id`) and role overwrites atomically for every channel type.
  - Defaults any `None`/empty channel or category name returned by Discord to `hidden` and keeps all `hidden` items with their overwrites intact.
- **Emojis & Stickers**: Clones custom emojis (PNG/GIF) and stickers (PNG/APNG/GIF) with clear skip messages when slot limits are reached.
- **JSON Backup Export**: Export any server's full layout (settings, roles, channels, overwrites, emoji/sticker metadata) to `backups/`.
- **Interactive Yes/No Options**: Choose individually what to delete on the target server and what to copy from the source server, with a summary plan and elapsed timer.
- **Clean RGB Interface**: Smooth red-gradient `ZERO-CLONER` banner with balanced Red / Green / Blue status colors and aligned `[idx/total]` progress counters.

## Installation

```bash
pip install -r requirements.txt
python zero-cloner.py
```

## Requirements

```text
requests>=2.31.0
colorama>=0.4.6
```

## Support:

• Read this README fully first
• Join [https://discord.gg/uakr5NWqhR](https://discord.gg/uakr5NWqhR) for any issue
• Contact tool author directly (𝓚𝓔𝓡𝓝𝓔𝓛 & 𝓗𝓐𝓡𝓡𝓨)

## Disclaimer

See [LICENSE](LICENSE) for terms. Use only on servers you own or have explicit permission to test.
