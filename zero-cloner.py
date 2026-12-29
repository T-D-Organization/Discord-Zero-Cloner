import base64
import json
import os
import sys
import time
from datetime import datetime
import requests
from colorama import Style, init

# Initialize colorama and enable ANSI colors on Windows terminals
init(autoreset=True)
if os.name == "nt":
    os.system("")

# Ensure UTF-8 output so box/block characters never crash Windows cp1252 consoles
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

API_BASE = "https://discord.com/api/v10"


class Colors:
    """Balanced Red / Green / Blue palette."""
    RED = "\033[38;2;235;75;75m"
    DARK_RED = "\033[38;2;180;40;40m"
    GREEN = "\033[38;2;65;205;110m"
    BLUE = "\033[38;2;75;145;255m"
    LIGHT_BLUE = "\033[38;2;130;185;255m"
    WHITE = "\033[38;2;230;235;240m"
    MUTED = "\033[38;2;130;140;155m"
    BOLD = Style.BRIGHT
    RESET = Style.RESET_ALL


def red_gradient_lines(lines):
    """Apply a smooth top-to-bottom red gradient across ASCII art lines."""
    total = max(len(lines) - 1, 1)
    start_rgb = (255, 65, 65)   # bright red
    end_rgb = (130, 18, 28)     # deep crimson
    colored = []
    for i, line in enumerate(lines):
        t = i / total
        r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * t)
        g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * t)
        b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * t)
        colored.append(f"\033[1;38;2;{r};{g};{b}m{line}{Colors.RESET}")
    return "\n".join(colored)


def format_duration(seconds):
    if seconds < 60:
        return f"{seconds:.1f}s"
    mins, secs = divmod(int(seconds), 60)
    return f"{mins}m {secs}s"


class ZeroCloner:
    def __init__(self, user_token=""):
        self.token = user_token
        self.session = requests.Session()
        self.headers = {
            "Authorization": user_token,
            "Content-Type": "application/json",
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
        }
        self.session.headers.update(self.headers)
        self.user_data = None

    def set_token(self, token):
        self.token = token
        self.headers["Authorization"] = token
        self.session.headers["Authorization"] = token

    def clear_screen(self):
        os.system("cls" if os.name == "nt" else "clear")

    def print_banner(self):
        art = [
            "███████╗███████╗██████╗  ██████╗       ██████╗██╗      ██████╗ ███╗   ██╗███████╗██████╗ ",
            "╚══███╔╝██╔════╝██╔══██╗██╔═══██╗     ██╔════╝██║     ██╔═══██╗████╗  ██║██╔════╝██╔══██╗",
            "  ███╔╝ █████╗  ██████╔╝██║   ██║     ██║     ██║     ██║   ██║██╔██╗ ██║█████╗  ██████╔╝",
            " ███╔╝  ██╔══╝  ██╔══██╗██║   ██║     ██║     ██║     ██║   ██║██║╚██╗██║██╔══╝  ██╔══██╗",
            "███████╗███████╗██║  ██║╚██████╔╝     ╚██████╗███████╗╚██████╔╝██║ ╚████║███████╗██║  ██║",
            "╚══════╝╚══════╝╚═╝  ╚═╝ ╚═════╝       ╚═════╝╚══════╝ ╚═════╝ ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝",
        ]
        print()
        print(red_gradient_lines(art))
        print(f"{Colors.BLUE}{'─' * 89}{Colors.RESET}")
        print(
            f"{Colors.MUTED}   Discord Server Cloner  |  {Colors.LIGHT_BLUE}API v10{Colors.MUTED}"
            f"  |  {Colors.WHITE}T-D Organisation{Colors.MUTED}  |  {Colors.GREEN}2.0{Colors.RESET}"
        )
        print(f"{Colors.BLUE}{'─' * 89}{Colors.RESET}\n")

    def info(self, msg):
        print(f"  {Colors.BLUE}[*]{Colors.RESET} {msg}")

    def ok(self, msg):
        print(f"  {Colors.GREEN}[+]{Colors.RESET} {msg}")

    def warn(self, msg):
        print(f"  {Colors.RED}[!]{Colors.RESET} {msg}")

    def section(self, title):
        print(f"\n{Colors.BLUE}{Colors.BOLD}── {title} {'─' * max(2, 62 - len(title))}{Colors.RESET}")

    def _progress(self, idx, total):
        width = len(str(max(total, 1)))
        return f"{Colors.MUTED}[{idx:>{width}}/{total}]{Colors.RESET}"

    def ask_yes_no(self, prompt, default=True):
        hint = f"{Colors.GREEN}Y{Colors.MUTED}/n" if default else f"y/{Colors.RED}N"
        while True:
            raw = input(
                f"  {Colors.BLUE}[?]{Colors.RESET} {prompt} {Colors.MUTED}({hint}{Colors.MUTED}): {Colors.RESET}"
            ).strip().lower()
            if not raw:
                return default
            if raw in ("y", "yes"):
                return True
            if raw in ("n", "no"):
                return False
            self.warn("Please enter y (yes) or n (no).")

    def _request(self, method, endpoint, max_retries=5, is_multipart=False, **kwargs):
        url = f"{API_BASE}{endpoint}" if endpoint.startswith("/") else endpoint
        for attempt in range(max_retries):
            try:
                if is_multipart:
                    headers = {"Authorization": self.token, "User-Agent": self.headers["User-Agent"]}
                    response = requests.request(method, url, headers=headers, timeout=30, **kwargs)
                else:
                    response = self.session.request(method, url, timeout=30, **kwargs)
            except requests.RequestException as exc:
                if attempt == max_retries - 1:
                    self.warn(f"Network error: {exc}")
                    return None
                time.sleep(1.5 * (attempt + 1))
                continue

            if response.status_code == 429:
                retry_after = 1.5
                try:
                    retry_after = float(response.json().get("retry_after", retry_after))
                except (ValueError, AttributeError):
                    header_val = response.headers.get("Retry-After")
                    if header_val:
                        try:
                            retry_after = float(header_val)
                        except ValueError:
                            pass
                time.sleep(max(retry_after, 0.25) + 0.1)
                continue

            return response
        return None

    def _api_error(self, resp):
        if resp is None:
            return "no response"
        try:
            payload = resp.json()
            msg = payload.get("message", "")
            code = payload.get("code")
            errors = payload.get("errors")
            detail = ""
            if isinstance(errors, dict) and errors:
                detail = f" [{', '.join(sorted(errors.keys()))}]"
            if msg:
                base = f"HTTP {resp.status_code} ({code}): {msg}" if code else f"HTTP {resp.status_code}: {msg}"
                return f"{base}{detail}"
        except ValueError:
            pass
        return f"HTTP {resp.status_code}"

    # ── Discord API v10 Helpers ───────────────────────────────────────────────

    def validate_token(self):
        self.info("Validating token with Discord API v10...")
        resp = self._request("GET", "/users/@me")
        if resp and resp.status_code == 200:
            self.user_data = resp.json()
            username = self.user_data.get("username", "unknown")
            discrim = self.user_data.get("discriminator", "0")
            tag = f"{username}#{discrim}" if discrim and discrim != "0" else f"@{username}"
            self.ok(f"Authenticated as {Colors.GREEN}{Colors.BOLD}{tag}{Colors.RESET}")
            return True
        code = resp.status_code if resp else "N/A"
        self.warn(f"Invalid token or request rejected (HTTP {code}).")
        return False

    def get_guilds(self):
        resp = self._request("GET", "/users/@me/guilds")
        if resp and resp.status_code == 200:
            data = resp.json()
            return data if isinstance(data, list) else []
        return None

    def get_guild(self, guild_id):
        resp = self._request("GET", f"/guilds/{guild_id}")
        if resp and resp.status_code == 200:
            return resp.json()
        return None

    def get_guild_channels(self, guild_id):
        resp = self._request("GET", f"/guilds/{guild_id}/channels")
        if resp and resp.status_code == 200:
            data = resp.json()
            return data if isinstance(data, list) else []
        return []

    def get_guild_roles(self, guild_id):
        resp = self._request("GET", f"/guilds/{guild_id}/roles")
        if resp and resp.status_code == 200:
            data = resp.json()
            return data if isinstance(data, list) else []
        return []

    def get_guild_emojis(self, guild_id):
        resp = self._request("GET", f"/guilds/{guild_id}/emojis")
        if resp and resp.status_code == 200:
            data = resp.json()
            return data if isinstance(data, list) else []
        return []

    def get_guild_stickers(self, guild_id):
        resp = self._request("GET", f"/guilds/{guild_id}/stickers")
        if resp and resp.status_code == 200:
            data = resp.json()
            return data if isinstance(data, list) else []
        return []

    def _download_image_b64(self, url, is_gif=False):
        try:
            resp = requests.get(url, timeout=20)
            if resp.status_code == 200:
                mime = "image/gif" if is_gif else "image/png"
                encoded = base64.b64encode(resp.content).decode("utf-8")
                return f"data:{mime};base64,{encoded}"
        except requests.RequestException:
            pass
        return None

    def get_guild_icon(self, guild, allow_gif=True):
        icon_hash = guild.get("icon")
        if not icon_hash:
            return None
        is_gif = allow_gif and icon_hash.startswith("a_")
        ext = "gif" if is_gif else "png"
        return self._download_image_b64(
            f"https://cdn.discordapp.com/icons/{guild['id']}/{icon_hash}.{ext}?size=1024",
            is_gif=is_gif,
        )

    def get_guild_banner(self, guild, allow_gif=True):
        banner_hash = guild.get("banner")
        if not banner_hash:
            return None
        is_gif = allow_gif and banner_hash.startswith("a_")
        ext = "gif" if is_gif else "png"
        return self._download_image_b64(
            f"https://cdn.discordapp.com/banners/{guild['id']}/{banner_hash}.{ext}?size=1024",
            is_gif=is_gif,
        )

    def get_guild_splash(self, guild):
        splash_hash = guild.get("splash")
        if not splash_hash:
            return None
        return self._download_image_b64(
            f"https://cdn.discordapp.com/splashes/{guild['id']}/{splash_hash}.png?size=1024",
            is_gif=False,
        )

    def modify_guild(self, guild_id, data):
        resp = self._request("PATCH", f"/guilds/{guild_id}", json=data)
        return bool(resp and resp.status_code == 200), self._api_error(resp)

    def delete_channel(self, channel_id):
        resp = self._request("DELETE", f"/channels/{channel_id}")
        return bool(resp and resp.status_code in (200, 204))

    def delete_role(self, guild_id, role_id):
        resp = self._request("DELETE", f"/guilds/{guild_id}/roles/{role_id}")
        return bool(resp and resp.status_code in (200, 204))

    def delete_emoji(self, guild_id, emoji_id):
        resp = self._request("DELETE", f"/guilds/{guild_id}/emojis/{emoji_id}")
        return bool(resp and resp.status_code in (200, 204))

    def delete_sticker(self, guild_id, sticker_id):
        resp = self._request("DELETE", f"/guilds/{guild_id}/stickers/{sticker_id}")
        return bool(resp and resp.status_code in (200, 204))

    def create_role(self, guild_id, role):
        base = {
            "name": str(role.get("name") or "role")[:100],
            "color": int(role.get("color", 0) or 0),
            "permissions": str(role.get("permissions", "0")),
            "hoist": bool(role.get("hoist", False)),
            "mentionable": bool(role.get("mentionable", False)),
        }
        payload = dict(base)
        if role.get("unicode_emoji"):
            payload["unicode_emoji"] = role["unicode_emoji"]

        resp = self._request("POST", f"/guilds/{guild_id}/roles", json=payload)
        if resp and resp.status_code in (200, 201):
            return resp.json(), None

        # Fallback: target server may lack role icon boost tier for unicode_emoji
        if resp and resp.status_code in (400, 403) and "unicode_emoji" in payload:
            retry = self._request("POST", f"/guilds/{guild_id}/roles", json=base)
            if retry and retry.status_code in (200, 201):
                return retry.json(), None
            resp = retry or resp

        return None, self._api_error(resp)

    def update_role_permissions(self, guild_id, role_id, permissions):
        resp = self._request(
            "PATCH",
            f"/guilds/{guild_id}/roles/{role_id}",
            json={"permissions": str(permissions)},
        )
        return bool(resp and resp.status_code == 200)

    def update_role_positions(self, guild_id, positions):
        if not positions:
            return False
        resp = self._request("PATCH", f"/guilds/{guild_id}/roles", json=positions)
        return bool(resp and resp.status_code == 200)

    def create_emoji(self, guild_id, name, image_data):
        resp = self._request(
            "POST",
            f"/guilds/{guild_id}/emojis",
            json={"name": name, "image": image_data},
        )
        return bool(resp and resp.status_code in (200, 201)), self._api_error(resp)

    def create_sticker(self, guild_id, sticker):
        fmt = sticker.get("format_type", 1)  # 1=PNG, 2=APNG, 3=LOTTIE, 4=GIF
        if fmt == 3:
            return False, "Lottie stickers cannot be cloned via upload"
        ext = "gif" if fmt == 4 else "png"
        mime = "image/gif" if fmt == 4 else "image/png"
        url = f"https://media.discordapp.net/stickers/{sticker['id']}.{ext}"
        try:
            img_resp = requests.get(url, timeout=20)
            if img_resp.status_code != 200:
                return False, f"download failed (HTTP {img_resp.status_code})"
        except requests.RequestException as exc:
            return False, f"download error: {exc}"

        data = {
            "name": str(sticker.get("name") or "sticker")[:30],
            "description": str(sticker.get("description") or "")[:100],
            "tags": str(sticker.get("tags") or "sticker")[:200],
        }
        files = {"file": (f"sticker.{ext}", img_resp.content, mime)}
        resp = self._request("POST", f"/guilds/{guild_id}/stickers", is_multipart=True, data=data, files=files)
        return bool(resp and resp.status_code in (200, 201)), self._api_error(resp)

    def _map_overwrites(self, source_overwrites, role_mapping):
        """Convert permission overwrites from source IDs to target IDs (including @everyone)."""
        mapped = []
        if not isinstance(source_overwrites, list):
            return mapped
        for ow in source_overwrites:
            ow_type = ow.get("type", 0)
            ow_id = str(ow.get("id", ""))
            if ow_type == 0 and ow_id in role_mapping:
                mapped.append({
                    "id": str(role_mapping[ow_id]),
                    "type": 0,
                    "allow": str(ow.get("allow", "0")),
                    "deny": str(ow.get("deny", "0")),
                })
        return mapped

    def create_channel(self, guild_id, channel, parent_id=None, overwrites=None, force_type=None):
        ctype = force_type if force_type is not None else channel.get("type", 0)
        raw_name = channel.get("name")
        safe_name = (str(raw_name).strip()[:100] if raw_name is not None else "") or "hidden"
        data = {
            "name": safe_name,
            "type": ctype,
        }
        if parent_id:
            data["parent_id"] = str(parent_id)
        if "position" in channel and isinstance(channel["position"], int) and channel["position"] >= 0:
            data["position"] = channel["position"]
        if overwrites:
            data["permission_overwrites"] = overwrites

        if ctype in (0, 5):  # text / announcement
            if channel.get("topic"):
                data["topic"] = str(channel["topic"])[:1024]
            if channel.get("nsfw"):
                data["nsfw"] = True
            rl = channel.get("rate_limit_per_user")
            if rl:
                data["rate_limit_per_user"] = max(0, min(int(rl), 21600))
            archive_dur = channel.get("default_auto_archive_duration")
            if archive_dur in (60, 1440, 4320, 10080):
                data["default_auto_archive_duration"] = archive_dur
        elif ctype in (2, 13):  # voice / stage
            if channel.get("bitrate"):
                data["bitrate"] = max(8000, min(int(channel["bitrate"]), 96000))
            if ctype == 2 and channel.get("user_limit"):
                data["user_limit"] = max(0, min(int(channel["user_limit"]), 99))
            if channel.get("nsfw"):
                data["nsfw"] = True
            if channel.get("rtc_region"):
                data["rtc_region"] = channel["rtc_region"]
        elif ctype in (15, 16):  # forum / media
            if channel.get("topic"):
                data["topic"] = str(channel["topic"])[:4096]
            if channel.get("nsfw"):
                data["nsfw"] = True
            rl = channel.get("rate_limit_per_user")
            if rl:
                data["rate_limit_per_user"] = max(0, min(int(rl), 21600))

        resp = self._request("POST", f"/guilds/{guild_id}/channels", json=data)
        if resp and resp.status_code in (200, 201):
            return resp.json(), None

        # Fallback 1: target guild lacks Community feature for announcement/stage/forum/media
        if resp and resp.status_code in (400, 403) and ctype in (5, 13, 15, 16):
            fallback_type = 2 if ctype == 13 else 0
            type_label = {5: "announcement", 13: "stage", 15: "forum", 16: "media"}[ctype]
            fb_label = "voice" if fallback_type == 2 else "text"
            res, err = self.create_channel(
                guild_id, channel, parent_id=parent_id, overwrites=overwrites, force_type=fallback_type
            )
            if res:
                self.warn(
                    f"'{safe_name}' is {type_label} — target lacks Community, created as {fb_label}."
                )
            return res, err

        # Fallback 2: bitrate too high for target server boost tier
        if resp and resp.status_code == 400 and ctype in (2, 13) and data.get("bitrate", 64000) > 64000:
            data["bitrate"] = 64000
            retry = self._request("POST", f"/guilds/{guild_id}/channels", json=data)
            if retry and retry.status_code in (200, 201):
                return retry.json(), None
            resp = retry or resp

        # Fallback 3: strip optional metadata that can trigger 50035 Invalid Form Body
        if resp and resp.status_code == 400:
            minimal = {"name": safe_name, "type": ctype}
            if parent_id:
                minimal["parent_id"] = str(parent_id)
            if overwrites:
                minimal["permission_overwrites"] = overwrites
            retry = self._request("POST", f"/guilds/{guild_id}/channels", json=minimal)
            if retry and retry.status_code in (200, 201):
                self.warn(f"Created '{safe_name}' using minimal fields (Discord rejected extra metadata).")
                return retry.json(), None
            resp = retry or resp

        # Fallback 4: restricted permission overwrite rejected (403/400)
        if resp and resp.status_code in (400, 403) and overwrites:
            bare = {"name": safe_name, "type": ctype}
            if parent_id:
                bare["parent_id"] = str(parent_id)
            retry = self._request("POST", f"/guilds/{guild_id}/channels", json=bare)
            if retry and retry.status_code in (200, 201):
                self.warn(f"Created '{safe_name}' without restricted overwrites (missing perms).")
                return retry.json(), None
            resp = retry or resp

        return None, self._api_error(resp)

    def update_channel_positions(self, guild_id, positions):
        """Silently bulk-update channel & category positions (no parent_id to avoid 40009)."""
        if not positions:
            return True, None
        all_ok = True
        last_err = None
        for i in range(0, len(positions), 50):
            chunk = positions[i : i + 50]
            resp = self._request("PATCH", f"/guilds/{guild_id}/channels", json=chunk)
            if not (resp and resp.status_code in (200, 204)):
                all_ok = False
                last_err = self._api_error(resp)
            time.sleep(0.3)
        return all_ok, last_err

    # ── UI Helpers ────────────────────────────────────────────────────────────

    def show_servers(self, guilds):
        self.section(f"YOUR SERVERS ({len(guilds)})")
        print(f"  {Colors.MUTED}{'#':>3}   {'SERVER NAME':<38}  {'SERVER ID':<20}{Colors.RESET}")
        print(f"  {Colors.BLUE}{'─' * 68}{Colors.RESET}")
        for idx, guild in enumerate(guilds, 1):
            name = guild.get("name", "Unnamed")[:36]
            gid = guild.get("id", "")
            owner_tag = f"{Colors.GREEN}*{Colors.RESET}" if guild.get("owner") else " "
            print(
                f"  {Colors.LIGHT_BLUE}{idx:>3}{Colors.RESET} {owner_tag} "
                f"{Colors.WHITE}{name:<38}  {Colors.MUTED}{gid:<20}{Colors.RESET}"
            )
        print(f"  {Colors.MUTED}* = Server Owner{Colors.RESET}")

    def resolve_server_input(self, prompt, guilds):
        raw = input(f"  {Colors.BLUE}[?]{Colors.RESET} {prompt}: ").strip()
        if not raw or not raw.isdigit():
            return None
        idx = int(raw)
        if 1 <= idx <= len(guilds):
            return str(guilds[idx - 1]["id"])
        if len(raw) >= 15:
            return raw
        return None

    def collect_clone_options(self):
        self.section("CLEAN TARGET SERVER OPTIONS")
        opts = {
            "del_channels": self.ask_yes_no("Delete existing channels & categories on target?", default=True),
            "del_roles": self.ask_yes_no("Delete existing roles on target?", default=True),
            "del_emojis": self.ask_yes_no("Delete existing emojis on target?", default=False),
            "del_stickers": self.ask_yes_no("Delete existing stickers on target?", default=False),
        }

        self.section("COPY FROM SOURCE SERVER OPTIONS")
        opts["copy_settings"] = self.ask_yes_no("Copy server settings (name, icon, banner, splash, defaults)?", default=True)
        opts["copy_roles"] = self.ask_yes_no("Copy roles & permissions?", default=True)
        opts["copy_managed_roles"] = (
            self.ask_yes_no("Copy bot/managed roles too (as regular roles)?", default=False)
            if opts["copy_roles"]
            else False
        )
        opts["copy_categories"] = self.ask_yes_no("Copy categories?", default=True)
        opts["copy_channels"] = self.ask_yes_no(
            "Copy channels (text, voice, announcement, stage, forum, media)?", default=True
        )
        opts["copy_emojis"] = self.ask_yes_no("Copy emojis?", default=True)
        opts["copy_stickers"] = self.ask_yes_no("Copy stickers?", default=False)
        return opts

    def show_options_summary(self, source_name, target_name, opts):
        def fmt(val):
            return f"{Colors.GREEN}YES{Colors.RESET}" if val else f"{Colors.RED}NO{Colors.RESET}"

        self.section("CLONE PLAN SUMMARY")
        print(f"  {Colors.BLUE}Source:{Colors.RESET} {Colors.WHITE}{source_name}{Colors.RESET}")
        print(f"  {Colors.BLUE}Target:{Colors.RESET} {Colors.WHITE}{target_name}{Colors.RESET}\n")
        print(
            f"  {Colors.RED}Delete:{Colors.RESET}  "
            f"Channels: {fmt(opts['del_channels'])}  |  "
            f"Roles: {fmt(opts['del_roles'])}  |  "
            f"Emojis: {fmt(opts['del_emojis'])}  |  "
            f"Stickers: {fmt(opts['del_stickers'])}"
        )
        print(
            f"  {Colors.GREEN}Copy:{Colors.RESET}    "
            f"Settings: {fmt(opts['copy_settings'])}  |  "
            f"Roles: {fmt(opts['copy_roles'])}  |  "
            f"Managed Roles: {fmt(opts['copy_managed_roles'])}"
        )
        print(
            f"           "
            f"Categories: {fmt(opts['copy_categories'])}  |  "
            f"Channels: {fmt(opts['copy_channels'])}  |  "
            f"Emojis: {fmt(opts['copy_emojis'])}  |  "
            f"Stickers: {fmt(opts['copy_stickers'])}"
        )

    # ── Backup Feature ────────────────────────────────────────────────────────

    def backup_server(self, guild_id):
        self.section("CREATING SERVER BACKUP")
        guild = self.get_guild(guild_id)
        if not guild:
            self.warn("Failed to fetch server data. Verify the Server ID and access.")
            return None

        roles = self.get_guild_roles(guild_id)
        channels = self.get_guild_channels(guild_id)
        emojis = self.get_guild_emojis(guild_id)
        stickers = self.get_guild_stickers(guild_id)

        backup = {
            "tool": "Discord-Zero-Cloner 2.0 (API v10)",
            "exported_at": datetime.now().isoformat(timespec="seconds"),
            "guild": {
                "id": guild.get("id"),
                "name": guild.get("name"),
                "description": guild.get("description"),
                "icon": guild.get("icon"),
                "banner": guild.get("banner"),
                "splash": guild.get("splash"),
                "verification_level": guild.get("verification_level"),
                "default_message_notifications": guild.get("default_message_notifications"),
                "explicit_content_filter": guild.get("explicit_content_filter"),
                "preferred_locale": guild.get("preferred_locale"),
                "features": guild.get("features", []),
            },
            "roles": roles,
            "channels": channels,
            "emojis": [
                {"id": e.get("id"), "name": e.get("name"), "animated": e.get("animated", False)}
                for e in emojis
            ],
            "stickers": [
                {"id": s.get("id"), "name": s.get("name"), "format_type": s.get("format_type")}
                for s in stickers
            ],
        }

        safe_guild_name = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in guild.get("name", "server"))
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups")
        os.makedirs(backup_dir, exist_ok=True)
        out_path = os.path.join(backup_dir, f"{safe_guild_name}_{stamp}.json")

        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(backup, f, indent=2, ensure_ascii=False)

        self.ok(f"Saved backup to {Colors.LIGHT_BLUE}{out_path}{Colors.RESET}")
        self.info(
            f"Captured {len(roles)} roles, {len(channels)} channels/categories, "
            f"{len(emojis)} emojis, {len(stickers)} stickers."
        )
        return out_path

    # ── Core Cloning Logic ────────────────────────────────────────────────────

    def clear_target_server(self, target_guild_id, opts):
        if not any((opts["del_channels"], opts["del_roles"], opts["del_emojis"], opts["del_stickers"])):
            return

        self.section("CLEANING TARGET SERVER")

        if opts["del_channels"]:
            channels = self.get_guild_channels(target_guild_id)
            deleted = 0
            for ch in channels:
                name = ch.get("name") or ch.get("id")
                if self.delete_channel(ch["id"]):
                    deleted += 1
                    print(f"  {Colors.RED}[-]{Colors.RESET} Deleted channel: {Colors.MUTED}{name}{Colors.RESET}")
                else:
                    self.warn(f"Could not delete channel: {name}")
                time.sleep(0.15)
            self.ok(f"Deleted {deleted}/{len(channels)} channels.")

        if opts["del_emojis"]:
            emojis = self.get_guild_emojis(target_guild_id)
            deleted = 0
            for em in emojis:
                if self.delete_emoji(target_guild_id, em["id"]):
                    deleted += 1
                    print(f"  {Colors.RED}[-]{Colors.RESET} Deleted emoji: {Colors.MUTED}{em['name']}{Colors.RESET}")
                else:
                    self.warn(f"Could not delete emoji: {em['name']}")
                time.sleep(0.15)
            self.ok(f"Deleted {deleted}/{len(emojis)} emojis.")

        if opts["del_stickers"]:
            stickers = self.get_guild_stickers(target_guild_id)
            deleted = 0
            for st in stickers:
                if self.delete_sticker(target_guild_id, st["id"]):
                    deleted += 1
                    print(f"  {Colors.RED}[-]{Colors.RESET} Deleted sticker: {Colors.MUTED}{st['name']}{Colors.RESET}")
                else:
                    self.warn(f"Could not delete sticker: {st['name']}")
                time.sleep(0.15)
            self.ok(f"Deleted {deleted}/{len(stickers)} stickers.")

        if opts["del_roles"]:
            roles = self.get_guild_roles(target_guild_id)
            deletable = [
                r for r in roles
                if str(r.get("id")) != str(target_guild_id) and not r.get("managed", False)
            ]
            deletable.sort(key=lambda r: r.get("position", 0), reverse=True)
            deleted = 0
            for role in deletable:
                if self.delete_role(target_guild_id, role["id"]):
                    deleted += 1
                    print(f"  {Colors.RED}[-]{Colors.RESET} Deleted role: {Colors.MUTED}{role['name']}{Colors.RESET}")
                else:
                    self.warn(f"Could not delete role (higher than yours?): {role['name']}")
                time.sleep(0.15)
            self.ok(f"Deleted {deleted}/{len(deletable)} roles.")

    def _apply_guild_settings(self, source_guild, target_guild_id):
        self.section("CLONING SERVER SETTINGS")
        guild_name = source_guild["name"]
        payload = {"name": guild_name}

        for key in (
            "description",
            "verification_level",
            "default_message_notifications",
            "explicit_content_filter",
            "afk_timeout",
            "preferred_locale",
            "premium_progress_bar_enabled",
        ):
            if source_guild.get(key) is not None:
                payload[key] = source_guild[key]

        icon_data = self.get_guild_icon(source_guild, allow_gif=True)
        if icon_data:
            payload["icon"] = icon_data

        ok, _ = self.modify_guild(target_guild_id, payload)
        if ok:
            self.ok("Server settings (name" + (", icon" if icon_data else "") + ", defaults) updated.")
        else:
            # Progressive fallback for non-boosted / non-community target servers
            fallback = {"name": guild_name}
            if icon_data:
                fallback["icon"] = (
                    self.get_guild_icon(source_guild, allow_gif=False)
                    if str(source_guild.get("icon") or "").startswith("a_")
                    else icon_data
                )
            ok, err = self.modify_guild(target_guild_id, fallback)
            if ok:
                self.ok("Server name" + (" and icon" if fallback.get("icon") else "") + " updated.")
            else:
                ok_name, err_name = self.modify_guild(target_guild_id, {"name": guild_name})
                if ok_name:
                    self.ok("Server name updated.")
                else:
                    self.warn(f"Could not update server name/settings: {err_name or err}")

        # Optional banner & splash (only succeeds if target server boost tier supports it)
        banner_data = self.get_guild_banner(source_guild, allow_gif=True)
        if banner_data:
            b_ok, _ = self.modify_guild(target_guild_id, {"banner": banner_data})
            if b_ok:
                self.ok("Server banner updated.")
        splash_data = self.get_guild_splash(source_guild)
        if splash_data:
            s_ok, _ = self.modify_guild(target_guild_id, {"splash": splash_data})
            if s_ok:
                self.ok("Server invite splash updated.")

    def clone_server(self, source_guild_id, target_guild_id, opts):
        started_at = time.time()
        source_guild = self.get_guild(source_guild_id)
        target_guild = self.get_guild(target_guild_id)
        if not source_guild or not target_guild:
            self.warn("Failed to fetch source or target server. Check the IDs and your access.")
            return False

        self.section("FETCHING SOURCE SERVER DATA")
        source_roles = self.get_guild_roles(source_guild_id)
        source_channels = self.get_guild_channels(source_guild_id)
        source_emojis = self.get_guild_emojis(source_guild_id) if opts["copy_emojis"] else []
        source_stickers = self.get_guild_stickers(source_guild_id) if opts["copy_stickers"] else []

        normal_roles = [
            r for r in source_roles
            if str(r.get("id")) != str(source_guild_id) and not r.get("managed", False)
        ]
        managed_roles = [
            r for r in source_roles
            if str(r.get("id")) != str(source_guild_id) and r.get("managed", False)
        ]

        cat_count = sum(1 for c in source_channels if c.get("type") == 4)
        text_count = sum(1 for c in source_channels if c.get("type") == 0)
        annc_count = sum(1 for c in source_channels if c.get("type") == 5)
        voice_count = sum(1 for c in source_channels if c.get("type") == 2)
        stage_count = sum(1 for c in source_channels if c.get("type") == 13)
        forum_count = sum(1 for c in source_channels if c.get("type") == 15)
        media_count = sum(1 for c in source_channels if c.get("type") == 16)

        self.ok(f"Loaded {Colors.WHITE}{source_guild['name']}{Colors.RESET}")
        print(
            f"      {Colors.BLUE}Roles:{Colors.RESET}    {len(source_roles)} total "
            f"{Colors.MUTED}({len(normal_roles)} normal, {len(managed_roles)} bot/managed, 1 @everyone){Colors.RESET}"
        )
        ch_parts = [f"{cat_count} categories", f"{text_count} text"]
        if annc_count:
            ch_parts.append(f"{annc_count} announcement")
        ch_parts.append(f"{voice_count} voice")
        if stage_count:
            ch_parts.append(f"{stage_count} stage")
        if forum_count:
            ch_parts.append(f"{forum_count} forum")
        if media_count:
            ch_parts.append(f"{media_count} media")
        print(
            f"      {Colors.BLUE}Channels:{Colors.RESET} {len(source_channels)} total "
            f"{Colors.MUTED}({', '.join(ch_parts)}){Colors.RESET}"
        )
        if opts["copy_emojis"]:
            print(f"      {Colors.BLUE}Emojis:{Colors.RESET}   {len(source_emojis)} total")
        if opts["copy_stickers"]:
            print(f"      {Colors.BLUE}Stickers:{Colors.RESET} {len(source_stickers)} total")

        target_features = set(target_guild.get("features", []))
        if (annc_count or stage_count or forum_count or media_count) and "COMMUNITY" not in target_features:
            self.warn(
                "Target server does NOT have Community enabled. Discord API requires Community for true "
                "Announcement/Stage/Forum/Media channels — they will be created as regular Text/Voice channels."
            )

        hidden_masked = [
            c for c in source_channels
            if str(c.get("name") or "").strip().lower() in ("", "hidden")
        ]
        if hidden_masked:
            self.warn(
                f"Note: Discord returned {len(hidden_masked)} channel(s)/category(s) as 'hidden' "
                "(lacking View Channel permission). They will still be cloned as 'hidden' with their permissions intact."
            )

        # Step 1: Clear target server per user choices
        self.clear_target_server(target_guild_id, opts)

        # Step 2: Copy server settings
        if opts["copy_settings"]:
            self._apply_guild_settings(source_guild, target_guild_id)

        # Always map @everyone role (its ID equals the guild ID in Discord)
        role_mapping = {str(source_guild_id): str(target_guild_id)}

        # Step 3: Copy roles in exact position order
        roles_cloned = 0
        roles_target = 0
        if opts["copy_roles"]:
            self.section("CLONING ROLES")
            everyone_role = next((r for r in source_roles if str(r.get("id")) == str(source_guild_id)), None)
            if everyone_role and self.update_role_permissions(
                target_guild_id, target_guild_id, everyone_role.get("permissions", "0")
            ):
                self.ok("Synced @everyone permissions.")

            if opts.get("copy_managed_roles"):
                cloneable_roles = [r for r in source_roles if str(r.get("id")) != str(source_guild_id)]
            else:
                cloneable_roles = [
                    r for r in source_roles
                    if str(r.get("id")) != str(source_guild_id) and not r.get("managed", False)
                ]
            cloneable_roles.sort(key=lambda r: r.get("position", 0))
            roles_target = len(cloneable_roles)

            role_positions_payload = []
            for idx, role in enumerate(cloneable_roles, 1):
                new_role, err = self.create_role(target_guild_id, role)
                if new_role and "id" in new_role:
                    role_mapping[str(role["id"])] = str(new_role["id"])
                    role_positions_payload.append({"id": str(new_role["id"]), "position": idx})
                    roles_cloned += 1
                    print(
                        f"  {Colors.GREEN}[+]{Colors.RESET} {self._progress(idx, roles_target)} "
                        f"Role: {Colors.WHITE}{role['name']}{Colors.RESET}"
                    )
                else:
                    self.warn(f"Failed to create role '{role.get('name')}': {err}")
                time.sleep(0.25)

            if role_positions_payload:
                if self.update_role_positions(target_guild_id, role_positions_payload):
                    self.ok("Role hierarchy order synchronized.")
                else:
                    self.warn("Could not fully sync role hierarchy positions.")

            self.ok(f"Cloned {roles_cloned}/{roles_target} roles.")

        # Step 4: Copy categories in exact position order
        category_map = {}
        channel_map = {}
        categories_cloned = 0
        cat_position_payload = []
        ch_position_payload = []

        categories = sorted(
            [c for c in source_channels if c.get("type") == 4],
            key=lambda c: c.get("position", 0),
        )

        if opts["copy_categories"]:
            self.section("CLONING CATEGORIES")
            for idx, cat in enumerate(categories, 1):
                overwrites = self._map_overwrites(cat.get("permission_overwrites", []), role_mapping)
                new_cat, err = self.create_channel(target_guild_id, cat, overwrites=overwrites)
                if new_cat and "id" in new_cat:
                    category_map[str(cat["id"])] = str(new_cat["id"])
                    cat_position_payload.append({"id": str(new_cat["id"]), "position": idx - 1})
                    categories_cloned += 1
                    print(
                        f"  {Colors.GREEN}[+]{Colors.RESET} {self._progress(idx, len(categories))} "
                        f"Category: {Colors.LIGHT_BLUE}{new_cat.get('name', 'hidden')}{Colors.RESET}"
                    )
                else:
                    self.warn(f"Failed to create category '{cat.get('name')}': {err}")
                time.sleep(0.25)
            self.ok(f"Cloned {categories_cloned}/{len(categories)} categories.")

        # Step 5: Copy channels (text, announcement, forum, media, voice, stage) in exact order
        channels_cloned = 0
        channels_target = 0
        if opts["copy_channels"]:
            self.section("CLONING CHANNELS")
            supported_types = (0, 5, 15, 16, 2, 13)
            cat_pos_lookup = {str(c["id"]): c.get("position", 0) for c in categories}
            type_order = {0: 0, 5: 0, 15: 0, 16: 0, 2: 1, 13: 1}

            channels_to_clone = [c for c in source_channels if c.get("type") in supported_types]
            channels_to_clone.sort(
                key=lambda c: (
                    -1 if not c.get("parent_id") else cat_pos_lookup.get(str(c.get("parent_id")), 9999),
                    type_order.get(c.get("type"), 0),
                    c.get("position", 0),
                )
            )
            channels_target = len(channels_to_clone)

            group_counters = {}
            for idx, ch in enumerate(channels_to_clone, 1):
                src_parent = ch.get("parent_id")
                parent_id = category_map.get(str(src_parent)) if src_parent else None
                overwrites = self._map_overwrites(ch.get("permission_overwrites", []), role_mapping)

                new_ch, err = self.create_channel(
                    target_guild_id, ch, parent_id=parent_id, overwrites=overwrites
                )
                if new_ch and "id" in new_ch:
                    channel_map[str(ch["id"])] = str(new_ch["id"])
                    group_key = str(parent_id) if parent_id else "__root__"
                    seq_pos = group_counters.get(group_key, 0)
                    group_counters[group_key] = seq_pos + 1
                    ch_position_payload.append({"id": str(new_ch["id"]), "position": seq_pos})
                    channels_cloned += 1
                    print(
                        f"  {Colors.GREEN}[+]{Colors.RESET} {self._progress(idx, channels_target)} "
                        f"Channel: {Colors.WHITE}{new_ch.get('name', 'hidden')}{Colors.RESET}"
                    )
                else:
                    self.warn(f"Failed to create channel '{ch.get('name')}': {err}")
                time.sleep(0.25)

            self.ok(f"Cloned {channels_cloned}/{channels_target} channels.")

        # Step 6: Silently sync exact order (positions only — parent_id is already set on creation)
        if cat_position_payload:
            self.update_channel_positions(target_guild_id, cat_position_payload)
        if ch_position_payload:
            self.update_channel_positions(target_guild_id, ch_position_payload)

        # Link special guild channels (AFK / System channel) if cloned
        if opts["copy_settings"] and channel_map:
            special = {}
            src_sys = source_guild.get("system_channel_id")
            src_afk = source_guild.get("afk_channel_id")
            if src_sys and str(src_sys) in channel_map:
                special["system_channel_id"] = channel_map[str(src_sys)]
            if src_afk and str(src_afk) in channel_map:
                special["afk_channel_id"] = channel_map[str(src_afk)]
            if special:
                self.modify_guild(target_guild_id, special)

        # Step 7: Copy emojis
        emojis_cloned = 0
        if opts["copy_emojis"] and source_emojis:
            self.section("CLONING EMOJIS")
            for idx, emoji in enumerate(source_emojis, 1):
                is_gif = bool(emoji.get("animated"))
                ext = "gif" if is_gif else "png"
                url = f"https://cdn.discordapp.com/emojis/{emoji['id']}.{ext}"
                b64_img = self._download_image_b64(url, is_gif=is_gif)
                if b64_img:
                    ok, err = self.create_emoji(target_guild_id, emoji["name"], b64_img)
                    if ok:
                        emojis_cloned += 1
                        print(
                            f"  {Colors.GREEN}[+]{Colors.RESET} {self._progress(idx, len(source_emojis))} "
                            f"Emoji: {Colors.WHITE}:{emoji['name']}:{Colors.RESET}"
                        )
                    else:
                        self.warn(f"Skipped emoji '{emoji['name']}': {err}")
                else:
                    self.warn(f"Could not download emoji: {emoji['name']}")
                time.sleep(0.55)
            self.ok(f"Cloned {emojis_cloned}/{len(source_emojis)} emojis.")

        # Step 8: Copy stickers
        stickers_cloned = 0
        if opts["copy_stickers"] and source_stickers:
            self.section("CLONING STICKERS")
            for idx, sticker in enumerate(source_stickers, 1):
                ok, err = self.create_sticker(target_guild_id, sticker)
                if ok:
                    stickers_cloned += 1
                    print(
                        f"  {Colors.GREEN}[+]{Colors.RESET} {self._progress(idx, len(source_stickers))} "
                        f"Sticker: {Colors.WHITE}{sticker['name']}{Colors.RESET}"
                    )
                else:
                    self.warn(f"Skipped sticker '{sticker['name']}': {err}")
                time.sleep(0.6)
            self.ok(f"Cloned {stickers_cloned}/{len(source_stickers)} stickers.")

        elapsed = format_duration(time.time() - started_at)
        self.section("CLONE COMPLETE")
        if opts["copy_roles"]:
            print(f"  {Colors.GREEN}Roles cloned:{Colors.RESET}       {roles_cloned}/{roles_target}")
        if opts["copy_categories"]:
            print(f"  {Colors.GREEN}Categories cloned:{Colors.RESET}  {categories_cloned}/{len(categories)}")
        if opts["copy_channels"]:
            print(f"  {Colors.GREEN}Channels cloned:{Colors.RESET}    {channels_cloned}/{channels_target}")
        if opts["copy_emojis"]:
            print(f"  {Colors.GREEN}Emojis cloned:{Colors.RESET}      {emojis_cloned}/{len(source_emojis)}")
        if opts["copy_stickers"]:
            print(f"  {Colors.GREEN}Stickers cloned:{Colors.RESET}    {stickers_cloned}/{len(source_stickers)}")
        print(f"  {Colors.BLUE}Time elapsed:{Colors.RESET}       {elapsed}")
        print(f"{Colors.BLUE}{'─' * 66}{Colors.RESET}\n")
        return True

    # ── Main CLI Loop ─────────────────────────────────────────────────────────

    def run(self):
        while True:
            self.clear_screen()
            self.print_banner()
            self.section("TOKEN SETUP")
            print(f"  {Colors.MUTED}Enter your Discord user token (right-click to paste on Windows):{Colors.RESET}\n")
            token = input(f"  {Colors.BLUE}>{Colors.RESET} ").strip()

            if not token:
                self.warn("Token cannot be empty.")
                time.sleep(1.2)
                continue

            self.set_token(token)
            if not self.validate_token():
                input(f"\n  {Colors.MUTED}Press Enter to try again...{Colors.RESET}")
                continue

            time.sleep(0.8)

            while True:
                self.clear_screen()
                self.print_banner()
                self.section("MAIN MENU")
                print(f"  {Colors.GREEN}[1]{Colors.RESET} Clone Server")
                print(f"  {Colors.BLUE}[2]{Colors.RESET} Backup Server Layout (JSON)")
                print(f"  {Colors.LIGHT_BLUE}[3]{Colors.RESET} Change Token\n")

                choice = input(f"  {Colors.BLUE}>{Colors.RESET} Select option: ").strip()

                if choice == "1":
                    self.clear_screen()
                    self.print_banner()
                    guilds = self.get_guilds()
                    if not guilds:
                        self.warn("Failed to fetch servers.")
                        time.sleep(1.5)
                        continue

                    self.show_servers(guilds)
                    self.section("SELECT SERVERS")
                    print(f"  {Colors.MUTED}Enter either the server number (#) or the full Server ID.{Colors.RESET}\n")

                    source_id = self.resolve_server_input("Source Server (clone FROM)", guilds)
                    target_id = self.resolve_server_input("Target Server (clone TO)", guilds)

                    if not source_id or not target_id:
                        self.warn("Invalid server selection.")
                        time.sleep(1.5)
                        continue

                    if str(source_id) == str(target_id):
                        self.warn("Source and target server cannot be the same!")
                        time.sleep(1.8)
                        continue

                    source_guild = self.get_guild(source_id)
                    target_guild = self.get_guild(target_id)
                    if not source_guild or not target_guild:
                        self.warn("Could not access one or both servers. Verify the IDs.")
                        time.sleep(1.8)
                        continue

                    opts = self.collect_clone_options()
                    self.show_options_summary(source_guild["name"], target_guild["name"], opts)

                    print()
                    if self.ask_yes_no("Proceed with cloning using these settings?", default=False):
                        self.clone_server(source_id, target_id, opts)
                    else:
                        self.warn("Cloning cancelled.")

                    input(f"  {Colors.MUTED}Press Enter to continue...{Colors.RESET}")

                elif choice == "2":
                    self.clear_screen()
                    self.print_banner()
                    guilds = self.get_guilds()
                    if not guilds:
                        self.warn("Failed to fetch servers.")
                        time.sleep(1.5)
                        continue

                    self.show_servers(guilds)
                    self.section("BACKUP SERVER")
                    server_id = self.resolve_server_input("Server to back up (# or ID)", guilds)
                    if not server_id:
                        self.warn("Invalid server selection.")
                    else:
                        self.backup_server(server_id)
                    input(f"\n  {Colors.MUTED}Press Enter to continue...{Colors.RESET}")

                elif choice == "3":
                    self.info("Switching token...")
                    time.sleep(0.6)
                    break

                else:
                    self.warn("Invalid option.")
                    time.sleep(1)


if __name__ == "__main__":
    try:
        ZeroCloner().run()
    except KeyboardInterrupt:
        print(f"\n\n  {Colors.RED}Exited by user.{Colors.RESET}\n")
        sys.exit(0)
    except Exception as exc:
        print(f"\n  {Colors.RED}[!] Unexpected error:{Colors.RESET} {exc}")
        input("\n  Press Enter to exit...")
