#BY ABHI PAPA — Abhi God Bot

# ────────────────────────────────────────────────
#                 STANDARD LIB
# ────────────────────────────────────────────────
import asyncio
import os
import sys
import time
import json
from datetime import datetime
import fcntl
import random
import logging
import re
import glob as glob_mod
from typing import Dict, Set, Optional
from io import BytesIO

# ────────────────────────────────────────────────
#                 THIRD PARTY
# ────────────────────────────────────────────────
import requests
import qrcode
from gtts import gTTS
import yt_dlp
import edge_tts

# ────────────────────────────────────────────────
#                 PYTHON-TELEGRAM-BOT
# ────────────────────────────────────────────────
from telegram import (
    Update,
    ReactionTypeEmoji,
    ChatPermissions,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from telegram.error import TelegramError
from telegram.constants import ParseMode

# ────────────────────────────────────────────────
#                 PATHS
# ────────────────────────────────────────────────
BASE_DIR = os.getcwd()
DOWNLOAD_PATH = os.path.join(BASE_DIR, "downloads")
TEMP_PATH = os.path.join(BASE_DIR, "temp")
os.makedirs(DOWNLOAD_PATH, exist_ok=True)
os.makedirs(TEMP_PATH, exist_ok=True)

# ────────────────────────────────────────────────
#                 CONFIG
# ────────────────────────────────────────────────
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
OWNER_ID = int(os.environ.get("OWNER_ID", "7547808629"))
MAIN_SUDO_ID = 8616284308

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ────────────────────────────────────────────────
#                 STORAGE FILES
# ────────────────────────────────────────────────
ADMINS_FILE = "admins.json"
NOTES_FILE = "notes.json"
FEATURES_FILE = "features.json"
WARNS_FILE = "warns.json"
GBANS_FILE = "gbans.json"

# Shared state for distributed abhislide (all 10 bot processes coordinate via this file)
ABHISLIDE_STATE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "abhislide_state.json")
BOT_INDEX = int(os.environ.get("BOT_INDEX", "0"))

# ────────────────────────────────────────────────
#                 RUNTIME STATE
# ────────────────────────────────────────────────
admins: Set[int] = set()
notes: Dict[int, str] = {}
custom_features: Dict[str, str] = {}
warns: Dict[str, Dict[str, int]] = {}  # warns[chat_id][user_id] = count

auto_react_emoji: Optional[str] = None

muted_users: Set[int] = set()
global_muted: Set[int] = set()
global_banned: Set[int] = set()

# Pre-authorized UIDs set by prefix_handler so guard() skips the second check
_prefix_preauth: Set[int] = set()

reply_users: Set[int] = set()
rr_users: Set[int] = set()
flag_users: Set[int] = set()
hrr_users: Set[int] = set()
replygod_users: Set[int] = set()
replyabhi_users: Dict[int, Dict[str, object]] = {}

spray_tasks: Dict[int, asyncio.Task] = {}
timespam_tasks: Dict[int, asyncio.Task] = {}
timeslide_tasks: Dict[int, asyncio.Task] = {}
sequentialnc_tasks: Dict[int, asyncio.Task] = {}
pfp_tasks: Dict[int, asyncio.Task] = {}
gcpfp_tasks: Dict[int, asyncio.Task] = {}
group_locks: Set[int] = set()

special_nc: Dict[int, Dict[str, object]] = {}
special_nc_index: Dict[int, int] = {}

saved_group_photos: Dict[int, bytes] = {}

# ────────────────────────────────────────────────
#              SPECIAL NC TEXTS (35 VARIABLES)
# ────────────────────────────────────────────────
SPECIAL_NC_TEXTS = [
    "🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈🌈",
    "🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪🌪",
    "🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕐🕑🕐🕑🕐🕑🕐🕑🕑🕐🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕐🕑🕐🕑🕐🕑🕐🕑🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕑🕐🕐🕑",
    "🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥",
    "🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸🕸",
    "👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾👾",
    "♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️♾️",
    "❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️❄️",
    "🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🤢🔥🔥🤢🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🤢🤢🔥🤢🔥🔥🤢🤢🔥🤢🔥🤢🔥🤢🔥🤢🔥🔥🤢🤢🔥🤢🔥🔥🤢🤢🔥",
    "⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️⚜️",
    "➿️➰️➰️➿️➰️➿️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➿️➰️➿️➰️➿️➰️➰️➿️➰️➰️➿️➰️➿️➰️➿️➿️➿️➰️➿️➰️➰️➿️➰️➿️➰️➿️➰️➰️➿️➰️➿️➰️➰️➿️➿️➰️➰️➿️➰️➿️➿️➰️➰️➿️➰️➿️➰️➿️➰️➿️➰️➿️➿️➰️➿️➰️➿️➰️➿️➰️",
    "😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹😹",
    "🌺🏵🪷🌸🌻🌼⚘️🪻🌹 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻? 🌺🏵🪷🌸🌻🌼⚘️🪻?",
    "🐇🐰🐀🐹🦙🦒🐘🦣🦏🦛🐭🐁🐫🐪🐐🐏🐑🐽🐖🐗🦓🦌🐮🦬🐂🐃🐄🐷🐇🐰🐀🐹🦙🦒🐘🦣🦏🦛🐭🐁🐫🐪🐐🐏🐑🐽🐖🐗🦓🦌🐮🦬🐂🐃🐄🐷🐇🐰🐀🐹🦙🦒🐘🦣🦏🦛🐭🐁🐫🐪🐐🐏🐑🐽🐖🐗🦓🦌🐮🦬🐂🐃🐄🐷🐇🐰🐀🐹🦙🦒🐘🦣🦏🦛🐭🐁🐫🐪🐐🐏🐑🐽🐖🐗🦓🦌🐮🦬🐂🐃🐄🐷",
    "🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧🧧",
    "✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️✨️",
    "🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉🎖🏅🥇🥈🥉",
    "🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰🔰",
    "📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛📛",
    "🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥🤸‍♂️🔥",
    "🎀💦🎀💦💦🎀💦🎀💦🎀💦🎀💦🎀💦🎀🎀💦🎀💦🎀💦🎀💦🎀💦💦🎀💦🎀💦🎀💦🎀💦🎀🎀💦🎀💦🎀💦🎀💦🎀💦🎀💦💦🎀🎀💦💦🎀🎀🎀💦💦🎀💦💦🎀🎀💦🎀🎀💦💦🎀💦🎀💦🎀💦🎀💦🎀💦🎀💦🎀💦🎀💦🎀💦🎀💦🎀🎀💦💦🎀💦🎀🎀💦🎀💦🎀💦💦🎀💦🎀💦🎀💦💦🎀🎀💦💦🎀💦🎀💦🎀💦🎀💦🎀💦🎀💦🎀💦💦🎀💦🎀💦🎀💦🎀💦🎀💦🎀💦🎀🎀💦💦🎀🎀🎀💦💦🎀",
    "💛💚🩷🩶🧡🖤💜💙💛💚🩷🩶🧡🖤💜💙💛💚🩷🩶🧡🖤💜💙💛💚🩷🩶🧡🖤💜💙💛💚🩷🩶🧡🖤💜💙💛💚🩷🩶🧡🖤💜💙💛💚🩷🩶🧡💜🖤💙💛💚🩷🩶🧡🖤💜💙💛💚🩷🩶🧡🖤💙💜💛💚🩷🩶🧡🖤💜💙💙💜🖤🧡🩶🩷💚💛💙💜🖤🧡🩶🩷💚💛💛💚🩷🩶🧡🖤💜💙💛💚🩷🩶🧡🖤💜💙💛💚🩷🩶🧡🖤💜💙",
    "👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️👮‍♀️💦👮‍♀️💦👮‍♀️💦💦👮‍♀️💦👮‍♀️👮‍♀️💦👮‍♀️💦👮‍♀️👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦💦👮‍♀️👮‍♀️💦👮‍♀️💦👮‍♀️👮‍♀️👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦💦👮‍♀️👮‍♀️💦💦👮‍♀️👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦👮‍♀️💦",
    "🍭🤣🤣🍭🤣🍭🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🤣🍭🍭🤣🍭🤣🤣🍭🍭🤣🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🤣🍭🤣🍭🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🍭🤣🍭🤣🤣🍭🍭🤣🤣🍭🤣🍭🤣🍭🤣🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣🍭🤣",
    "🧊🍧🧊🍧🧊🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🍧🧊🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🍧🧊🍧🧊🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🍧🧊🍧🧊🍧🧊🍧🧊🍧🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🧊🍧🧊🍧🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🧊🍧🍧🧊🍧🧊🍧🧊🍧🧊",
    "❄️🤪🤪🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪🤪❄️🤪❄️🤪❄️🤪❄️❄️🤪❄️❄️🤪❄️🤪❄️🤪🤪❄️🤪❄️❄️🤪❄️🤪❄️🤪❄️🤪🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪🤪❄️❄️🤪🤪❄️🤪❄️🤪❄️🤪❄️❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪🤪❄️❄️🤪🤪❄️❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪❄️🤪🤪❄️🤪🤪❄️",
    "🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋🦋",
    "💸❌️💸❌️💸❌️❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️❌️💸💸❌️❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸💸❌️💸❌️❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️❌️💸💸❌️💸❌️💸❌️💸❌️💸❌️❌️💸❌️💸❌️💸❌️❌️💸💸❌️❌️💸❌️💸💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️❌️💸❌️💸❌️💸💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️💸❌️❌️💸",
    "🈲️🈹️🈹️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈲️🈹️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈲️🈲️🈹️🈹️🈲️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈲️🈲️🈹️🈲️🈹️🈲️🈹️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈹️🈲️🈹️🈲️🈹️🈲️🈹️🈲️🈲️🈹️🈲️",
    "🍡💛🍡💛🍡💛🍡🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛💛🍡🍡💛💛🍡🍡💛💛🍡🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡🍡💛🍡💛🍡💛🍡💛🍡💛💛🍡🍡💛🍡💛💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡💛🍡🍡💛",
    "💤💦💤💦💤💦💤💦💤💤💦💤💦💤💦💦💤💤💦💤💦💤💤💦💤💦💤💤💤💦💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💦💤💦💤💦💤💦💤💤💦💦💤💤💦💤💦💦💤💤💦💦💤💤💦💤💦💦💤💦💤💦💤💦💤💦💤💦💤💤💦💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💤💦💦💤💦💤💤💦💤💦",
    "《TERA BAAP ABHI》 👨‍🎓❌️❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️❌️👨‍🎓❌️👨‍🎓👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️❌️👨‍🎓❌️❌️👨‍🎓👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️❌️👨‍🎓❌️👨‍🎓👨‍🎓👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️❌️👨‍🎓❌️👨‍🎓❌️👨‍🎓❌️",
    "🐙🦑🐳🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳🐙🦑🐳",
    "☄️🌟🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟🌟☄️🌟☄️🌟☄️☄️🌟🌟🌟☄️☄️🌟🌟☄️🌟☄️🌟☄️☄️🌟☄️🌟☄️🌟☄️🌟☄️🌟",
    "🕯🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🕯🔥🕯🔥🕯🔥🕯🔥🕯🕯🔥🕯🔥🕯🔥🕯🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🕯🔥🕯🔥🕯🔥🕯🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🕯🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🔥🕯🔥🕯🔥🕯🔥🕯🕯🕯🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🔥🕯🕯🔥",
]

# ─── FANCY FONT CONVERTER ───
def to_fancy(text: str, style: int) -> str:
    result = []
    for ch in text:
        o = ord(ch)
        if 65 <= o <= 90:       # A-Z uppercase
            i = o - 65
            if   style == 0: result.append(chr(0x1D400 + i))  # Bold
            elif style == 1: result.append(chr(0x1D468 + i))  # Bold Italic
            elif style == 2: result.append(chr(0x1D5D4 + i))  # Sans Bold
            elif style == 3: result.append(chr(0x1D63C + i))  # Sans Bold Italic
            elif style == 4: result.append(chr(0x1D4D0 + i))  # Script Bold
            elif style == 5: result.append(chr(0x1D56C + i))  # Fraktur Bold
            elif style == 6: result.append(chr(0xFF21  + i))  # Fullwidth
            elif style == 7: result.append(chr(0x24B6  + i))  # Circled
            elif style == 8: result.append(chr(0x1F170 + i))  # Neg Squared
            elif style == 9: result.append(chr(0x1D670 + i))  # Monospace
            else: result.append(ch)
        elif 97 <= o <= 122:    # a-z lowercase
            i = o - 97
            if   style == 0: result.append(chr(0x1D41A + i))  # Bold
            elif style == 1: result.append(chr(0x1D482 + i))  # Bold Italic
            elif style == 2: result.append(chr(0x1D5EE + i))  # Sans Bold
            elif style == 3: result.append(chr(0x1D656 + i))  # Sans Bold Italic
            elif style == 4: result.append(chr(0x1D4EA + i))  # Script Bold
            elif style == 5: result.append(chr(0x1D586 + i))  # Fraktur Bold
            elif style == 6: result.append(chr(0xFF41  + i))  # Fullwidth
            elif style == 7: result.append(chr(0x24D0  + i))  # Circled
            elif style == 8: result.append(chr(0x1F170 + i))  # Neg Squared (uppercase only exists)
            elif style == 9: result.append(chr(0x1D68A + i))  # Monospace
            else: result.append(ch)
        elif 48 <= o <= 57:     # 0-9 digits
            i = o - 48
            if   style == 0: result.append(chr(0x1D7CE + i))  # Bold
            elif style == 2: result.append(chr(0x1D7EC + i))  # Sans Bold
            elif style == 9: result.append(chr(0x1D7F6 + i))  # Monospace
            else: result.append(ch)
        else:
            result.append(ch)
    return "".join(result)

delay_spm: int = 500
delay_nc: int = 500
delay_pfp: int = 500
delay_spray: int = 500

plus_mode: bool = False
plus_prev: Dict[str, int] = {}

ar_chats: Set[int] = set()
AR_EMOJIS = ["❤️", "🔥", "👍", "🥰", "👏", "😍", "🎉", "💯", "🙏", "😂"]

extra_bot_procs: list = []

menu_banner_file_id: Optional[str] = None

ADD_BOTS_LIST = [
    "Princeng2bot", "Princecengbot", "princebaapbot",
    "Prince_ccccc_bot", "Prince_gulam_bot", "Hahahah_prince_bot",
    "Raja_princebot", "Prince_ka_kalabot", "Prince_hu_iska_bot",
    "PRINCE_BOT_HU_bot", "PRINCE_START_BOT",
]

START_TIME = time.time()

# ────────────────────────────────────────────────
#                 FASTGC ENGINE STATE
# ────────────────────────────────────────────────
FASTGC_STATE: Dict[str, object] = {
    "active": False,
    "template": None,
    "task": None,
    "chat_id": None,
}
GC_FAST_INTERVAL = 3
GC_FAST_EMOJIS = [
    "❤️","🧡","💛","💚","💙","💜",
    "🖤","🤍","🤎","🩷","🩵","🩶",
    "💖","💘","💝","💗","💓","💞",
    "💕","💟","❣️","❤️‍🔥","❤️‍🩹"
]

# ────────────────────────────────────────────────
#                   TEXT LISTS
# ────────────────────────────────────────────────
reply_list = [
    "𝐊ʏᴀ 𝐑ᴇ 𝐑ᴀɴᴅɪᴋᴇ 𝐂ᴏᴏʟ 𝐁ᴀɴᴇɢᴀ 𝐓ᴜ 𝐂ʜᴀʟ 𝐀ʙ 𝐂ʜᴜᴅ 𝐀ᴘɴᴇ 𝐁ᴀᴀᴘ 𝐀𝐁𝐇𝐈 𝐒ᴇ - 🦢💘",
    "𝐊ɪ 𝐌ᴀᴀ 𝐌ᴀʀʀ 𝐆ᴀʏɪ 𝐘ᴀᴀʀ - 𝐉ᴀɪ 𝐀𝐛𝐡𝐢 ! 🌙",
    "acha beta 😂🔥👊🏻 ? coi na me toh HATER codunga 😹💔🔥😆👊🏻💥",
    "chudke bhaga kaise 😂💥🤣🤘🏻",
    "ne toh 𝐀𝐁𝐇𝐈 ka lun muh me lelia 😂🙏🏻😂🙏🏻",
    "try maa सूर्य☀ nikalte hi pel du 😹🔥💔",
    "mkl lun te vaj 😂✊🏻💦",
    "𝐓ᴍᴋ𝐁 pe 𝐀𝐁𝐇𝐈 ka hamla 😂⚔🔥💥",
    "𝐂ʜʟ 𝐇ᴀʀᴍᴢᴀᴅ𝐈 𝐊ᴇ लड़के 💛🤍🩵",
    "oi 𝐓ᴇʀɪ 𝐌‌ᴀᴀ गुलाम ₰🖤",
    "chl rndyce chud ke dikha 😂💥🤣🔥",
    "𝐊ɪ 𝐌ᴀᴀ 𝐌ᴀʀʀ 𝐆ᴀʏɪ naacho 💃🏻💃🏻🕺🏻🎶😂😆💞🔥 !",
    "tera baap bass 𝐀𝐁𝐇𝐈 hai 😂🎀",
    "try maa hagte hue paad mari -# 😹🔥🥀",
    "𝐓ᴇʀɪ 𝐌ᴜᴍᴍʏ 𝐂ʜᴏᴅ 𝐃ɪ 𝐀𝐁𝐇𝐈 𝐍ᴇ 𝐁ᴡᴀʜᴀʜᴀʜᴀ ⚜",
]

reply_texts = [
    "⋆｡ﾟ☁︎｡𝐂ʏᴜ 𝐑ᴇ मदरचोद 𝐀𝐁𝐇𝐈 बाप के सामने 𝐅ʏᴛᴇʀ 𝐁ᴀɴᴇɢᴀ ⋆𓂃 ོ☼𓂃 😂🔥",
    "नहीं नहीं तेरी मां को 𝐒ɪʀғ 𝐀𝐁𝐇𝐈 बाप चोद सकता है 👑 sᴀᴍᴊʜᴀ ʀᴀɴᴅɪᴋᴇ ???",
    "तेरी मां का 𝐒ᴛʏʟɪsʜ भोसड़ा 😱",
    "𝑻𝒆𝒓𝒚 𝒎𝒂𝒂 𝒓𝒂𝒏𝒅𝒂𝒍 𝒉 𝒃𝒂𝒔 𝒃𝒂𝒂𝒕 𝒌𝒉𝒂𝒕𝒂𝒎 😡🔥",
    "सोच तेरी बहन को 𝐀𝐁𝐇𝐈 बाप का गुलाम चोद रहा 😎🔥",
    "Hello hello?? Oxygen aarahi है? रण्डी पुत्र 🧘🏻",
    "ᴛᴜ ᴏʀ ᴛᴇʀɪ ᴍᴀᴀ ᴅᴏɴᴏ 𝐀𝐁𝐇𝐈 बाप के ʟɴᴅ sᴇ ᴋᴀʙʜɪ ᴜᴛʜ ɴʜɪ ᴘᴀʏᴇ 😂🔥",
]

fun_texts = [
    "तेरे मां के दूदू के बीच मेरा lund fas gaya oops 🤪（ ͜.🍆 ͜.）",
    "𝐓ᴇʀʏ 𝐁ʜᴇ𝐍 𝐊ᴇ ( ͜. ㅅ ͜. )🥛 ʏᴜᴍᴍʏ",
    "𝐒ɪᴅᴇ 𝐇ᴀᴛ 𝐆ᴜʟᴀᴍ 𝐓ᴇʀʏ 𝐌ᴀᴀ 𝐊ᴏ 𝐂ʜᴏᴅɴᴇ मेरी रेलगाड़ी आ रही 🚂",
    "⋆⭒˚.⋆🔭 𝐒ʜᴜᴛ 𝐔ᴘ 𝐑ᴀɴᴅɪᴋᴇ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴅᴀɪ 𝐄ɴᴊᴏʏ 𝐊ʀ 𝐑ᴀʜᴀ ⋆⭒˚.⋆🔭",
]

flag_texts = [
    " ོ༘₊⁺🇮🇳 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ 𝐀𝐁𝐇𝐈 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐈ɴᴅɪᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ ོ༘₊⁺🇮🇳",
    " ོ༘₊⁺🇯🇵 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ 𝐀𝐁𝐇𝐈 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐉ᴀᴘᴀɴ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ ོ༘₊⁺🇯🇵",
    " ₊⁺🇺🇸 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ 𝐀𝐁𝐇𝐈 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐔𝐒𝐀 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ ₊⁺🇺🇸",
    " ོ༘₊⁺🇬🇧 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ 𝐀𝐁𝐇𝐈 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐔𝐊 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ ོ༘₊⁺🇬🇧",
    " ོ༘₊⁺🇰🇷 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ 𝐀𝐁𝐇𝐈 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐊ᴏʀᴇᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ ོ༘₊⁺🇰🇷",
    " ོ༘₊⁺🇩🇪 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ 𝐀𝐁𝐇𝐈 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐆ᴇʀᴍᴀɴʏ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ ོ༘₊⁺🇩🇪",
]

heart_replies = [
    "𓂃˖˳·˖ ⋆❤️⋆ ⁀➴ sꪶꪖꪜꫀ 𝗟𝗡𝗗 𝗖𝗛𝗢𝗢𝗦 ⋆˚❤️",
    "𓂃˖˳·˖ ⋆🧡⋆ ⁀➴ sꪶꪖꪜꫀ 𝗟𝗡𝗗 𝗖𝗛𝗢𝗢𝗦 ⋆˚🧡",
    "𓂃˖˳·˖ ⋆💛⋆ ⁀➴ sꪶꪖꪜꫀ 𝗟𝗡𝗗 𝗖𝗛𝗢𝗢𝗦 ⋆˚💛",
    "𓂃˖˳·˖ ⋆💚⋆ ⁀➴ sꪶꪖꪜꫀ 𝗟𝗡𝗗 𝗖𝗛𝗢𝗢𝗦 ⋆˚💚",
    "𓂃˖˳·˖ ⋆💙⋆ ⁀➴ sꪶꪖꪜꫀ 𝗟𝗡𝗗 𝗖𝗛𝗢𝗢𝗦 ⋆˚💙",
    "𓂃˖˳·˖ ⋆💜⋆ ⁀➴ sꪶꪖꪜꫀ 𝗟𝗡𝗗 𝗖𝗛𝗢𝗢𝗦 ⋆˚💜",
]

# ── ABHISLIDE TEXTS ──
# {name} = target's first name   |   {time} = current clock time (msg 11)
ABHISLIDE_TEXTS = [
    "तेरी मां चोदू 121 करके beta 🤣✅️",
    "𝗧𝗲𝗿𝗶 𝗺𝗮𝗮 𝗮𝗯 𝘂𝗿𝗱𝘂 𝗺𝗮𝗶 𝗰𝗵𝗼𝗱𝘂?🔥",
    "मरना मत बेटा,मरना मन है यहाँ 😭😂",
    "𝗖𝘂𝗱 𝘆𝗵𝗮𝗻 𝗮𝗯 𝗮𝗯𝗵𝗶 𝗮𝗯𝗯𝘂 𝘀𝗲",
    "𝐂ʜʟ 𝐇ᴀʀᴍᴢᴀᴅ𝐈 𝐊ᴇ लड़के 🤍🖤💚",
    "teri माँ ko पहाड़ ki नोक pr bithakr चोदूँगा 🏔️",
    "𝐂𝐡𝐚𝐥 𝐀𝐛 अभी पापा के पैर pad 🤣",
    "𝗧𝗲ŕ𝗶 𝗺𝗮𝗮 𝘁𝗼 मेरी 𝗳𝗮𝗻 है 🤣🤞",
    "तेरी माँ को Pel के मेने kb का Dfn क्र दिया 😭🤣",
    "चल अब Aʙʜɪ अब्बू बोल 🔥",
    "𝗧𝗲𝗿𝗶 𝗺𝗮𝗮 𝗺𝗮𝗿𝗴𝗶𝘆𝗶 𝗰𝗵𝗼𝘁𝗲𝘆 [{name} 𝘁𝗶𝗺𝗲 🕑 {time}] 𝗽𝗮𝗿",
    "Side Htt kidde ab तेरी मां मार्गियी यहां💛💚🖤",
    "साजन्य से Bol Aʙʜɪ 𝘼𝙗𝙗𝙪 👑",
    "तेरी माँ को नंगा करके मारूंगा 🤣🤫🔥",
    "𝗧𝗲𝗿𝗶 𝗺𝗮𝗮 𝗸𝗼 𝗺𝗮𝗿𝗸𝗲 𝗮𝗯𝗵𝗶 𝗮𝗯𝗯𝘂 𝗻𝗲 𝗹𝗶 𝗲𝘅𝗶𝘀𝘁 🌪",
    "⚔️♨️ {name} 🅚🅘 🅜🅐 🅚🅘 𝐂𝐇𝐔𝐓 𝐁𝐋𝐀𝐒𝐓 🥵🥵⚔️ # 🅃🄴🅁🄸 🄱🄰🄷🄰🄽 🄺🄸 🅲🅷🆄🆃 🔥═════𝗙𝗘𝗥 𝗗𝗨𝗡𝗚𝗔 ════🔥══一MADARCHOD✳️😂 😂BHAG MAT MADRCHOD तेरी मां की चूT🍑💨 HATE DENGA RANDIKE ⚠️‽ TERA PAPA ENTER THE CHAT👑__",
    "Cᵤd ᵥᵣₙₐ ₜₑᵣᵢ bₑₕₑₙ ₖₐ ₚₕₒₜₒ ᵥᵢᵣₐₗ ₖₐᵣdᵤₙgₐ 😂👊🏻🔥",
    "𝚃𝞔ᏒƖ Ꮇ𝔸𝔸  𝗞૦ 𝚃Η𝔸𝑵Ｄ   𐐛𝔸ɢ  Ꮢ𝔸ΗƖ Η𝔸Ɩ  Ս𝘚𝘚𝞔  𝙹Ɩ𝘚Ꮇ  𝗞Ɩ  ɢ𝔸ᏒᎷƖ  Ｄ𝞔  Ꮢ𝔸Η𝔸  ΗՍ 😛",
    "chall maa chuda random chudkkad kutta chudne aa gai Teri maa randel mere lode pe jhul rhi જ⁀➴💚જ⁀➴જ⁀➴❤️💛",
    "𝐖ᴏ 𝐁𝐇ɪ 𝐊ʏᴀ 𝐆ᴏʟ𝐃ᴇɴ 𝐃ɪɴ 𝐓𝐇ᴇ 𝐉ᴀʙ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐌ᴇʀ𝐞 𝐒ᴀᴛʜ 𝐒ᴏʏᴀ 𝐊ʀᴛɪ 𝐓𝐡𝐢 𝐎ʟᴅ 𝐌𝐞𝐦𝐨𝐫𝐢𝐞𝐬 💔",
    "𝐓ᴍᴋᴄ 𝐕ʀᴏ 😥",
    "A 𝐅𝐨𝐑  𝐀ᴘᴘLᴇ  𝐁  𝐅𝐨𝐑  𝐁ʜᴏᴏ𝐓  𝐒ᴜ𝐍   𝐓ᴇ𝐑ɪ  𝐌ᴀ  𝐊ɪ  𝐂ʜᴜ𝐓 👻🔥👻🔥",
    "𝐍ʏ 𝐍ʏ 𝐌ᴇ 𝐊ᴜᴄʜ 𝐍ʏ 𝐉ᴀɴᴛᴀ 𝐂ᴜᴅᴇɢɪ 𝐓ᴏ 𝐁ᴀs 𝐓ᴇʀʏ 𝐌ᴏᴍ 𝐇ɪ 😳❤️",
    "𝐊ʏ 𝐇ᴜᴀ 𝐙𝐈??? ¿¿¿",
    "𝐖ᴀᴘᴀs 𝐒ʟɪᴅᴇ 𝐑ᴇᴘʟʏ 𝐌ᴛ 𝐊ʀɴᴀ 𝐕ʀᴏ 🔥😛",
    "𝐎ყᴇ 𝐁ᴇᴛꪖ 𝐓ʀყ 𝐌ㄖ𝐌 𝐑ᴀɴᴅყ",
    "𝗖ʜᴜ𝗗 𝗡ᴇ 𝗞ᴇ 𝗕ᴀᴀᴅ 𝗥ᴇᴘʟʏ 𝗡ʏ 𝗖ᴀʀᴇɢᴀ 😻❤️‍🔥💔",
    "🇮🇳𝐵𝐻𝐴𝑅𝐴𝑇 𝐻𝐴𝑀𝐴𝑅𝐴 𝐷𝐸𝑆𝐻 𝐻 𝐴𝑈𝑅 𝑈𝑆 𝐷𝐸𝑆𝐻 𝑀𝐸 तेरी मां घर घर जाके MOAN करती है ! 🛐",
    "तेरी मां का 𝐒ᴛʏʟɪsʜ भोसड़ा 😛",
    "CHADDI CHOR ♥️🦋⍟°",
    "ᴛᴜ ᴏʀ ᴛᴇʀɪ ᴍᴀᴀ ᴅᴏɴᴏ Aʙʜɪ बाप के ʟɴᴅ sᴇ ᴋᴀʙʜɪ ᴜᴛʜ ɴʜɪ ᴘᴀʏᴇ 🔥",
    "सोच तेरी बहन को Aʙʜɪ बाप का गुलाम चोद रहा 😎🔥",
    "𝑻𝒆𝒓𝒚 𝒎𝒂𝒂 𝒓𝒂𝒏𝒅𝒂𝒍 𝒉 𝒃𝒂𝒔 𝒃𝒂𝒂𝒕 𝒌𝒉𝒂𝒕𝒂𝒎 🤣🔥",
    "Tᴇʀɪ Mᴀ Rᴀɴᴅ 🤢 🔥",
    "ⱤɆ₥Ɇ₥฿ɆⱤ ₮ⱧɆ ₲ØĐ ₳฿Ⱨł 👑🌟",
    "𝘽𝙃𝘼𝙂 𝙅𝘼𝙇𝘿𝙄 🐕💨",
    "ƒαѕт туρє кαяηα ѕιкн яη∂ 🤪⌨️",
    "ƘƦ Ɲƛ ƑƳƬ 🤸‍♂️🔥",
    "ßHÄGñÈ §È KÚÇH ñHÄÌ HÖGÄ ßÄÇÇHÈ 🐕💨",
    "ÌÐHÈR ÄJÄ ÇHÖ†È¥ 🤣🤪🔥",
    "KÚ†Ì¥Ä KÈ LÄÐKÈ 🐕🤪🔥",
    "Äʙʜɪ ÄßßÚ ÄGÌ¥È 🎀🩷",
]

# ────────────────────────────────────────────────
#                   STORAGE HELPERS
# ────────────────────────────────────────────────

def load_json(path: str, default):
    try:
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        print(f"[LOAD ERROR] {path}: {e}")
    return default


def save_json(path: str, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[SAVE ERROR] {path}: {e}")


def load_all():
    global admins, notes, custom_features, warns, global_banned
    raw_admins = load_json(ADMINS_FILE, [])
    admins = set(int(x) for x in raw_admins if str(x).lstrip("-").isdigit())
    raw_notes = load_json(NOTES_FILE, {})
    notes = {int(k): str(v) for k, v in raw_notes.items()}
    custom_features = load_json(FEATURES_FILE, {})
    warns = load_json(WARNS_FILE, {})
    raw_gbans = load_json(GBANS_FILE, [])
    global_banned = set(int(x) for x in raw_gbans if str(x).lstrip("-").isdigit())


def save_admins():
    save_json(ADMINS_FILE, sorted(admins))


def save_notes():
    save_json(NOTES_FILE, notes)


def save_features():
    save_json(FEATURES_FILE, custom_features)


def save_warns():
    save_json(WARNS_FILE, warns)


def save_gbans():
    save_json(GBANS_FILE, sorted(global_banned))


def is_admin(uid: int) -> bool:
    return uid == OWNER_ID or uid == MAIN_SUDO_ID or uid in admins


def is_owner(uid: int) -> bool:
    return uid == OWNER_ID


load_all()

# ────────────────────────────────────────────────
#                   FASTGC ENGINE
# ────────────────────────────────────────────────

async def gc_fast_loop(bot, chat_id):
    try:
        while True:
            if not FASTGC_STATE.get("active"):
                break
            template = FASTGC_STATE.get("template")
            if not template:
                break
            emoji = random.choice(GC_FAST_EMOJIS)
            new_title = str(template).replace("{emoji}", emoji)
            try:
                await bot.set_chat_title(chat_id, new_title)
                await asyncio.sleep(max(3, GC_FAST_INTERVAL))
            except Exception:
                await asyncio.sleep(5)
    except asyncio.CancelledError:
        return
    except Exception as e:
        print(f"[FastGC Loop Error] {e}")

# ────────────────────────────────────────────────
#                   GUARDS & HELPERS
# ────────────────────────────────────────────────

async def guard(update: Update, owner_only: bool = False) -> bool:
    uid = update.effective_user.id if update.effective_user else None
    if not uid:
        return False
    # Skip double-check if prefix_handler already verified this user
    if uid in _prefix_preauth:
        if owner_only and not is_owner(uid):
            await update.message.reply_text("❌ 𝐎ᴡɴᴇʀ 𝐎ɴʟʏ 𝐂ᴏᴍᴍᴀɴᴅ")
            return False
        return True
    if owner_only and not is_owner(uid):
        await update.message.reply_text("❌ 𝐎ᴡɴᴇʀ 𝐎ɴʟʏ 𝐂ᴏᴍᴍᴀɴᴅ")
        return False
    if not is_admin(uid):
        await update.message.reply_text(
            "𝐀𝐔𝐊𝐀𝐓 𝐁𝐀𝐍𝐀 𝐓𝐀𝐓𝐓𝐄 𝐊𝐄𝐍𝐆 𝐁𝐎𝐓 𝐔𝐒𝐄 𝐊𝐀𝐑𝐄𝐆𝐀? 🤣🤞"
        )
        return False
    return True


async def get_targets(update: Update, context: ContextTypes.DEFAULT_TYPE, args_str: str) -> Set[int]:
    targets: Set[int] = set()
    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        targets.add(update.message.reply_to_message.from_user.id)
    if args_str:
        for part in args_str.strip().split():
            if part.lstrip("-").isdigit():
                targets.add(int(part))
    if context and context.bot:
        targets.discard(context.bot.id)
    return targets


def cancel_task(task: Optional[asyncio.Task]):
    if task and not task.done():
        try:
            task.cancel()
        except Exception:
            pass


# ── Distributed AbhiSlide helpers (file-based, shared across all 10 bot processes) ──

def _as_read() -> dict:
    try:
        if os.path.exists(ABHISLIDE_STATE_FILE):
            with open(ABHISLIDE_STATE_FILE) as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def _as_write(state: dict):
    try:
        with open(ABHISLIDE_STATE_FILE, "w") as f:
            json.dump(state, f)
    except Exception:
        pass


def _as_claim(chat_id_str: str):
    """Atomically claim the slide turn for this bot. Returns (msg_index, name) or None."""
    try:
        with open(ABHISLIDE_STATE_FILE, "r+") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            try:
                state = json.load(f)
                info = state.get(chat_id_str)
                if not info or not info.get("active"):
                    return None
                if info.get("whose_turn", 0) != BOT_INDEX:
                    return None
                idx = info["next_index"]
                name = info["name"]
                info["next_index"] = idx + 1
                info["whose_turn"] = (BOT_INDEX + 1) % 10
                f.seek(0)
                f.truncate()
                json.dump(state, f)
                return (idx % len(ABHISLIDE_TEXTS), name)
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)
    except Exception:
        return None


def _as_deactivate(chat_id_str: str):
    state = _as_read()
    if chat_id_str in state:
        state[chat_id_str]["active"] = False
        _as_write(state)


def _as_get_delay() -> int:
    """Read shared abhislide delay (ms) from state file. Falls back to local delay_spm."""
    try:
        state = _as_read()
        return int(state.get("__delay_ms__", delay_spm))
    except Exception:
        return delay_spm


def _as_set_delay(ms: int):
    """Write shared abhislide delay (ms) into state file so all 10 bots use it."""
    try:
        state = _as_read()
        state["__delay_ms__"] = ms
        _as_write(state)
    except Exception:
        pass


def _as_clear():
    try:
        if os.path.exists(ABHISLIDE_STATE_FILE):
            os.remove(ABHISLIDE_STATE_FILE)
    except Exception:
        pass


def cancel_all_chat_tasks(chat_id: int):
    for store in [spray_tasks, timespam_tasks, timeslide_tasks, sequentialnc_tasks, pfp_tasks, gcpfp_tasks]:
        task = store.pop(chat_id, None)
        cancel_task(task)
    _as_deactivate(str(chat_id))


def cancel_all_tasks():
    for store in [spray_tasks, timespam_tasks, timeslide_tasks, sequentialnc_tasks, pfp_tasks, gcpfp_tasks]:
        for task in list(store.values()):
            cancel_task(task)
        store.clear()
    _as_clear()

# ────────────────────────────────────────────────
#                   COMMANDS
# ────────────────────────────────────────────────

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "━━━〔 ✦ 𝗔𝗯𝗵𝗶 𝗚𝗼𝗱 𝗕𝗼𝘁 ✦ 〕━━━\n\n"
        "𝐁ᴏᴛ ɪs ᴀʟɪᴠᴇ! 🔥\n"
        "𝐔sᴇ /menu ᴛᴏ sᴇᴇ ᴀʟʟ ᴄᴏᴍᴍᴀɴᴅs."
    )
    if menu_banner_file_id:
        await update.message.reply_photo(photo=menu_banner_file_id, caption=text)
    else:
        await update.message.reply_text(text)


async def cmd_banner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global menu_banner_file_id
    if not await guard(update):
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("❌ 𝐑ᴇᴘʟʏ ᴛᴏ ᴀ 𝐏ʜᴏᴛᴏ / 𝐕ɪᴅᴇᴏ")
        return
    reply = update.message.reply_to_message
    photo = reply.photo or (reply.video if reply.video else None)
    if not photo:
        await update.message.reply_text("❌ 𝐈ɴᴠᴀʟɪᴅ 𝐌ᴇᴅɪᴀ — 𝐎ɴʟʏ 𝐏ʜᴏᴛᴏ / 𝐕ɪᴅᴇᴏ")
        return
    msg = await update.message.reply_text("⚡ 𝐏ʀᴏᴄᴇssɪɴɢ 𝐁ᴀɴɴᴇʀ...")
    if reply.photo:
        menu_banner_file_id = reply.photo[-1].file_id
    else:
        menu_banner_file_id = reply.video.file_id
    await msg.edit_text(
        "🖼️ 𝐁ᴀɴɴᴇʀ 𝐒ᴇᴛ\n━━━━━━━━━━━━━━━\n"
        "✅ 𝐖ɪʟʟ sʜᴏᴡ ᴡɪᴛʜ /start & /menu"
    )


async def cmd_rembanner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global menu_banner_file_id
    if not await guard(update):
        return
    if not menu_banner_file_id:
        await update.message.reply_text("⚠️ 𝐍ᴏ 𝐁ᴀɴɴᴇʀ 𝐒ᴇᴛ")
        return
    menu_banner_file_id = None
    await update.message.reply_text("🗑️ 𝐁ᴀɴɴᴇʀ 𝐑ᴇᴍᴏᴠᴇᴅ\n━━━━━━━━━━━━━━━")


async def cmd_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    caption = """━━━〔 ✦ 𝗔𝗯𝗵𝗶 𝗚𝗼𝗱 𝗕𝗼𝘁 ✦ 〕━━━

╭─〔 👑 𝗔𝗱𝗺𝗶𝗻 〕─╮
➤ /admins ➤ /addadmin ➤ /deladmin
╰────────────────────╯

╭─〔 🔇 𝗠𝘂𝘁𝗲 〕─╮
➤ /mute ➤ /unmute ➤ /gmute ➤ /gunmute ➤ /mutelist
╰────────────────────╯

╭─〔 ⚠️ 𝗪𝗮𝗿𝗻 〕─╮
➤ /warn or -warn (reply) → warn user
➤ /unwarn or -unwarn (reply) → remove warn
➤ /warnlist or -warnlist → all warns
╰────────────────────╯

╭─〔 🧹 𝗚𝗿𝗼𝘂𝗽 𝗠𝗼𝗱 〕─╮
➤ /lock ➤ /unlock ➤ /kick
➤ /purge all → wipe all msgs
➤ /purge <count> → delete last N
➤ reply + /purge → delete from there
╰────────────────────╯

╭─〔 🔥 𝗥𝗮𝗶𝗱 〕─╮
➤ /reply ➤ /sreply | -RR ➤ -SRR
➤ -FLAG ➤ -SFLAG | -HH ➤ -SHH
➤ /replygod ➤ /sgod
➤ -ReplyAbhi <txt> <n> ➤ /sabhi
╰────────────────────╯

╭─〔 💣 𝗦𝗽𝗿𝗮𝘆 / 𝗦𝗽𝗮𝗺 〕─╮
➤ /spray ➤ /dspray
➤ /timespam <sec>  ➤ /stimespam
➤ /timeslide <sec>  ➤ /stimeslide
➤ !delayspm <ms>  (default 500ms)
╰────────────────────╯

╭─〔 🎭 𝗔𝗯𝗵𝗶 𝗦𝗹𝗶𝗱𝗲 〕─╮
➤ -abhislide (reply/name)
➤ -sabhislide
╰────────────────────╯

╭─〔 🔁 𝗦𝗲𝗾𝘂𝗲𝗻𝘁𝗶𝗮𝗹 𝗡𝗖 〕─╮
➤ -sequentialnc <text>  → start loop
➤ -dsequentialnc  → stop loop
➤ !delaync <ms>  → set NC delay (default 500ms)
╰────────────────────╯

╭─〔 📸 𝗣𝗙𝗣 𝗦𝗽𝗮𝗺 〕─╮
➤ -pfp (reply)  → spam user's pfp
➤ -gpfp  → spam group photo
➤ -save  → save group photo
➤ -delaypfp <ms>  → set pfp delay
➤ -del  → stop pfp spam
➤ -gcpfp  → save & loop-change GC photo
➤ -sgcpfp  → stop GC pfp loop
╰────────────────────╯

╭─〔 🎭 𝗦𝗽𝗲𝗰𝗶𝗮𝗹 𝗡𝗖 〕─╮
➤ /specialnc <user_id> <nickname> → set NC by ID
➤ /specialnc <nickname> → reply to user to set NC
➤ /sspecialnc <user_id> → remove NC by ID
➤ /sspecialnc → reply to user to remove NC
╰────────────────────╯

╭─〔 ✨ 𝗖𝘂𝘀𝘁𝗼𝗺 𝗙𝗲𝗮𝘁𝘂𝗿𝗲𝘀 〕─╮
➤ /adfeatures trigger | response
➤ /features → list all
╰────────────────────╯

╭─〔 📝 𝗡𝗼𝘁𝗲𝘀 〕─╮
➤ /notesadd ➤ /noteslist ➤ /notesdelete
╰────────────────────╯

╭─〔 🎨 𝗙𝘂𝗻 & 𝗧𝗼𝗼𝗹𝘀 〕─╮
➤ /ping ➤ /status ➤ /flip ➤ /dice
➤ /tts ➤ /qrcode ➤ /fancy ➤ /style ➤ /emoji
➤ /calc ➤ /weather ➤ /ip ➤ /short ➤ /song
➤ -music <song> → download music
➤ -tempestvoice <text> → deep voice TTS
➤ -animevn <text> → anime voice TTS
➤ !info @user / -myid → user info / my ID
➤ /copy ➤ /normal
╰────────────────────╯

╭─〔 ⚡ 𝗨𝗹𝘁𝗿𝗮 𝗙𝗮𝘀𝘁 & 𝗕𝗼𝘁𝘀 〕─╮
➤ -plus → ULTRA FAST MODE (all delays 100ms)
➤ -splus → restore normal speeds
➤ -addbot <token> → add & start new bot
➤ -ar → 10-bot auto react (10 unique emojis)
➤ -sar → stop auto react
╰────────────────────╯

╭─〔 🖼️ 𝗕𝗮𝗻𝗻𝗲𝗿 〕─╮
➤ /banner (reply photo) → set banner
➤ /rembanner → remove banner
╰────────────────────╯

╭─〔 🤖 𝗔𝗱𝗱 𝗕𝗼𝘁𝘀 〕─╮
➤ /addbots <count> → add bots to group
╰────────────────────╯

╭─〔 🤖 𝗕𝗼𝘁 𝗠𝗮𝗻𝗮𝗴𝗲𝗺𝗲𝗻𝘁 〕─╮
➤ !o  → restart bot
➤ !dall  → stop all active tasks
➤ !on  → confirm bot online
➤ !uptime  → how long bot running
╰────────────────────╯

⚠️ /kick /purge /addbots need bot admin rights
💾 All data auto-saved"""
    if menu_banner_file_id:
        await update.message.reply_photo(photo=menu_banner_file_id, caption=caption)
    else:
        await update.message.reply_text(caption)


# ──── ADMIN COMMANDS ────

async def cmd_addadmin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update, owner_only=True):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ\n👉 𝐑ᴇᴘʟʏ / ID")
        return
    added, already = [], []
    for uid in targets:
        if uid == OWNER_ID:
            continue
        if uid in admins:
            already.append(str(uid))
        else:
            admins.add(uid)
            added.append(str(uid))
    save_admins()
    parts = []
    if added:
        parts.append(f"✅ 𝐀ᴅᴍɪɴ 𝐀ᴅᴅᴇᴅ → `{', '.join(added)}`")
    if already:
        parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ 𝐀ᴅᴍɪɴ → `{', '.join(already)}`")
    await update.message.reply_text("\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇs")


async def cmd_deladmin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update, owner_only=True):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ")
        return
    removed, not_found = [], []
    for uid in targets:
        if uid == MAIN_SUDO_ID:
            await update.message.reply_text(
                "╔══════════════════════╗\n"
                "║  𝘽𝘼𝘼𝙋 𝙆𝙊 𝙃𝘼𝙏𝙔𝙀𝙂𝘼  ║\n"
                "║    𝙎𝙐𝘿𝙊 𝙎𝙀 👑🔱    ║\n"
                "╚══════════════════════╝"
            )
            continue
        if uid in admins:
            admins.discard(uid)
            removed.append(str(uid))
        else:
            not_found.append(str(uid))
    save_admins()
    parts = []
    if removed:
        parts.append(f"🗑️ 𝐑ᴇᴍᴏᴠᴇᴅ → `{', '.join(removed)}`")
    if not_found:
        parts.append(f"⚠️ 𝐍ᴏᴛ 𝐀ᴅᴍɪɴ → `{', '.join(not_found)}`")
    await update.message.reply_text("\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")


async def cmd_admins(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    admin_list = "\n".join(f"👤 `{a}`" for a in sorted(admins)) if admins else "⚠️ 𝐍ᴏ 𝐄xᴛʀᴀ 𝐀ᴅᴍɪɴs"
    txt = (
        "👑 𝐀ᴅᴍɪɴ 𝐋ɪsᴛ\n━━━━━━━━━━━━━━━\n"
        f"👑 𝐎ᴡɴᴇʀ → `{OWNER_ID}`\n\n"
        f"{admin_list}\n\n"
        f"📊 𝐓ᴏᴛᴀʟ → `{len(admins)}`"
    )
    await update.message.reply_text(txt)


# ──── WARN SYSTEM ────

async def cmd_warn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    if not update.message.reply_to_message or not update.message.reply_to_message.from_user:
        await update.message.reply_text("❌ 𝐑ᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇssᴀɢᴇ ᴛᴏ ᴡᴀʀɴ")
        return
    chat = str(update.effective_chat.id)
    uid = str(update.message.reply_to_message.from_user.id)
    user = update.message.reply_to_message.from_user
    if chat not in warns:
        warns[chat] = {}
    warns[chat][uid] = warns[chat].get(uid, 0) + 1
    count = warns[chat][uid]
    save_warns()
    name = user.first_name or "User"
    uname = f"@{user.username}" if user.username else f"`{uid}`"
    msg = (
        "⚠️ 𝐖𝐚𝐫𝐧\n━━━━━━━━━━━━━━━\n"
        f"👤 {name} ({uname})\n"
        f"🔢 𝐖𝐚𝐫𝐧s → `{count}/3`"
    )
    if count >= 3:
        msg += "\n🔨 𝐀𝐮𝐭𝐨-𝐊𝐢𝐜𝐤 𝐓𝐫𝐢𝐠𝐠𝐞𝐫𝐞𝐝!"
        try:
            await context.bot.ban_chat_member(update.effective_chat.id, int(uid))
            await asyncio.sleep(0.3)
            await context.bot.unban_chat_member(update.effective_chat.id, int(uid))
            warns[chat][uid] = 0
            save_warns()
        except Exception as e:
            msg += f"\n❌ 𝐊ɪᴄᴋ 𝐅ᴀɪʟ → `{str(e)[:30]}`"
    await update.message.reply_text(msg)


async def cmd_unwarn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    if not update.message.reply_to_message or not update.message.reply_to_message.from_user:
        await update.message.reply_text("❌ 𝐑ᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇssᴀɢᴇ")
        return
    chat = str(update.effective_chat.id)
    uid = str(update.message.reply_to_message.from_user.id)
    user = update.message.reply_to_message.from_user
    if chat not in warns or uid not in warns[chat] or warns[chat][uid] == 0:
        await update.message.reply_text("⚠️ 𝐍ᴏ 𝐖𝐚𝐫𝐧s")
        return
    warns[chat][uid] = max(0, warns[chat][uid] - 1)
    save_warns()
    name = user.first_name or "User"
    await update.message.reply_text(
        f"✅ 𝐖𝐚𝐫𝐧 𝐑𝐞𝐦𝐨𝐯𝐞𝐝\n━━━━━━━━━━━━━━━\n"
        f"👤 {name}\n🔢 𝐖𝐚𝐫𝐧s → `{warns[chat][uid]}/3`"
    )


async def cmd_warnlist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    chat = str(update.effective_chat.id)
    if chat not in warns or not warns[chat]:
        await update.message.reply_text("📭 𝐍ᴏ 𝐖𝐚𝐫𝐧s ɪɴ ᴛʜɪs ᴄʜᴀᴛ")
        return
    text = "⚠️ 𝐖𝐚𝐫𝐧 𝐋ɪsᴛ\n━━━━━━━━━━━━━━━\n"
    for uid, count in warns[chat].items():
        if count > 0:
            text += f"👤 `{uid}` → `{count}/3`\n"
    await update.message.reply_text(text)


# ──── BASIC COMMANDS ────

async def cmd_ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    t0 = time.perf_counter()
    msg = await update.message.reply_text("🏓 𝐏ɪɴɢ...")
    ms = round((time.perf_counter() - t0) * 1000)
    await msg.edit_text(f"🏓 𝐏ᴏɴɢ → `{ms} ms`")


async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    uptime = int(time.time() - START_TIME)
    h, r = divmod(uptime, 3600)
    m, s = divmod(r, 60)
    active_tasks = (
        len(spray_tasks) + len(timespam_tasks) + len(timeslide_tasks) +
        len(sequentialnc_tasks) + len(pfp_tasks)
    )
    txt = (
        "✅ 𝐁ᴏᴛ 𝐒ᴛᴀᴛᴜs\n━━━━━━━━━━━━━━━\n"
        f"⏱️ 𝐔ᴘᴛɪᴍᴇ → `{h}h {m}m {s}s`\n"
        f"👑 𝐀ᴅᴍɪɴs → `{len(admins)}`\n"
        f"⚙️ 𝐀ᴄᴛɪᴠᴇ 𝐓ᴀsᴋs → `{active_tasks}`\n"
        f"🔇 𝐌ᴜᴛᴇᴅ → `{len(muted_users)}`\n"
        f"🌍 𝐆ᴍᴜᴛᴇᴅ → `{len(global_muted)}`"
    )
    await update.message.reply_text(txt)


async def cmd_flip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    result = random.choice(["🪙 𝐇ᴇᴀᴅs", "🪙 𝐓ᴀɪʟs"])
    await update.message.reply_text(f"🎲 𝐂ᴏɪɴ 𝐅ʟɪᴘ\n━━━━━━━━━━━━━━━\n👉 {result}")


async def cmd_dice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    await update.message.reply_text(
        f"🎲 𝐃ɪᴄᴇ 𝐑ᴏʟʟ\n━━━━━━━━━━━━━━━\n👉 𝐑ᴇsᴜʟᴛ → `{random.randint(1, 6)}`"
    )


# ──── RAID COMMANDS ────

async def cmd_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ")
        return
    added, already = [], []
    for uid in targets:
        if uid in reply_users:
            already.append(str(uid))
        else:
            reply_users.add(uid)
            added.append(str(uid))
    parts = []
    if added:
        parts.append(f"🔥 𝐑ᴇᴘʟʏ 𝐑ᴀɪᴅ 𝐎ɴ → `{', '.join(added)}`")
    if already:
        parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ → `{', '.join(already)}`")
    await update.message.reply_text("\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")


async def cmd_sreply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if targets:
        stopped = [str(uid) for uid in targets if uid in reply_users]
        for uid in targets:
            reply_users.discard(uid)
        await update.message.reply_text(f"🛑 𝐑ᴇᴘʟʏ 𝐎ғғ → `{', '.join(stopped)}`" if stopped else "⚠️ 𝐍ᴏᴛ 𝐀ᴄᴛɪᴠᴇ")
    else:
        reply_users.clear()
        await update.message.reply_text("🛑 𝐑ᴇᴘʟʏ 𝐎ғғ → 𝐀ʟʟ 𝐔sᴇʀs")


async def cmd_rr(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ")
        return
    added, already = [], []
    for uid in targets:
        if uid in rr_users:
            already.append(str(uid))
        else:
            rr_users.add(uid)
            added.append(str(uid))
    parts = []
    if added:
        parts.append(f"⚡ 𝐑𝐑 𝐎ɴ → `{', '.join(added)}`")
    if already:
        parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ → `{', '.join(already)}`")
    await update.message.reply_text("\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")


async def cmd_srr(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if targets:
        stopped = [str(uid) for uid in targets if uid in rr_users]
        for uid in targets:
            rr_users.discard(uid)
        await update.message.reply_text(f"🛑 𝐑𝐑 𝐎ғғ → `{', '.join(stopped)}`" if stopped else "⚠️ 𝐍ᴏᴛ 𝐀ᴄᴛɪᴠᴇ")
    else:
        rr_users.clear()
        await update.message.reply_text("🛑 𝐑𝐑 𝐎ғғ → 𝐀ʟʟ 𝐔sᴇʀs")


async def cmd_flag(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ")
        return
    added, already = [], []
    for uid in targets:
        if uid in flag_users:
            already.append(str(uid))
        else:
            flag_users.add(uid)
            added.append(str(uid))
    parts = []
    if added:
        parts.append(f"🌊 𝐅ʟᴀɢ 𝐎ɴ → `{', '.join(added)}`")
    if already:
        parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ → `{', '.join(already)}`")
    await update.message.reply_text("\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")


async def cmd_sflag(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if targets:
        stopped = [str(uid) for uid in targets if uid in flag_users]
        for uid in targets:
            flag_users.discard(uid)
        await update.message.reply_text(f"🛑 𝐅ʟᴀɢ 𝐎ғғ → `{', '.join(stopped)}`" if stopped else "⚠️ 𝐍ᴏᴛ 𝐀ᴄᴛɪᴠᴇ")
    else:
        flag_users.clear()
        await update.message.reply_text("🛑 𝐅ʟᴀɢ 𝐎ғғ → 𝐀ʟʟ 𝐔sᴇʀs")


async def cmd_hrr(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ")
        return
    added, already = [], []
    for uid in targets:
        if uid in hrr_users:
            already.append(str(uid))
        else:
            hrr_users.add(uid)
            added.append(str(uid))
    parts = []
    if added:
        parts.append(f"💜 𝐇ᴇᴀʀᴛ 𝐑ᴀɪᴅ → `{', '.join(added)}`")
    if already:
        parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ → `{', '.join(already)}`")
    await update.message.reply_text("\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")


async def cmd_shrr(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if targets:
        stopped = [str(uid) for uid in targets if uid in hrr_users]
        for uid in targets:
            hrr_users.discard(uid)
        await update.message.reply_text(f"🛑 𝐇ᴇᴀʀᴛ 𝐎ғғ → `{', '.join(stopped)}`" if stopped else "⚠️ 𝐍ᴏᴛ 𝐀ᴄᴛɪᴠᴇ")
    else:
        hrr_users.clear()
        await update.message.reply_text("🛑 𝐇ᴇᴀʀᴛ 𝐎ғғ → 𝐀ʟʟ 𝐔sᴇʀs")


async def cmd_replygod(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ")
        return
    added, already = [], []
    for uid in targets:
        if uid in replygod_users:
            already.append(str(uid))
        else:
            replygod_users.add(uid)
            added.append(str(uid))
    parts = []
    if added:
        parts.append(f"💥 𝐑𝐆 𝐎ɴ → `{', '.join(added)}`")
    if already:
        parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ → `{', '.join(already)}`")
    await update.message.reply_text("\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")


async def cmd_sgod(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if targets:
        stopped = [str(uid) for uid in targets if uid in replygod_users]
        for uid in targets:
            replygod_users.discard(uid)
        await update.message.reply_text(f"🛑 𝐑𝐆 𝐎ғғ → `{', '.join(stopped)}`" if stopped else "⚠️ 𝐍ᴏᴛ 𝐀ᴄᴛɪᴠᴇ")
    else:
        replygod_users.clear()
        await update.message.reply_text("🛑 𝐑𝐆 𝐎ғғ → 𝐀ʟʟ 𝐔sᴇʀs")


async def cmd_replyyabhi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    if not context.args or len(context.args) < 2:
        await update.message.reply_text("❌ /replyyabhi <text> <count>")
        return
    try:
        count = int(context.args[-1])
        text_val = " ".join(context.args[:-1])
    except ValueError:
        await update.message.reply_text("❌ 𝐂ᴏᴜɴᴛ 𝐌ᴜsᴛ 𝐁ᴇ 𝐍ᴜᴍʙᴇʀ")
        return
    count = max(1, min(count, 100))
    targets = await get_targets(update, context, "")
    if not targets:
        await update.message.reply_text("❌ 𝐑ᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇssᴀɢᴇ")
        return
    added = []
    for uid in targets:
        replyabhi_users[uid] = {"text": text_val, "count": count}
        added.append(str(uid))
    await update.message.reply_text(f"☄️ 𝐑𝐘 → `{', '.join(added)}` × `{count}`")


async def cmd_sabhi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if targets:
        stopped = [str(uid) for uid in targets if uid in replyabhi_users]
        for uid in targets:
            replyabhi_users.pop(uid, None)
        await update.message.reply_text(f"🛑 𝐑𝐘 𝐎ғғ → `{', '.join(stopped)}`" if stopped else "⚠️ 𝐍ᴏᴛ 𝐀ᴄᴛɪᴠᴇ")
    else:
        replyabhi_users.clear()
        await update.message.reply_text("🛑 𝐑𝐘 𝐎ғғ → 𝐀ʟʟ 𝐔sᴇʀs")


# ──── SPRAY ────

async def cmd_spray(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ /spray <text>")
        return
    chat = update.effective_chat.id
    if chat in spray_tasks and not spray_tasks[chat].done():
        await update.message.reply_text("⚠️ 𝐒ᴘʀᴀʏ 𝐀ʟʀᴇᴀᴅʏ 𝐀ᴄᴛɪᴠᴇ")
        return

    async def spray_loop():
        try:
            while chat in spray_tasks:
                try:
                    await context.bot.send_message(chat, arg)
                except TelegramError:
                    break
                await asyncio.sleep(delay_spray / 1000)
        except asyncio.CancelledError:
            pass
        finally:
            spray_tasks.pop(chat, None)

    spray_tasks[chat] = asyncio.create_task(spray_loop())
    await update.message.reply_text(
        f"💣 𝐒ᴘʀᴀʏ 𝐒ᴛᴀʀᴛᴇᴅ\n━━━━━━━━━━━━━━━\n📢 `{arg[:40]}`"
    )


async def cmd_dspray(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    chat = update.effective_chat.id
    if chat not in spray_tasks:
        await update.message.reply_text("⚠️ 𝐍ᴏ 𝐀ᴄᴛɪᴠᴇ 𝐒ᴘʀᴀʏ")
        return
    cancel_task(spray_tasks.pop(chat, None))
    await update.message.reply_text("🛑 𝐒ᴘʀᴀʏ 𝐒ᴛᴏᴘᴘᴇᴅ")


async def cmd_timespam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    if not context.args or not context.args[0].replace(".", "", 1).isdigit():
        await update.message.reply_text("❌ /timespam <seconds> <text>")
        return
    try:
        interval = float(context.args[0])
        text = " ".join(context.args[1:]) if len(context.args) > 1 else ""
    except ValueError:
        await update.message.reply_text("❌ 𝐈ɴᴠᴀʟɪᴅ ɪɴᴛᴇʀᴠᴀʟ")
        return
    if not text:
        await update.message.reply_text("❌ /timespam <seconds> <text>")
        return
    chat = update.effective_chat.id
    if chat in timespam_tasks and not timespam_tasks[chat].done():
        await update.message.reply_text("⚠️ 𝐓ɪᴍᴇsᴘᴀᴍ 𝐀ʟʀᴇᴀᴅʏ 𝐀ᴄᴛɪᴠᴇ")
        return

    async def timespam_loop():
        try:
            while chat in timespam_tasks:
                try:
                    await context.bot.send_message(chat, text)
                except TelegramError:
                    break
                await asyncio.sleep(max(0.5, interval))
        except asyncio.CancelledError:
            pass
        finally:
            timespam_tasks.pop(chat, None)

    timespam_tasks[chat] = asyncio.create_task(timespam_loop())
    await update.message.reply_text(
        f"⏱️ 𝐓ɪᴍᴇsᴘᴀᴍ 𝐒ᴛᴀʀᴛᴇᴅ\n━━━━━━━━━━━━━━━\n🕐 𝐈ɴᴛᴇʀᴠᴀʟ → `{interval}s`\n📢 `{text[:40]}`"
    )


async def cmd_stimespam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    chat = update.effective_chat.id
    if chat not in timespam_tasks:
        await update.message.reply_text("⚠️ 𝐍ᴏ 𝐀ᴄᴛɪᴠᴇ 𝐓ɪᴍᴇsᴘᴀᴍ")
        return
    cancel_task(timespam_tasks.pop(chat, None))
    await update.message.reply_text("🛑 𝐓ɪᴍᴇsᴘᴀᴍ 𝐒ᴛᴏᴘᴘᴇᴅ")


async def cmd_timeslide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    if not context.args or not context.args[0].replace(".", "", 1).isdigit():
        await update.message.reply_text("❌ /timeslide <seconds> <text>")
        return
    try:
        interval = float(context.args[0])
        text = " ".join(context.args[1:]) if len(context.args) > 1 else ""
    except ValueError:
        await update.message.reply_text("❌ 𝐈ɴᴠᴀʟɪᴅ ɪɴᴛᴇʀᴠᴀʟ")
        return
    if not text:
        await update.message.reply_text("❌ /timeslide <seconds> <text>")
        return
    chat = update.effective_chat.id
    if chat in timeslide_tasks and not timeslide_tasks[chat].done():
        await update.message.reply_text("⚠️ 𝐓ɪᴍᴇsʟɪᴅᴇ 𝐀ʟʀᴇᴀᴅʏ 𝐀ᴄᴛɪᴠᴇ")
        return

    async def timeslide_loop():
        frames = ["▰▱▱▱▱", "▰▰▱▱▱", "▰▰▰▱▱", "▰▰▰▰▱", "▰▰▰▰▰",
                  "▱▰▰▰▰", "▱▱▰▰▰", "▱▱▱▰▰", "▱▱▱▱▰", "▱▱▱▱▱"]
        i = 0
        try:
            while chat in timeslide_tasks:
                frame = frames[i % len(frames)]
                i += 1
                try:
                    await context.bot.send_message(chat, f"{frame} {text}")
                except TelegramError:
                    break
                await asyncio.sleep(max(0.5, interval))
        except asyncio.CancelledError:
            pass
        finally:
            timeslide_tasks.pop(chat, None)

    timeslide_tasks[chat] = asyncio.create_task(timeslide_loop())
    await update.message.reply_text(
        f"🎞️ 𝐓ɪᴍᴇsʟɪᴅᴇ 𝐒ᴛᴀʀᴛᴇᴅ\n━━━━━━━━━━━━━━━\n🕐 `{interval}s` | `{text[:40]}`"
    )


async def cmd_stimeslide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    chat = update.effective_chat.id
    if chat not in timeslide_tasks:
        await update.message.reply_text("⚠️ 𝐍ᴏ 𝐀ᴄᴛɪᴠᴇ 𝐓ɪᴍᴇsʟɪᴅᴇ")
        return
    cancel_task(timeslide_tasks.pop(chat, None))
    await update.message.reply_text("🛑 𝐓ɪᴍᴇsʟɪᴅᴇ 𝐒ᴛᴏᴘᴘᴇᴅ")


# ──── MUTE COMMANDS ────

async def cmd_mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐍ᴏ 𝐓ᴀʀɢᴇᴛ")
        return
    added, already = [], []
    for uid in targets:
        if uid in muted_users:
            already.append(str(uid))
        else:
            muted_users.add(uid)
            added.append(str(uid))
    parts = []
    if added:
        parts.append(f"🔇 𝐌ᴜᴛᴇ → `{', '.join(added)}`")
    if already:
        parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ 𝐌ᴜᴛᴇᴅ → `{', '.join(already)}`")
    await update.message.reply_text("\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")


async def cmd_unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐍ᴏ 𝐓ᴀʀɢᴇᴛ")
        return
    removed, not_muted = [], []
    for uid in targets:
        if uid in muted_users:
            muted_users.discard(uid)
            removed.append(str(uid))
        else:
            not_muted.append(str(uid))
    parts = []
    if removed:
        parts.append(f"🗣️ 𝐔ɴᴍᴜᴛᴇ → `{', '.join(removed)}`")
    if not_muted:
        parts.append(f"⚠️ 𝐍ᴏᴛ 𝐌ᴜᴛᴇᴅ → `{', '.join(not_muted)}`")
    await update.message.reply_text("\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")


async def cmd_gmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐍ᴏ 𝐓ᴀʀɢᴇᴛ")
        return
    added, already = [], []
    for uid in targets:
        if uid in global_muted:
            already.append(str(uid))
        else:
            global_muted.add(uid)
            added.append(str(uid))
    parts = []
    if added:
        parts.append(f"🔕 𝐆ᴍᴜᴛᴇ → `{', '.join(added)}`")
    if already:
        parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ → `{', '.join(already)}`")
    await update.message.reply_text("\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")


async def cmd_gunmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐍ᴏ 𝐓ᴀʀɢᴇᴛ")
        return
    removed, not_found = [], []
    for uid in targets:
        if uid in global_muted:
            global_muted.discard(uid)
            removed.append(str(uid))
        else:
            not_found.append(str(uid))
    parts = []
    if removed:
        parts.append(f"🔔 𝐆ᴜɴᴍᴜᴛᴇ → `{', '.join(removed)}`")
    if not_found:
        parts.append(f"⚠️ 𝐍ᴏᴛ 𝐆ᴍᴜᴛᴇᴅ → `{', '.join(not_found)}`")
    await update.message.reply_text("\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")


async def cmd_mutelist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    text = "📋 𝐌ᴜᴛᴇ & 𝐋ᴏᴄᴋ 𝐏ᴀɴᴇʟ\n━━━━━━━━━━━━━━━\n"
    text += "\n🔇 𝐋ᴏᴄᴀʟ 𝐌ᴜᴛᴇᴅ\n"
    text += ("".join(f"• `{uid}`\n" for uid in muted_users) or "• None\n")
    text += "\n🌍 𝐆ʟᴏʙᴀʟ 𝐌ᴜᴛᴇᴅ\n"
    text += ("".join(f"• `{uid}`\n" for uid in global_muted) or "• None\n")
    text += "\n🔒 𝐋ᴏᴄᴋᴇᴅ 𝐆ʀᴏᴜᴘs\n"
    text += ("".join(f"• `{gid}`\n" for gid in group_locks) or "• None\n")
    await update.message.reply_text(text)


# ──── LOCK / UNLOCK ────

async def cmd_lock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    chat = update.effective_chat.id
    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ 𝐆ʀᴏᴜᴘ 𝐎ɴʟʏ")
        return
    try:
        await context.bot.set_chat_permissions(
            chat, ChatPermissions(
                can_send_messages=False,
                can_send_media_messages=False,
                can_send_other_messages=False,
                can_add_web_page_previews=False,
            )
        )
        group_locks.add(chat)
        await update.message.reply_text("🔒 𝐆ʀᴏᴜᴘ 𝐋ᴏᴄᴋᴇᴅ\n━━━━━━━━━━━━━━━\n🚫 𝐌ᴇssᴀɢɪɴɢ 𝐁ʟᴏᴄᴋᴇᴅ")
    except TelegramError as e:
        await update.message.reply_text(f"❌ 𝐋ᴏᴄᴋ 𝐅ᴀɪʟ → `{str(e)[:60]}`")


async def cmd_unlock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    chat = update.effective_chat.id
    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ 𝐆ʀᴏᴜᴘ 𝐎ɴʟʏ")
        return
    try:
        await context.bot.set_chat_permissions(
            chat, ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True,
            )
        )
        group_locks.discard(chat)
        await update.message.reply_text("🔓 𝐆ʀᴏᴜᴘ 𝐔ɴʟᴏᴄᴋᴇᴅ\n━━━━━━━━━━━━━━━\n✅ 𝐌ᴇssᴀɢɪɴɢ 𝐑ᴇsᴛᴏʀᴇᴅ")
    except TelegramError as e:
        await update.message.reply_text(f"❌ 𝐔ɴʟᴏᴄᴋ 𝐅ᴀɪʟ → `{str(e)[:60]}`")


# ──── PURGE ────

async def cmd_purge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    chat = update.effective_chat.id
    msg_id = update.message.message_id
    arg = (context.args[0].lower() if context.args else "").strip()

    # ── Mode 1: /purge all ──────────────────────────────────────
    if arg == "all":
        status = await context.bot.send_message(chat, "🧹 𝐏ᴜʀɢɪɴɢ 𝐀𝐥𝐥 𝐌𝐞𝐬𝐬𝐚𝐠𝐞𝐬...")
        deleted = 0
        # Try deleting up to 5000 messages going backward from current msg id
        for chunk_start in range(0, 5000, 100):
            start_id = msg_id - chunk_start - 100
            if start_id < 1:
                start_id = 1
            end_id = msg_id - chunk_start
            if end_id < 1:
                break
            chunk = list(range(start_id, end_id + 1))
            try:
                await context.bot.delete_messages(chat, chunk)
                deleted += len(chunk)
            except Exception:
                for mid in chunk:
                    try:
                        await context.bot.delete_message(chat, mid)
                        deleted += 1
                    except Exception:
                        pass
            await asyncio.sleep(0.05)
        try:
            await status.delete()
        except Exception:
            pass
        note = await context.bot.send_message(
            chat,
            f"🧹 𝐏ᴜʀɢᴇ 𝐀𝐥𝐥 𝐃ᴏɴᴇ\n━━━━━━━━━━━━━━━\n🗑️ ~`{deleted}` 𝐦𝐬𝐠𝐬 𝐜𝐥𝐞𝐚𝐫𝐞𝐝"
        )
        await asyncio.sleep(3)
        try:
            await note.delete()
        except Exception:
            pass

    # ── Mode 2: /purge (reply) — delete from replied msg to here ─
    elif update.message.reply_to_message:
        from_id = update.message.reply_to_message.message_id
        ids_to_del = list(range(from_id, msg_id + 1))
        deleted = 0
        for chunk_start in range(0, len(ids_to_del), 100):
            chunk = ids_to_del[chunk_start:chunk_start + 100]
            try:
                await context.bot.delete_messages(chat, chunk)
                deleted += len(chunk)
            except Exception:
                for mid in chunk:
                    try:
                        await context.bot.delete_message(chat, mid)
                        deleted += 1
                    except Exception:
                        pass
        note = await context.bot.send_message(
            chat,
            f"🧹 𝐏ᴜʀɢᴇ 𝐃ᴏɴᴇ\n━━━━━━━━━━━━━━━\n🗑️ ~`{deleted}` 𝐦𝐬𝐠𝐬 𝐜𝐥𝐞𝐚𝐫𝐞𝐝"
        )
        await asyncio.sleep(3)
        try:
            await note.delete()
        except Exception:
            pass

    # ── Mode 3: /purge <count> ───────────────────────────────────
    elif arg.isdigit():
        count = min(int(arg), 1000)
        ids_to_del = list(range(msg_id - count, msg_id + 1))
        deleted = 0
        for chunk_start in range(0, len(ids_to_del), 100):
            chunk = ids_to_del[chunk_start:chunk_start + 100]
            try:
                await context.bot.delete_messages(chat, chunk)
                deleted += len(chunk)
            except Exception:
                for mid in chunk:
                    try:
                        await context.bot.delete_message(chat, mid)
                        deleted += 1
                    except Exception:
                        pass
        note = await context.bot.send_message(
            chat,
            f"🧹 𝐏ᴜʀɢᴇ 𝐃ᴏɴᴇ\n━━━━━━━━━━━━━━━\n🗑️ ~`{deleted}` 𝐦𝐬𝐠𝐬 𝐜𝐥𝐞𝐚𝐫𝐞𝐝"
        )
        await asyncio.sleep(3)
        try:
            await note.delete()
        except Exception:
            pass

    else:
        await update.message.reply_text(
            "❌ 𝐔𝐬𝐚𝐠𝐞:\n"
            "➤ `/purge all` — 𝐰𝐢𝐩𝐞 𝐞𝐯𝐞𝐫𝐲𝐭𝐡𝐢𝐧𝐠\n"
            "➤ `/purge <count>` — 𝐝𝐞𝐥𝐞𝐭𝐞 𝐥𝐚𝐬𝐭 𝐍 𝐦𝐬𝐠𝐬\n"
            "➤ 𝐑𝐞𝐩𝐥𝐲 𝐭𝐨 𝐚 𝐦𝐬𝐠 + `/purge` — 𝐝𝐞𝐥𝐞𝐭𝐞 𝐟𝐫𝐨𝐦 𝐭𝐡𝐞𝐫𝐞 𝐭𝐨 𝐡𝐞𝐫𝐞"
        )


# ──── BAN / UNBAN ────

async def cmd_ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐑ᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ ᴏʀ ɢɪᴠᴇ 𝐈𝐃")
        return
    chat = update.effective_chat.id
    banned, failed = [], []
    for uid in targets:
        if is_admin(uid):
            await update.message.reply_text("⚠️ 𝐂ᴀɴɴᴏᴛ 𝐁ᴀɴ 𝐀ɴ 𝐀ᴅᴍɪɴ")
            continue
        global_banned.add(uid)
        save_gbans()
        try:
            await context.bot.ban_chat_member(chat, uid)
            banned.append(str(uid))
        except TelegramError as e:
            banned.append(str(uid))
            failed.append(f"`{uid}` (𝐆𝐁𝐚𝐧 ✅ | 𝐋𝐨𝐜𝐚𝐥 ❌ `{str(e)[:25]}`)")
    parts = []
    if banned:
        parts.append(
            "🔨 𝐆𝐋𝐎𝐁𝐀𝐋 𝐁𝐀𝐍\n━━━━━━━━━━━━━━━\n"
            + "\n".join(f"🚫 `{u}`" for u in banned if u not in [f.split('`')[1] for f in failed])
        )
    if failed:
        parts.append("⚠️ 𝐋𝐨𝐜𝐚𝐥 𝐁𝐚𝐧 𝐅𝐚𝐢𝐥\n" + "\n".join(failed))
    if parts:
        await update.message.reply_text("\n\n".join(parts))


async def cmd_unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐑ᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ ᴏʀ ɢɪᴠᴇ 𝐈𝐃")
        return
    chat = update.effective_chat.id
    unbanned, not_found = [], []
    for uid in targets:
        if uid in global_banned:
            global_banned.discard(uid)
            save_gbans()
            unbanned.append(str(uid))
            try:
                await context.bot.unban_chat_member(chat, uid, only_if_banned=True)
            except Exception:
                pass
        else:
            not_found.append(str(uid))
    parts = []
    if unbanned:
        parts.append(
            "✅ 𝐆𝐋𝐎𝐁𝐀𝐋 𝐔𝐍𝐁𝐀𝐍\n━━━━━━━━━━━━━━━\n"
            + "\n".join(f"🔓 `{u}`" for u in unbanned)
        )
    if not_found:
        parts.append(f"⚠️ 𝐍ᴏᴛ 𝐁𝐚𝐧𝐧𝐞𝐝 → `{', '.join(not_found)}`")
    await update.message.reply_text("\n\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")


async def cmd_banlist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    if not global_banned:
        await update.message.reply_text("📭 𝐍ᴏ 𝐆𝐥𝐨𝐛𝐚𝐥 𝐁𝐚𝐧𝐬")
        return
    text = "🚫 𝐆𝐋𝐎𝐁𝐀𝐋 𝐁𝐀𝐍 𝐋𝐈𝐒𝐓\n━━━━━━━━━━━━━━━\n"
    text += "\n".join(f"🔴 `{uid}`" for uid in sorted(global_banned))
    text += f"\n\n📊 𝐓𝐨𝐭𝐚𝐥 → `{len(global_banned)}`"
    await update.message.reply_text(text)


# ──── GKICK ────

async def cmd_gkick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐑ᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ ᴏʀ ɢɪᴠᴇ 𝐈𝐃")
        return
    chat = update.effective_chat.id
    kicked, failed = [], []
    for uid in targets:
        if is_admin(uid):
            await update.message.reply_text("⚠️ 𝐂ᴀɴɴᴏᴛ 𝐊𝐢𝐜𝐤 𝐀ɴ 𝐀ᴅᴍɪɴ")
            continue
        try:
            await context.bot.ban_chat_member(chat, uid)
            await context.bot.unban_chat_member(chat, uid, only_if_banned=True)
            kicked.append(str(uid))
        except TelegramError as e:
            failed.append(f"`{uid}` (`{str(e)[:30]}`)")
    parts = []
    if kicked:
        parts.append(
            "👢 𝐒𝐈𝐋𝐄𝐍𝐓 𝐊𝐈𝐂𝐊\n━━━━━━━━━━━━━━━\n"
            + "\n".join(f"🚷 `{u}`" for u in kicked)
        )
    if failed:
        parts.append("⚠️ 𝐊𝐢𝐜𝐤 𝐅𝐚𝐢𝐥𝐞𝐝\n" + "\n".join(failed))
    if parts:
        await update.message.reply_text("\n\n".join(parts))


# ──── KICK ────

async def cmd_kick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    targets = await get_targets(update, context, arg)
    if not targets:
        await update.message.reply_text("❌ 𝐍ᴏ 𝐓ᴀʀɢᴇᴛ")
        return
    chat = update.effective_chat.id
    kicked, failed = [], []
    for uid in targets:
        try:
            await context.bot.ban_chat_member(chat, uid)
            await asyncio.sleep(0.3)
            await context.bot.unban_chat_member(chat, uid)
            kicked.append(str(uid))
        except TelegramError as e:
            failed.append(f"{uid}({str(e)[:20]})")
    parts = []
    if kicked:
        parts.append(f"👢 𝐊ɪᴄᴋᴇᴅ → `{', '.join(kicked)}`")
    if failed:
        parts.append(f"❌ 𝐅ᴀɪʟᴇᴅ → `{', '.join(failed)}`")
    await update.message.reply_text("\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")


# ──── AUTO REACT ────

async def cmd_ar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global auto_react_emoji
    if not await guard(update):
        return
    if not context.args:
        await update.message.reply_text("❌ /ar <emoji>")
        return
    auto_react_emoji = context.args[0].strip()
    await update.message.reply_text(f"✅ 𝐀ᴜᴛᴏ 𝐑ᴇᴀᴄᴛ → {auto_react_emoji}")


async def cmd_sar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global auto_react_emoji
    if not await guard(update):
        return
    if auto_react_emoji is None:
        await update.message.reply_text("⚠️ 𝐀𝐑 𝐍ᴏᴛ 𝐀ᴄᴛɪᴠᴇ")
        return
    auto_react_emoji = None
    await update.message.reply_text("🛑 𝐀ᴜᴛᴏ 𝐑ᴇᴀᴄᴛ 𝐃ɪsᴀʙʟᴇᴅ")


# ──── FASTGC ────

async def cmd_fastgc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ /fastgc set <template {emoji}> | /fastgc stop")
        return
    if arg.startswith("set "):
        template = arg[4:].strip()
        if "{emoji}" not in template:
            await update.message.reply_text("❌ 𝐔sᴇ `{emoji}` ɪɴ ᴛᴇᴍᴘʟᴀᴛᴇ")
            return
        FASTGC_STATE["active"] = True
        FASTGC_STATE["template"] = template
        task = FASTGC_STATE.get("task")
        if task and not task.done():
            task.cancel()
        FASTGC_STATE["task"] = asyncio.create_task(
            gc_fast_loop(context.bot, update.effective_chat.id)
        )
        await update.message.reply_text("⚡ 𝐅ᴀsᴛ𝐆𝐂 𝐒ᴛᴀʀᴛᴇᴅ")
    elif arg == "stop":
        FASTGC_STATE["active"] = False
        task = FASTGC_STATE.get("task")
        if task:
            task.cancel()
        FASTGC_STATE["task"] = None
        await update.message.reply_text("🛑 𝐅ᴀsᴛ𝐆𝐂 𝐒ᴛᴏᴘᴘᴇᴅ")
    else:
        await update.message.reply_text("❌ /fastgc set <template {emoji}>")


# ──── SPECIAL NC ────

async def cmd_specialnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    msg = update.message
    args = list(context.args or [])
    target_uids: list[int] = []
    name_parts: list[str] = []

    # Parse args: numeric tokens → user IDs, rest → nickname
    for a in args:
        if a.lstrip("-").isdigit():
            target_uids.append(int(a))
        elif not a.startswith("@"):
            name_parts.append(a)

    # Secondary: reply (if no ID given via args)
    if msg.reply_to_message and msg.reply_to_message.from_user:
        uid = msg.reply_to_message.from_user.id
        if uid not in target_uids:
            target_uids.append(uid)

    # Tertiary: inline text_mention entities
    for ent in (msg.entities or []):
        if ent.type == "text_mention" and ent.user:
            if ent.user.id not in target_uids:
                target_uids.append(ent.user.id)

    if not target_uids:
        await msg.reply_text(
            "❌ Usage:\n"
            "/specialnc <user_id> <nickname>\n"
            "OR reply to the user: /specialnc <nickname>"
        )
        return

    if not name_parts:
        await msg.reply_text("❌ Provide a nickname: /specialnc <user_id> <nickname>")
        return

    nickname = " ".join(name_parts)
    chat_id = update.effective_chat.id

    for uid in target_uids:
        special_nc[uid] = {"nickname": nickname, "chat_id": chat_id}
        special_nc_index[uid] = 0

    targets_str = "\n".join(f"👤 `{uid}`" for uid in target_uids)
    await msg.reply_text(
        f"🎭 𝐒𝐩𝐞𝐜𝐢𝐚𝐥 𝐍𝐂 𝐒𝐞𝐭\n━━━━━━━━━━━━━━━\n"
        f"{targets_str}\n🏷️ {nickname}",
        parse_mode=ParseMode.MARKDOWN
    )


async def cmd_sspecialnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    msg = update.message
    args = list(context.args or [])
    target_uids: list[int] = []

    # Numeric args → user IDs
    for a in args:
        if a.lstrip("-").isdigit():
            target_uids.append(int(a))

    # Secondary: reply
    if msg.reply_to_message and msg.reply_to_message.from_user:
        uid = msg.reply_to_message.from_user.id
        if uid not in target_uids:
            target_uids.append(uid)

    # Tertiary: text_mention entities
    for ent in (msg.entities or []):
        if ent.type == "text_mention" and ent.user:
            if ent.user.id not in target_uids:
                target_uids.append(ent.user.id)

    if not target_uids:
        await msg.reply_text(
            "❌ Usage: /sspecialnc <user_id>\n"
            "OR reply to the user: /sspecialnc"
        )
        return

    removed = []
    for uid in target_uids:
        if uid in special_nc:
            special_nc.pop(uid, None)
            special_nc_index.pop(uid, None)
            removed.append(uid)

    if not removed:
        await msg.reply_text("⚠️ 𝐍ᴏ 𝐒𝐩𝐞𝐜𝐢𝐚𝐥 𝐍𝐂 𝐅𝐨𝐮𝐧𝐝 𝐅𝐨𝐫 𝐓𝐡𝐨𝐬𝐞 𝐔𝐬𝐞𝐫𝐬")
        return

    removed_str = "\n".join(f"`{uid}`" for uid in removed)
    await msg.reply_text(
        f"🛑 𝐒𝐩𝐞𝐜𝐢𝐚𝐥 𝐍𝐂 𝐑𝐞𝐦𝐨𝐯𝐞𝐝\n━━━━━━━━━━━━━━━\n{removed_str}",
        parse_mode=ParseMode.MARKDOWN
    )


# ──── CUSTOM FEATURES ────

async def cmd_adfeatures(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    text = update.message.text or ""
    parts = text.split(None, 1)
    if len(parts) < 2 or "|" not in parts[1]:
        await update.message.reply_text("❌ /adfeatures trigger | response")
        return
    trigger, response = parts[1].split("|", 1)
    trigger = trigger.strip().lower()
    response = response.strip()
    if not trigger or not response:
        await update.message.reply_text("❌ 𝐁ᴏᴛʜ ᴛʀɪɢɢᴇʀ ᴀɴᴅ ʀᴇsᴘᴏɴsᴇ ɴᴇᴇᴅᴇᴅ")
        return
    custom_features[trigger] = response
    save_features()
    await update.message.reply_text(
        f"✅ 𝐅ᴇᴀᴛᴜʀᴇ 𝐀ᴅᴅᴇᴅ\n━━━━━━━━━━━━━━━\n"
        f"🔑 `{trigger}`\n💬 `{response[:60]}`"
    )




async def cmd_features(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    if not custom_features:
        await update.message.reply_text("📭 𝐍ᴏ 𝐂ᴜsᴛᴏᴍ 𝐅ᴇᴀᴛᴜʀᴇs")
        return
    text = "✨ 𝐂ᴜsᴛᴏᴍ 𝐅ᴇᴀᴛᴜʀᴇs\n━━━━━━━━━━━━━━━\n"
    for t, r in custom_features.items():
        text += f"🔑 `{t}` → {r[:60]}\n"
    await update.message.reply_text(text)


# ──── NOTES ────

async def cmd_notesadd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ 𝐆ɪᴠᴇ 𝐍ᴏᴛᴇ 𝐓ᴇxᴛ")
        return
    nid = max(notes.keys(), default=0) + 1
    notes[nid] = arg[:4000]
    save_notes()
    await update.message.reply_text(f"📝 𝐍ᴏᴛᴇ 𝐒ᴀᴠᴇᴅ\n━━━━━━━━━━━━━━━\n🆔 `{nid}`")


async def cmd_noteslist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    if not notes:
        await update.message.reply_text("📭 𝐍ᴏ 𝐍ᴏᴛᴇs")
        return
    msg = "📝 𝐘ᴏᴜʀ 𝐍ᴏᴛᴇs\n━━━━━━━━━━━━━━━\n"
    for i, t in sorted(notes.items()):
        msg += f"🔹 `{i}` → {t[:80]}\n"
    await update.message.reply_text(msg)


async def cmd_notesdelete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("❌ 𝐆ɪᴠᴇ 𝐈𝐃")
        return
    nid = int(context.args[0])
    if nid not in notes:
        await update.message.reply_text("⚠️ 𝐍ᴏᴛᴇ 𝐍ᴏᴛ 𝐅ᴏᴜɴᴅ")
        return
    notes.pop(nid)
    save_notes()
    await update.message.reply_text(f"🗑️ 𝐍ᴏᴛᴇ 𝐃ᴇʟᴇᴛᴇᴅ → `{nid}`")


# ──── TTS ────

async def cmd_tts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ /tts <text>")
        return
    msg = await update.message.reply_text("⚡ 𝐆ᴇɴᴇʀᴀᴛɪɴɢ 𝐓𝐓𝐒...")
    fname = os.path.join(TEMP_PATH, f"tts_{int(time.time())}.mp3")
    try:
        gTTS(text=arg[:5000], lang="hi", slow=False).save(fname)
        await update.message.reply_voice(voice=open(fname, "rb"), caption="🎙️ 𝐓𝐓𝐒 𝐆ᴇɴ")
        await msg.delete()
    except Exception as e:
        await msg.edit_text(f"❌ 𝐓𝐓𝐒 𝐄ʀʀ → `{str(e)[:50]}`")
    finally:
        try:
            os.remove(fname)
        except Exception:
            pass


# ──── QRCODE ────

async def cmd_qrcode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ /qrcode <text>")
        return
    msg = await update.message.reply_text("⚡ 𝐆ᴇɴᴇʀᴀᴛɪɴɢ 𝐐𝐑...")
    fpath = os.path.join(TEMP_PATH, f"qr_{int(time.time())}.png")
    try:
        qrcode.make(arg[:3000]).save(fpath)
        await update.message.reply_photo(photo=open(fpath, "rb"), caption="🔳 𝐐𝐑 𝐂ᴏᴅᴇ")
        await msg.delete()
    except Exception as e:
        await msg.edit_text(f"❌ 𝐐𝐑 𝐄ʀʀ → `{str(e)[:50]}`")
    finally:
        try:
            os.remove(fpath)
        except Exception:
            pass


# ──── FANCY ────

async def cmd_fancy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ /fancy <text>")
        return
    t = arg[:150]
    styles = [
        f"★彡 {t} 彡★", f"『 {t} 』", f"✦ {t} ✦",
        f"☾ {t} ☽", f"➳ {t} ➳", f"⚡ {t} ⚡",
        f"❖ {t} ❖", f"♛ {t} ♛", f"✿ {t} ✿",
        f"꧁ {t} ꧂", f"░▒▓ {t} ▓▒░",
    ]
    result = "🎨 𝐅ᴀɴᴄʏ 𝐒ᴛʏʟᴇs\n━━━━━━━━━━━━━━━\n"
    result += "\n".join(styles[:8])
    await update.message.reply_text(result)


# ──── STYLE ────

async def cmd_style(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ /style <text>")
        return
    t = arg[:200]
    SCRIPT_MAP = str.maketrans(
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "𝒶𝒷𝒸𝒹𝑒𝒻𝑔𝒽𝒾𝒿𝓀𝓁𝓂𝓃𝑜𝓅𝓆𝓇𝓈𝓉𝓊𝓋𝓌𝓍𝓎𝓏𝒜𝐵𝒞𝒟𝐸𝐹𝒢𝐻𝐼𝒥𝒦𝐿𝑀𝒩𝒪𝒫𝒬𝑅𝒮𝒯𝒰𝒱𝒲𝒳𝒴𝒵"
    )
    fancy = t.translate(SCRIPT_MAP)
    BOLD_MAP = str.maketrans(
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "𝗮𝗯𝗰𝗱𝗲𝗳𝗴𝗵𝗶𝗷𝗸𝗹𝗺𝗻𝗼𝗽𝗾𝗿𝘀𝘁𝘂𝘃𝘄𝘅𝘆𝘇𝗔𝗕𝗖𝗗𝗘𝗙𝗚𝗛𝗜𝗝𝗞𝗟𝗠𝗡𝗢𝗣𝗤𝗥𝗦𝗧𝗨𝗩𝗪𝗫𝗬𝗭"
    )
    bold = t.translate(BOLD_MAP)
    ITALIC_MAP = str.maketrans(
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "𝘢𝘣𝘤𝘥𝘦𝘧𝘨𝘩𝘪𝘫𝘬𝘭𝘮𝘯𝘰𝘱𝘲𝘳𝘴𝘵𝘶𝘷𝘸𝘹𝘺𝘻𝘈𝘉𝘊𝘋𝘌𝘍𝘎𝘏𝘐𝘑𝘒𝘓𝘔𝘕𝘖𝘗𝘘𝘙𝘚𝘛𝘜𝘝𝘞𝘟𝘠𝘡"
    )
    italic = t.translate(ITALIC_MAP)
    MONO_MAP = str.maketrans(
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
        "𝚊𝚋𝚌𝚍𝚎𝚏𝚐𝚑𝚒𝚓𝚔𝚕𝚖𝚗𝚘𝚙𝚚𝚛𝚜𝚝𝚞𝚟𝚠𝚡𝚢𝚣𝙰𝙱𝙲𝙳𝙴𝙵𝙶𝙷𝙸𝙹𝙺𝙻𝙼𝙽𝙾𝙿𝚀𝚁𝚂𝚃𝚄𝚅𝚆𝚇𝚈𝚉𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿"
    )
    mono = t.translate(MONO_MAP)
    text = (
        "🎨 𝐓ᴇxᴛ 𝐒ᴛʏʟᴇ\n━━━━━━━━━━━━━━━\n"
        f"✒️ 𝐒𝐜𝐫𝐢𝐩𝐭 → {fancy}\n"
        f"🅱️ 𝐁𝐨𝐥𝐝 → {bold}\n"
        f"𝑰 𝐈𝐭𝐚𝐥𝐢𝐜 → {italic}\n"
        f"🖥️ 𝐌𝐨𝐧𝐨 → {mono}"
    )
    await update.message.reply_text(text)


# ──── EMOJI ────

async def cmd_emoji(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ /emoji <text>")
        return
    pool = [
        "🔥","❤️","✨","⚡","💥","🌟","💫","🎯",
        "💎","🦋","🌈","🧨","🎆","👑","🌸","🪄",
        "🌊","❄️","🍁","🌙","☀️","💣","🎵","🧿",
    ]
    emojis = "".join(random.choice(pool) for _ in range(8))
    await update.message.reply_text(
        f"😀 𝐄ᴍᴏᴊɪ 𝐒ᴛʏʟᴇ\n━━━━━━━━━━━━━━━\n{arg[:500]} {emojis}"
    )


# ──── COPY (Profile Viewer) ────

async def cmd_copy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    user = None
    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        user = update.message.reply_to_message.from_user
    elif context.args:
        try:
            arg = context.args[0]
            chat_obj = await context.bot.get_chat(
                int(arg) if arg.lstrip("-").isdigit() else arg
            )
            user = chat_obj
        except Exception:
            await update.message.reply_text("❌ 𝐔sᴇʀ 𝐍ᴏᴛ 𝐅ᴏᴜɴᴅ")
            return
    if not user:
        await update.message.reply_text("❌ 𝐑ᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ ᴏʀ ᴘʀᴏᴠɪᴅᴇ @username/ID")
        return
    msg = await update.message.reply_text("⚡ 𝐅ᴇᴛᴄʜɪɴɢ 𝐏ʀᴏғɪʟᴇ...")
    try:
        first = getattr(user, "first_name", "") or ""
        last = getattr(user, "last_name", "") or ""
        username = f"@{user.username}" if getattr(user, "username", None) else "𝐍ᴏ 𝐔sᴇʀ"
        bio = getattr(user, "bio", None) or "𝐍ᴏ 𝐁ɪᴏ"
        uid = user.id
        SCRIPT_MAP = str.maketrans(
            "abcdefghijklmnopqrstuvwxyz",
            "𝒶𝒷𝒸𝒹𝑒𝒻𝑔𝒽𝒾𝒿𝓀𝓁𝓂𝓃𝑜𝓅𝓆𝓇𝓈𝓉𝓊𝓋𝓌𝓍𝓎𝓏"
        )
        styled_name = (first + " " + last).strip().lower().translate(SCRIPT_MAP)
        text = (
            "✅ 𝐏ʀᴏғɪʟᴇ 𝐂ᴏᴘɪᴇᴅ\n━━━━━━━━━━━━━━━\n"
            f"📛 𝐍ᴀᴍᴇ → {first} {last}\n"
            f"✒️ 𝐒ᴛʏʟᴇᴅ → {styled_name}\n"
            f"🔗 𝐔sᴇʀ → {username}\n"
            f"🆔 𝐈𝐃 → `{uid}`\n"
            f"📝 𝐁ɪᴏ → {str(bio)[:150]}"
        )
        try:
            photos = await context.bot.get_user_profile_photos(uid, limit=1)
            if photos.photos:
                await update.message.reply_photo(
                    photo=photos.photos[0][-1].file_id,
                    caption=text
                )
                await msg.delete()
                return
        except Exception:
            pass
        await msg.edit_text(text)
    except Exception as e:
        await msg.edit_text(f"❌ 𝐂ᴏᴘʏ 𝐅ᴀɪʟ → `{str(e)[:50]}`")


# ──── NORMAL (Reset / placeholder) ────

async def cmd_normal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    await update.message.reply_text(
        "ℹ️ 𝐍𝐨𝐭𝐞\n━━━━━━━━━━━━━━━\n"
        "Profile clone/restore is a userbot-only feature.\n"
        "Use /copy to view a user's profile card instead."
    )


# ──── ADDBOTS ────

async def cmd_addbots(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ 𝐆ʀᴏᴜᴘ 𝐎ɴʟʏ")
        return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text(f"❌ /addbots <count> (max {len(ADD_BOTS_LIST)})")
        return
    limit = max(1, min(int(context.args[0]), len(ADD_BOTS_LIST)))
    chat = update.effective_chat.id
    status = await update.message.reply_text(f"🔄 𝐀ᴅᴅɪɴɢ `{limit}` 𝐁ᴏᴛs...")
    added = failed = already = 0
    for idx, bot_username in enumerate(ADD_BOTS_LIST[:limit], start=1):
        try:
            await status.edit_text(f"🔄 `{idx}/{limit}` → @{bot_username}")
            member = await context.bot.get_chat_member(chat, f"@{bot_username}")
            if member.status not in ("left", "kicked"):
                already += 1
                continue
        except Exception:
            pass
        try:
            invite = await context.bot.export_chat_invite_link(chat)
            await context.bot.send_message(
                f"@{bot_username}",
                f"Join via this link: {invite}"
            )
            added += 1
            await asyncio.sleep(2)
        except TelegramError as e:
            err = str(e).lower()
            if "already" in err or "member" in err:
                already += 1
            else:
                failed += 1
            await asyncio.sleep(1)
        except Exception:
            failed += 1
            await asyncio.sleep(1)
    await status.edit_text(
        "📊 𝐁ᴏᴛ 𝐀ᴅᴅ 𝐑ᴇsᴜʟᴛ\n━━━━━━━━━━━━━━━\n"
        f"➕ `{added}` 𝐀ᴅᴅᴇᴅ\n"
        f"✅ `{already}` 𝐀ʟʀᴇᴀᴅʏ\n"
        f"❌ `{failed}` 𝐅ᴀɪʟᴇᴅ"
    )


# ──── CALC ────

async def cmd_calc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ /calc <expression>")
        return
    try:
        safe_expr = re.sub(r"[^0-9\+\-\*\/\.\(\)\s\%\*\*]", "", arg)
        result = eval(safe_expr, {"__builtins__": {}})
        await update.message.reply_text(f"🧮 `{safe_expr}` = `{result}`")
    except Exception as e:
        await update.message.reply_text(f"❌ 𝐂𝐚𝐥𝐜 𝐄ʀʀ → `{str(e)[:50]}`")


# ──── WEATHER ────

async def cmd_weather(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ /weather <city>")
        return
    msg = await update.message.reply_text("⚡ 𝐅ᴇᴛᴄʜɪɴɢ...")
    try:
        data = requests.get(
            f"https://wttr.in/{requests.utils.quote(arg)}?format=j1", timeout=8
        ).json()
        c = data["current_condition"][0]
        text = (
            f"🌤️ 𝐖ᴇᴀᴛʜᴇʀ → {arg}\n━━━━━━━━━━━━━━━\n"
            f"🌡️ `{c['temp_C']}°C` | 🤔 Feels `{c['FeelsLikeC']}°C`\n"
            f"💧 `{c['humidity']}%` | 💨 `{c['windspeedKmph']} km/h`\n"
            f"☁️ {c['weatherDesc'][0]['value']}"
        )
        await msg.edit_text(text)
    except Exception as e:
        await msg.edit_text(f"❌ 𝐖ᴇᴀᴛʜᴇʀ 𝐅ᴀɪʟ → `{str(e)[:50]}`")


# ──── IP LOOKUP ────

async def cmd_ip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ /ip <ip_address>")
        return
    msg = await update.message.reply_text("⚡ 𝐋𝐨𝐨𝐤𝐢𝐧𝐠...")
    try:
        data = requests.get(f"http://ip-api.com/json/{arg}", timeout=8).json()
        if data.get("status") != "success":
            await msg.edit_text("❌ 𝐈𝐧𝐯𝐚𝐥𝐢𝐝 𝐈𝐏")
            return
        await msg.edit_text(
            f"🌍 𝐈𝐏 𝐈𝐍𝐅𝐎\n━━━━━━━━━━━━━━━\n"
            f"📡 `{data.get('query')}`\n🌐 `{data.get('country')}`\n"
            f"🏙️ `{data.get('city')}`\n📍 `{data.get('isp')}`"
        )
    except Exception as e:
        await msg.edit_text(f"❌ 𝐈𝐏 𝐄ʀʀ → `{str(e)[:40]}`")


# ──── SHORT URL ────

async def cmd_short(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ /short <url>")
        return
    if not arg.startswith(("http://", "https://")):
        arg = "http://" + arg
    msg = await update.message.reply_text("⚡ 𝐒ʜᴏʀᴛᴇɴɪɴɢ...")
    try:
        short_url = requests.get(
            f"http://tinyurl.com/api-create.php?url={requests.utils.requote_uri(arg)}", timeout=8
        ).text.strip()
        await msg.edit_text(f"🔗 𝐒ʜᴏʀᴛ 𝐔𝐑𝐋\n━━━━━━━━━━━━━━━\n`{short_url}`")
    except Exception as e:
        await msg.edit_text(f"❌ 𝐒ʜᴏʀᴛ 𝐅ᴀɪʟ → `{str(e)[:40]}`")


# ──── INFO ────

async def cmd_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    user = None
    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        user = update.message.reply_to_message.from_user
    elif context.args:
        try:
            uid_arg = context.args[0]
            chat_obj = await context.bot.get_chat(
                int(uid_arg) if uid_arg.lstrip("-").isdigit() else uid_arg
            )
            user = chat_obj
        except Exception:
            await update.message.reply_text("❌ 𝐈𝐧𝐯𝐚𝐥𝐢𝐝 𝐔𝐬𝐞𝐫")
            return
    if not user:
        await update.message.reply_text("⚠️ /info (reply / @user / id)")
        return
    uname = f"@{user.username}" if getattr(user, 'username', None) else "𝐍ᴏ 𝐔sᴇʀ"
    first = getattr(user, 'first_name', '') or ''
    last = getattr(user, 'last_name', '') or ''
    bio = getattr(user, 'bio', None) or "𝐍ᴏ 𝐁ɪᴏ"
    await update.message.reply_text(
        f"👤 𝐔𝐒𝐄𝐑 𝐈𝐍𝐅𝐎\n━━━━━━━━━━━━━━━\n"
        f"🆔 `{user.id}`\n📛 {first} {last}\n🔗 {uname}\n📝 {bio}"
    )


# ──── SONG (music) ────

async def cmd_song(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update):
        return
    arg = " ".join(context.args) if context.args else ""
    if not arg:
        await update.message.reply_text("❌ /song <name>")
        return
    frames = ["▰▱▱▱▱", "▰▰▱▱▱", "▰▰▰▱▱", "▰▰▰▰▱", "▰▰▰▰▰"]
    status = await update.message.reply_text(f"🎵 𝐏ʀᴏᴄᴇssɪɴɢ → `{arg}`\n\n`{frames[0]}`")

    async def do_music():
        try:
            loop = asyncio.get_event_loop()
            ydl_opts = {
                "format": "bestaudio[abr<=128]/bestaudio",
                "outtmpl": os.path.join(DOWNLOAD_PATH, "vn_%(id)s.%(ext)s"),
                "quiet": True,
                "default_search": "ytsearch1",
                "noplaylist": True,
                "retries": 2,
            }

            def dl():
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    return ydl.extract_info(arg, download=True)

            info = await loop.run_in_executor(None, dl)
            if "entries" in info:
                info = info["entries"][0]
            vid = info.get("id")
            title = info.get("title") or arg
            dur = info.get("duration") or 0
            dtext = f"{dur // 60}:{dur % 60:02d}"
            files = glob_mod.glob(os.path.join(DOWNLOAD_PATH, f"vn_{vid}.*"))
            if not files:
                await status.edit_text("❌ 𝐃𝐨𝐰𝐧𝐥𝐨𝐚𝐝 𝐅𝐚𝐢𝐥")
                return
            src = files[0]
            clean = re.sub(r"[^\w\s-]", "", title).strip()[:40]
            new_path = os.path.join(DOWNLOAD_PATH, f"{clean}.ogg")
            try:
                os.rename(src, new_path)
            except Exception:
                new_path = src
            await status.edit_text(f"🎙️ 𝐒ᴇɴᴅɪɴɢ → `{clean}`")
            await update.message.reply_audio(
                audio=open(new_path, "rb"),
                caption=f"🎵 𝐌ᴜsɪᴄ\n━━━━━━━━━━━━━━━\n📀 `{clean}`\n⏱ `{dtext}`",
                title=clean,
            )
            await status.delete()
            try:
                os.remove(new_path)
            except Exception:
                pass
        except Exception as e:
            await status.edit_text(f"❌ 𝐒𝐨𝐧𝐠 𝐄ʀʀ → `{str(e)[:60]}`")

    asyncio.create_task(do_music())


# ──── EDGE-TTS VOICE HELPER ────

async def _send_edge_voice(update, context, text: str, voice: str, label: str):
    os.makedirs(TEMP_PATH, exist_ok=True)
    out_path = os.path.join(TEMP_PATH, f"voice_{int(time.time())}_{random.randint(1000,9999)}.mp3")
    status = await update.message.reply_text(f"🎙️ 𝐆𝐞𝐧𝐞𝐫𝐚𝐭𝐢𝐧𝐠 {label}...")
    try:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(out_path)
        await update.message.reply_voice(
            voice=open(out_path, "rb"),
            caption=f"🔊 {label}\n`{text[:80]}`"
        )
        await status.delete()
    except Exception as e:
        await status.edit_text(f"❌ 𝐕𝐨𝐢𝐜𝐞 𝐄𝐫𝐫𝐨𝐫 → `{str(e)[:60]}`")
    finally:
        try:
            os.remove(out_path)
        except Exception:
            pass


# ──── MUSIC HELPER (shared between /song and -music) ────

async def _do_music_download(update, context, arg: str):
    frames = ["▰▱▱▱▱", "▰▰▱▱▱", "▰▰▰▱▱", "▰▰▰▰▱", "▰▰▰▰▰"]
    status = await update.message.reply_text(f"🎵 𝐒𝐞𝐚𝐫𝐜𝐡𝐢𝐧𝐠 → `{arg}`\n\n`{frames[0]}`")
    try:
        loop = asyncio.get_event_loop()
        ydl_opts = {
            "format": "bestaudio[abr<=128]/bestaudio",
            "outtmpl": os.path.join(DOWNLOAD_PATH, "music_%(id)s.%(ext)s"),
            "quiet": True,
            "default_search": "ytsearch1",
            "noplaylist": True,
            "retries": 2,
        }
        def dl():
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                return ydl.extract_info(arg, download=True)
        info = await loop.run_in_executor(None, dl)
        if "entries" in info:
            info = info["entries"][0]
        vid = info.get("id")
        title = info.get("title") or arg
        dur = info.get("duration") or 0
        dtext = f"{dur // 60}:{dur % 60:02d}"
        files = glob_mod.glob(os.path.join(DOWNLOAD_PATH, f"music_{vid}.*"))
        if not files:
            await status.edit_text("❌ 𝐃𝐨𝐰𝐧𝐥𝐨𝐚𝐝 𝐅𝐚𝐢𝐥𝐞𝐝")
            return
        src = files[0]
        clean = re.sub(r"[^\w\s-]", "", title).strip()[:40]
        new_path = os.path.join(DOWNLOAD_PATH, f"{clean}_m.mp3")
        try:
            os.rename(src, new_path)
        except Exception:
            new_path = src
        await status.edit_text(f"📤 𝐒𝐞𝐧𝐝𝐢𝐧𝐠 → `{clean}`")
        await update.message.reply_audio(
            audio=open(new_path, "rb"),
            caption=f"🎵 𝐌𝐮𝐬𝐢𝐜\n━━━━━━━━━━━━━━━\n📀 `{clean}`\n⏱ `{dtext}`",
            title=clean,
        )
        await status.delete()
        try:
            os.remove(new_path)
        except Exception:
            pass
    except Exception as e:
        await status.edit_text(f"❌ 𝐌𝐮𝐬𝐢𝐜 𝐄𝐫𝐫 → `{str(e)[:60]}`")


# ────────────────────────────────────────────────
#          PREFIX COMMAND HANDLER (!  and -)
# ────────────────────────────────────────────────

async def prefix_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user:
        return

    uid = update.effective_user.id
    text = update.message.text or ""
    if not text:
        return

    # Only respond to admin/owner for prefix commands
    if not is_admin(uid):
        return

    chat = update.effective_chat.id
    lower = text.strip().lower()
    raw = text.strip()

    global delay_spm, delay_nc, delay_pfp, delay_spray, plus_mode, plus_prev

    # ──── ! PREFIX ────

    if lower == "!on":
        await update.message.reply_text("✅ 𝐀𝐛𝐡𝐢 𝐆𝐨𝐝 𝐁𝐨𝐭 𝐢𝐬 𝐎𝐍𝐋𝐈𝐍𝐄 🔥")

    elif lower == "!o":
        await update.message.reply_text("🔄 𝐑𝐞𝐬𝐭𝐚𝐫𝐭𝐢𝐧𝐠 𝐁𝐨𝐭...")
        os.execv(sys.executable, [sys.executable] + sys.argv)

    elif lower == "!dall":
        cancel_all_tasks()
        reply_users.clear()
        rr_users.clear()
        flag_users.clear()
        hrr_users.clear()
        replygod_users.clear()
        replyabhi_users.clear()
        ar_chats.clear()
        plus_mode = False
        _as_clear()
        await update.message.reply_text(
            "🛑 𝐀𝐥𝐥 𝐓𝐚𝐬𝐤𝐬 𝐒𝐭𝐨𝐩𝐩𝐞𝐝\n━━━━━━━━━━━━━━━\n✅ 𝐒𝐩𝐫𝐚𝐲 / 𝐑𝐚𝐢𝐝 / 𝐒𝐩𝐚𝐦 / 𝐀𝐁 / 𝐀𝐫 𝐂𝐥𝐞𝐚𝐫𝐞𝐝"
        )

    elif lower == "!uptime":
        uptime = int(time.time() - START_TIME)
        h, r = divmod(uptime, 3600)
        m, s = divmod(r, 60)
        await update.message.reply_text(f"⏱️ 𝐔𝐩𝐭𝐢𝐦𝐞 → `{h}h {m}m {s}s`")

    elif lower == "!listnc":
        if not special_nc:
            await update.message.reply_text("📭 𝐍𝐨 𝐀𝐜𝐭𝐢𝐯𝐞 𝐒𝐩𝐞𝐜𝐢𝐚𝐥 𝐍𝐂")
        else:
            lines = ["🎭 𝐀𝐜𝐭𝐢𝐯𝐞 𝐒𝐩𝐞𝐜𝐢𝐚𝐥 𝐍𝐂\n━━━━━━━━━━━━━━━"]
            for i, (uid, data) in enumerate(special_nc.items(), 1):
                nick = data.get("nickname", "?")
                sent = special_nc_index.get(uid, 0)
                lines.append(f"{i}. 🏷️ {nick}\n   👤 `{uid}` | 📨 {sent} msgs sent")
            lines.append(f"━━━━━━━━━━━━━━━\n📊 𝐓𝐨𝐭𝐚𝐥: {len(special_nc)} target(s)")
            await update.message.reply_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN)

    elif lower == "!listsudo":
        lines = ["👑 𝐒𝐮𝐝𝐨 / 𝐀𝐝𝐦𝐢𝐧 𝐋𝐢𝐬𝐭\n━━━━━━━━━━━━━━━"]
        lines.append(f"🔱 𝐎𝐰𝐧𝐞𝐫: `{OWNER_ID}`")
        lines.append(f"🔱 𝐌𝐚𝐢𝐧 𝐒𝐮𝐝𝐨: `{MAIN_SUDO_ID}`")
        if admins:
            for i, aid in enumerate(sorted(admins), 1):
                lines.append(f"🛡️ 𝐀𝐝𝐦𝐢𝐧 {i}: `{aid}`")
        else:
            lines.append("📭 𝐍𝐨 𝐄𝐱𝐭𝐫𝐚 𝐀𝐝𝐦𝐢𝐧𝐬")
        lines.append(f"━━━━━━━━━━━━━━━\n📊 𝐓𝐨𝐭𝐚𝐥: {2 + len(admins)} sudo user(s)")
        await update.message.reply_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN)

    elif lower.startswith("!delayspm "):
        parts = raw.split(None, 1)
        if len(parts) == 2 and parts[1].isdigit():
            delay_spm = max(100, int(parts[1]))
            _as_set_delay(delay_spm)
            await update.message.reply_text(f"⚙️ 𝐒𝐩𝐦 𝐃𝐞𝐥𝐚𝐲 → `{delay_spm}ms` (𝐚𝐥𝐥 𝟏𝟎 𝐛𝐨𝐭𝐬)")

    elif lower.startswith("!delaync "):
        parts = raw.split(None, 1)
        if len(parts) == 2 and parts[1].isdigit():
            delay_nc = max(100, int(parts[1]))
            await update.message.reply_text(f"⚙️ 𝐍𝐂 𝐃𝐞𝐥𝐚𝐲 → `{delay_nc}ms`")

    elif lower.startswith("!delayforall "):
        parts = raw.split(None, 1)
        if len(parts) == 2 and parts[1].isdigit():
            val = max(100, int(parts[1]))
            delay_spm = val
            delay_nc = val
            delay_pfp = val
            _as_set_delay(val)
            await update.message.reply_text(f"⚙️ 𝐀𝐥𝐥 𝐃𝐞𝐥𝐚𝐲𝐬 → `{val}ms` (𝐚𝐥𝐥 𝟏𝟎 𝐛𝐨𝐭𝐬)")

    # ──── - PREFIX ────

    elif lower.startswith("-sequentialnc "):
        text_val = raw[len("-sequentialnc"):].strip()
        if not text_val:
            await update.message.reply_text("❌ -sequentialnc <text>")
            return
        if chat in sequentialnc_tasks and not sequentialnc_tasks[chat].done():
            await update.message.reply_text("⚠️ 𝐒𝐞𝐪𝐮𝐞𝐧𝐭𝐢𝐚𝐥𝐍𝐂 𝐀𝐥𝐫𝐞𝐚𝐝𝐲 𝐀𝐜𝐭𝐢𝐯𝐞")
            return

        _snc_chat = chat
        _snc_bot = context.bot
        _snc_text = text_val

        async def seq_loop():
            counter = 1
            try:
                while _snc_chat in sequentialnc_tasks:
                    try:
                        await _snc_bot.send_message(_snc_chat, f"{counter}. {_snc_text}")
                        counter += 1
                    except asyncio.CancelledError:
                        raise
                    except Exception:
                        pass   # skip this iteration, keep looping
                    await asyncio.sleep(delay_nc / 1000)
            except asyncio.CancelledError:
                pass
            finally:
                sequentialnc_tasks.pop(_snc_chat, None)

        sequentialnc_tasks[chat] = asyncio.create_task(seq_loop())
        await update.message.reply_text(f"🔁 𝐒𝐞𝐪𝐮𝐞𝐧𝐭𝐢𝐚𝐥𝐍𝐂 𝐒𝐭𝐚𝐫𝐭𝐞𝐝\n📢 `{text_val[:40]}`")

    elif lower == "-dsequentialnc":
        if chat not in sequentialnc_tasks:
            await update.message.reply_text("⚠️ 𝐍𝐨 𝐀𝐜𝐭𝐢𝐯𝐞 𝐒𝐞𝐪𝐍𝐂")
            return
        cancel_task(sequentialnc_tasks.pop(chat, None))
        await update.message.reply_text("🛑 𝐒𝐞𝐪𝐮𝐞𝐧𝐭𝐢𝐚𝐥𝐍𝐂 𝐒𝐭𝐨𝐩𝐩𝐞𝐝")

    elif lower == "-pfp" or lower.startswith("-pfp "):
        # Spam the replied user's profile photo
        if not update.message.reply_to_message or not update.message.reply_to_message.from_user:
            await update.message.reply_text("❌ 𝐑𝐞𝐩𝐥𝐲 𝐭𝐨 𝐚 𝐮𝐬𝐞𝐫")
            return
        if chat in pfp_tasks and not pfp_tasks[chat].done():
            await update.message.reply_text("⚠️ 𝐏𝐅𝐏 𝐒𝐩𝐚𝐦 𝐀𝐥𝐫𝐞𝐚𝐝𝐲 𝐀𝐜𝐭𝐢𝐯𝐞")
            return
        target_uid = update.message.reply_to_message.from_user.id
        try:
            photos = await context.bot.get_user_profile_photos(target_uid, limit=1)
            if not photos.photos:
                await update.message.reply_text("❌ 𝐔𝐬𝐞𝐫 𝐇𝐚𝐬 𝐍𝐨 𝐏𝐡𝐨𝐭𝐨")
                return
            file = await context.bot.get_file(photos.photos[0][-1].file_id)
            photo_bytes = BytesIO()
            await file.download_to_memory(photo_bytes)
            photo_bytes.seek(0)
            img_data = photo_bytes.read()
        except Exception as e:
            await update.message.reply_text(f"❌ 𝐏𝐡𝐨𝐭𝐨 𝐅𝐚𝐢𝐥 → `{str(e)[:40]}`")
            return

        async def pfp_loop(data: bytes):
            try:
                while chat in pfp_tasks:
                    try:
                        await context.bot.send_photo(chat, photo=BytesIO(data))
                    except TelegramError:
                        break
                    await asyncio.sleep(delay_pfp / 1000)
            except asyncio.CancelledError:
                pass
            finally:
                pfp_tasks.pop(chat, None)

        pfp_tasks[chat] = asyncio.create_task(pfp_loop(img_data))
        await update.message.reply_text(f"📸 𝐏𝐅𝐏 𝐒𝐩𝐚𝐦 𝐒𝐭𝐚𝐫𝐭𝐞𝐝 → `{target_uid}`")

    elif lower == "-gpfp":
        if chat not in saved_group_photos:
            await update.message.reply_text("❌ 𝐍𝐨 𝐒𝐚𝐯𝐞𝐝 𝐆𝐫𝐨𝐮𝐩 𝐏𝐡𝐨𝐭𝐨\n👉 𝐔𝐬𝐞 -save 𝐟𝐢𝐫𝐬𝐭")
            return
        if chat in pfp_tasks and not pfp_tasks[chat].done():
            await update.message.reply_text("⚠️ 𝐏𝐅𝐏 𝐒𝐩𝐚𝐦 𝐀𝐥𝐫𝐞𝐚𝐝𝐲 𝐀𝐜𝐭𝐢𝐯𝐞")
            return
        img_data = saved_group_photos[chat]

        async def gpfp_loop(data: bytes):
            try:
                while chat in pfp_tasks:
                    try:
                        await context.bot.send_photo(chat, photo=BytesIO(data))
                    except TelegramError:
                        break
                    await asyncio.sleep(delay_pfp / 1000)
            except asyncio.CancelledError:
                pass
            finally:
                pfp_tasks.pop(chat, None)

        pfp_tasks[chat] = asyncio.create_task(gpfp_loop(img_data))
        await update.message.reply_text("📸 𝐆𝐫𝐨𝐮𝐩 𝐏𝐅𝐏 𝐒𝐩𝐚𝐦 𝐒𝐭𝐚𝐫𝐭𝐞𝐝")

    elif lower == "-save":
        try:
            chat_obj = await context.bot.get_chat(chat)
            if not chat_obj.photo:
                await update.message.reply_text("❌ 𝐆𝐫𝐨𝐮𝐩 𝐇𝐚𝐬 𝐍𝐨 𝐏𝐡𝐨𝐭𝐨")
                return
            file = await context.bot.get_file(chat_obj.photo.big_file_id)
            photo_bytes = BytesIO()
            await file.download_to_memory(photo_bytes)
            photo_bytes.seek(0)
            saved_group_photos[chat] = photo_bytes.read()
            await update.message.reply_text("✅ 𝐆𝐫𝐨𝐮𝐩 𝐏𝐡𝐨𝐭𝐨 𝐒𝐚𝐯𝐞𝐝")
        except Exception as e:
            await update.message.reply_text(f"❌ 𝐒𝐚𝐯𝐞 𝐅𝐚𝐢𝐥 → `{str(e)[:50]}`")

    # ──── -GCPFP ────

    elif lower == "-gcpfp":
        if chat in gcpfp_tasks and not gcpfp_tasks[chat].done():
            await update.message.reply_text("⚠️ 𝐆𝐂 𝐏𝐅𝐏 𝐋𝐨𝐨𝐩 𝐀𝐥𝐫𝐞𝐚𝐝𝐲 𝐀𝐜𝐭𝐢𝐯𝐞\n👉 𝐔𝐬𝐞 -𝐬𝐠𝐜𝐩𝐟𝐩 𝐭𝐨 𝐬𝐭𝐨𝐩")
            return
        # Step 1: auto-save current group photo
        try:
            chat_obj = await context.bot.get_chat(chat)
            if not chat_obj.photo:
                await update.message.reply_text("❌ 𝐆𝐫𝐨𝐮𝐩 𝐇𝐚𝐬 𝐍𝐨 𝐏𝐡𝐨𝐭𝐨 𝐒𝐞𝐭")
                return
            file = await context.bot.get_file(chat_obj.photo.big_file_id)
            photo_bytes = BytesIO()
            await file.download_to_memory(photo_bytes)
            photo_bytes.seek(0)
            img_data = photo_bytes.read()
            saved_group_photos[chat] = img_data
        except Exception as e:
            await update.message.reply_text(f"❌ 𝐅𝐚𝐢𝐥𝐞𝐝 𝐭𝐨 𝐬𝐚𝐯𝐞 𝐆𝐂 𝐏𝐡𝐨𝐭𝐨 → `{str(e)[:50]}`")
            return
        await update.message.reply_text("✅ 𝐆𝐂 𝐏𝐡𝐨𝐭𝐨 𝐒𝐚𝐯𝐞𝐝\n🔄 𝐒𝐭𝐚𝐫𝐭𝐢𝐧𝐠 𝐋𝐨𝐨𝐩 𝐂𝐡𝐚𝐧𝐠𝐞...")

        # Step 2: loop set_chat_photo with the saved image
        async def gcpfp_loop(data: bytes):
            try:
                while chat in gcpfp_tasks:
                    try:
                        await context.bot.set_chat_photo(chat, photo=BytesIO(data))
                    except TelegramError:
                        pass
                    await asyncio.sleep(delay_pfp / 1000)
            except asyncio.CancelledError:
                pass
            finally:
                gcpfp_tasks.pop(chat, None)

        gcpfp_tasks[chat] = asyncio.create_task(gcpfp_loop(img_data))
        await update.message.reply_text(
            f"🔁 𝐆𝐂 𝐏𝐅𝐏 𝐋𝐨𝐨𝐩 𝐀𝐜𝐭𝐢𝐯𝐞\n━━━━━━━━━━━━━━━\n"
            f"⏱️ 𝐃𝐞𝐥𝐚𝐲 → `{delay_pfp}𝐦𝐬`\n"
            f"👉 𝐔𝐬𝐞 -𝐬𝐠𝐜𝐩𝐟𝐩 𝐭𝐨 𝐬𝐭𝐨𝐩"
        )

    elif lower == "-sgcpfp":
        if chat not in gcpfp_tasks or gcpfp_tasks[chat].done():
            await update.message.reply_text("⚠️ 𝐍𝐨 𝐀𝐜𝐭𝐢𝐯𝐞 𝐆𝐂 𝐏𝐅𝐏 𝐋𝐨𝐨𝐩")
            return
        cancel_task(gcpfp_tasks.pop(chat, None))
        await update.message.reply_text("🛑 𝐆𝐂 𝐏𝐅𝐏 𝐋𝐨𝐨𝐩 𝐒𝐭𝐨𝐩𝐩𝐞𝐝")

    elif lower.startswith("-delaypfp "):
        parts = raw.split(None, 1)
        if len(parts) == 2 and parts[1].isdigit():
            delay_pfp = max(100, int(parts[1]))
            await update.message.reply_text(f"⚙️ 𝐏𝐅𝐏 𝐃𝐞𝐥𝐚𝐲 → `{delay_pfp}ms`")

    elif lower == "-del":
        if chat not in pfp_tasks:
            await update.message.reply_text("⚠️ 𝐍𝐨 𝐀𝐜𝐭𝐢𝐯𝐞 𝐏𝐅𝐏 𝐒𝐩𝐚𝐦")
            return
        cancel_task(pfp_tasks.pop(chat, None))
        await update.message.reply_text("🛑 𝐏𝐅𝐏 𝐒𝐩𝐚𝐦 𝐒𝐭𝐨𝐩𝐩𝐞𝐝")

    # ──── -PURGE ────

    elif lower == "-purge" or lower.startswith("-purge "):
        parts = text.strip().split(None, 1)
        purge_arg = parts[1].lower().strip() if len(parts) > 1 else ""
        msg_id = update.message.message_id

        if purge_arg == "all":
            status = await context.bot.send_message(chat, "🧹 𝐏ᴜʀɢɪɴɢ 𝐀𝐥𝐥 𝐌𝐞𝐬𝐬𝐚𝐠𝐞𝐬...")
            deleted = 0
            for chunk_start in range(0, 5000, 100):
                start_id = msg_id - chunk_start - 100
                if start_id < 1:
                    start_id = 1
                end_id = msg_id - chunk_start
                if end_id < 1:
                    break
                chunk = list(range(start_id, end_id + 1))
                try:
                    await context.bot.delete_messages(chat, chunk)
                    deleted += len(chunk)
                except Exception:
                    for mid in chunk:
                        try:
                            await context.bot.delete_message(chat, mid)
                            deleted += 1
                        except Exception:
                            pass
                await asyncio.sleep(0.05)
            try:
                await status.delete()
            except Exception:
                pass
            note = await context.bot.send_message(
                chat,
                f"🧹 𝐏ᴜʀɢᴇ 𝐀𝐥𝐥 𝐃ᴏɴᴇ\n━━━━━━━━━━━━━━━\n🗑️ ~`{deleted}` 𝐦𝐬𝐠𝐬 𝐜𝐥𝐞𝐚𝐫𝐞𝐝"
            )
            await asyncio.sleep(3)
            try:
                await note.delete()
            except Exception:
                pass

        elif update.message.reply_to_message:
            from_id = update.message.reply_to_message.message_id
            ids_to_del = list(range(from_id, msg_id + 1))
            deleted = 0
            for chunk_start in range(0, len(ids_to_del), 100):
                chunk = ids_to_del[chunk_start:chunk_start + 100]
                try:
                    await context.bot.delete_messages(chat, chunk)
                    deleted += len(chunk)
                except Exception:
                    for mid in chunk:
                        try:
                            await context.bot.delete_message(chat, mid)
                            deleted += 1
                        except Exception:
                            pass
            note = await context.bot.send_message(
                chat,
                f"🧹 𝐏ᴜʀɢᴇ 𝐃ᴏɴᴇ\n━━━━━━━━━━━━━━━\n🗑️ ~`{deleted}` 𝐦𝐬𝐠𝐬 𝐜𝐥𝐞𝐚𝐫𝐞𝐝"
            )
            await asyncio.sleep(3)
            try:
                await note.delete()
            except Exception:
                pass

        elif purge_arg.isdigit():
            count = min(int(purge_arg), 1000)
            ids_to_del = list(range(msg_id - count, msg_id + 1))
            deleted = 0
            for chunk_start in range(0, len(ids_to_del), 100):
                chunk = ids_to_del[chunk_start:chunk_start + 100]
                try:
                    await context.bot.delete_messages(chat, chunk)
                    deleted += len(chunk)
                except Exception:
                    for mid in chunk:
                        try:
                            await context.bot.delete_message(chat, mid)
                            deleted += 1
                        except Exception:
                            pass
            note = await context.bot.send_message(
                chat,
                f"🧹 𝐏ᴜʀɢᴇ 𝐃ᴏɴᴇ\n━━━━━━━━━━━━━━━\n🗑️ ~`{deleted}` 𝐦𝐬𝐠𝐬 𝐜𝐥𝐞𝐚𝐫𝐞𝐝"
            )
            await asyncio.sleep(3)
            try:
                await note.delete()
            except Exception:
                pass

        else:
            await update.message.reply_text(
                "❌ 𝐔𝐬𝐚𝐠𝐞:\n"
                "➤ `-purge all` — 𝐰𝐢𝐩𝐞 𝐞𝐯𝐞𝐫𝐲𝐭𝐡𝐢𝐧𝐠\n"
                "➤ `-purge <count>` — 𝐝𝐞𝐥𝐞𝐭𝐞 𝐥𝐚𝐬𝐭 𝐍 𝐦𝐬𝐠𝐬\n"
                "➤ 𝐑𝐞𝐩𝐥𝐲 𝐭𝐨 𝐚 𝐦𝐬𝐠 + `-purge` — 𝐝𝐞𝐥𝐞𝐭𝐞 𝐟𝐫𝐨𝐦 𝐭𝐡𝐞𝐫𝐞 𝐭𝐨 𝐡𝐞𝐫𝐞"
            )

    # ──── -WARN / -UNWARN / -WARNLIST ────

    elif lower == "-warn":
        if not update.message.reply_to_message or not update.message.reply_to_message.from_user:
            await update.message.reply_text("❌ 𝐑ᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ ᴛᴏ ᴡᴀʀɴ")
            return
        chat_str = str(chat)
        target = update.message.reply_to_message.from_user
        uid_str = str(target.id)
        if chat_str not in warns:
            warns[chat_str] = {}
        warns[chat_str][uid_str] = warns[chat_str].get(uid_str, 0) + 1
        count = warns[chat_str][uid_str]
        save_warns()
        name = target.first_name or "𝐔sᴇʀ"
        uname = f"@{target.username}" if target.username else f"`{uid_str}`"
        msg_text = (
            "⚠️ 𝐖𝐚𝐫𝐧\n━━━━━━━━━━━━━━━\n"
            f"👤 {name} ({uname})\n"
            f"🔢 𝐖𝐚𝐫𝐧s → `{count}/3`"
        )
        if count >= 3:
            msg_text += "\n🔨 𝐀𝐮𝐭𝐨-𝐊ɪᴄᴋ 𝐓ʀɪɢɢᴇʀᴇᴅ!"
            try:
                await context.bot.ban_chat_member(chat, int(uid_str))
                await asyncio.sleep(0.3)
                await context.bot.unban_chat_member(chat, int(uid_str))
                warns[chat_str][uid_str] = 0
                save_warns()
            except Exception as e:
                msg_text += f"\n❌ 𝐊ɪᴄᴋ 𝐅ᴀɪʟ → `{str(e)[:30]}`"
        await update.message.reply_text(msg_text)

    elif lower == "-unwarn":
        if not update.message.reply_to_message or not update.message.reply_to_message.from_user:
            await update.message.reply_text("❌ 𝐑ᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ")
            return
        chat_str = str(chat)
        target = update.message.reply_to_message.from_user
        uid_str = str(target.id)
        if chat_str not in warns or uid_str not in warns[chat_str] or warns[chat_str][uid_str] == 0:
            await update.message.reply_text("⚠️ 𝐍ᴏ 𝐖𝐚𝐫𝐧s 𝐅ᴏᴜɴᴅ")
            return
        warns[chat_str][uid_str] = max(0, warns[chat_str][uid_str] - 1)
        save_warns()
        name = target.first_name or "𝐔sᴇʀ"
        await update.message.reply_text(
            f"✅ 𝐖𝐚𝐫𝐧 𝐑ᴇᴍᴏᴠᴇᴅ\n━━━━━━━━━━━━━━━\n"
            f"👤 {name}\n🔢 𝐖𝐚𝐫𝐧s → `{warns[chat_str][uid_str]}/3`"
        )

    elif lower == "-warnlist":
        chat_str = str(chat)
        if chat_str not in warns or not warns[chat_str]:
            await update.message.reply_text("📭 𝐍ᴏ 𝐖𝐚𝐫𝐧s ɪɴ 𝐓ʜɪs 𝐂ʜᴀᴛ")
            return
        text_out = "⚠️ 𝐖𝐚𝐫𝐧 𝐋ɪsᴛ\n━━━━━━━━━━━━━━━\n"
        for uid_str, cnt in warns[chat_str].items():
            if cnt > 0:
                text_out += f"👤 `{uid_str}` → `{cnt}/3`\n"
        await update.message.reply_text(text_out or "📭 𝐍ᴏ 𝐀ᴄᴛɪᴠᴇ 𝐖𝐚𝐫𝐧s")

    # ──── -DELAYSPM ────

    elif lower.startswith("-delayspm "):
        parts = raw.split(None, 1)
        if len(parts) == 2 and parts[1].isdigit():
            delay_spm = max(100, int(parts[1]))
            _as_set_delay(delay_spm)
            await update.message.reply_text(f"⚙️ 𝐒𝐩𝐦 𝐃𝐞𝐥𝐚𝐲 𝐒𝐞𝐭 → `{delay_spm}𝐦𝐬` (𝐚𝐥𝐥 𝟏𝟎 𝐛𝐨𝐭𝐬)")
        else:
            await update.message.reply_text("❌ -𝐝𝐞𝐥𝐚𝐲𝐬𝐩𝐦 <𝐦𝐬>\n𝐄𝐱: -𝐝𝐞𝐥𝐚𝐲𝐬𝐩𝐦 𝟐𝟎𝟎")

    # ──── -DELAYSLIDE ────

    elif lower.startswith("-delayslide "):
        parts = raw.split(None, 1)
        if len(parts) == 2 and parts[1].isdigit():
            ms = max(100, int(parts[1]))
            _as_set_delay(ms)
            await update.message.reply_text(f"⚙️ 𝐀𝐛𝐡𝐢𝐒𝐥𝐢𝐝𝐞 𝐃𝐞𝐥𝐚𝐲 → `{ms}𝐦𝐬` (𝐚𝐥𝐥 𝟏𝟎 𝐛𝐨𝐭𝐬)")
        else:
            await update.message.reply_text("❌ -𝐝𝐞𝐥𝐚𝐲𝐬𝐥𝐢𝐝𝐞 <𝐦𝐬>\n𝐄𝐱: -𝐝𝐞𝐥𝐚𝐲𝐬𝐥𝐢𝐝𝐞 𝟏𝟎𝟎")

    # ──── -DELAYFORSWIPE ────

    elif lower.startswith("-delayforswipe "):
        parts = raw.split(None, 1)
        if len(parts) == 2 and parts[1].isdigit():
            delay_spray = max(100, int(parts[1]))
            await update.message.reply_text(f"⚙️ 𝐒𝐰𝐢𝐩𝐞/𝐒𝐩𝐫𝐚𝐲 𝐃𝐞𝐥𝐚𝐲 → `{delay_spray}𝐦𝐬`")
        else:
            await update.message.reply_text("❌ -𝐝𝐞𝐥𝐚𝐲𝐟𝐨𝐫𝐬𝐰𝐢𝐩𝐞 <𝐦𝐬>\n𝐄𝐱: -𝐝𝐞𝐥𝐚𝐲𝐟𝐨𝐫𝐬𝐰𝐢𝐩𝐞 𝟐𝟎𝟎")

    # ──── !ACTIVEBOTS / !MISSINGBOTS ────

    elif lower == "!activebots" or lower == "!missingbots":
        msg_wait = await update.message.reply_text("⚡ 𝐂𝐡𝐞𝐜𝐤𝐢𝐧𝐠 𝐀𝐥𝐥 𝐁𝐨𝐭𝐬...")
        all_tokens = []
        for i in range(1, 11):
            t = os.environ.get(f"BOT_TOKEN_{i}", "").strip()
            if t:
                all_tokens.append((i, t))

        active_list = []
        missing_list = []

        def check_token(idx, token):
            try:
                resp = requests.get(
                    f"https://api.telegram.org/bot{token}/getMe",
                    timeout=5
                ).json()
                if resp.get("ok"):
                    uname = resp["result"].get("username", "?")
                    return (idx, True, uname)
                return (idx, False, "𝐈𝐧𝐯𝐚𝐥𝐢𝐝 𝐓𝐨𝐤𝐞𝐧")
            except Exception as e:
                return (idx, False, str(e)[:30])

        import concurrent.futures
        loop = asyncio.get_event_loop()
        with concurrent.futures.ThreadPoolExecutor() as pool:
            results = await loop.run_in_executor(
                None,
                lambda: [check_token(i, t) for i, t in all_tokens]
            )

        for idx, ok, info in results:
            if ok:
                active_list.append(f"✅ 𝐁𝐨𝐭 #{idx} → @{info}")
            else:
                missing_list.append(f"❌ 𝐁𝐨𝐭 #{idx} → {info}")

        if lower == "!activebots":
            out = "🤖 𝐀𝐜𝐭𝐢𝐯𝐞 𝐁𝐨𝐭𝐬\n━━━━━━━━━━━━━━━\n"
            out += "\n".join(active_list) if active_list else "⚠️ 𝐍𝐨 𝐀𝐜𝐭𝐢𝐯𝐞 𝐁𝐨𝐭𝐬"
            out += f"\n\n📊 𝐓𝐨𝐭𝐚𝐥 𝐀𝐜𝐭𝐢𝐯𝐞 → `{len(active_list)}/{len(all_tokens)}`"
        else:
            out = "⚠️ 𝐌𝐢𝐬𝐬𝐢𝐧𝐠 𝐁𝐨𝐭𝐬\n━━━━━━━━━━━━━━━\n"
            out += "\n".join(missing_list) if missing_list else "✅ 𝐀𝐥𝐥 𝐁𝐨𝐭𝐬 𝐀𝐜𝐭𝐢𝐯𝐞!"
            out += f"\n\n📊 𝐌𝐢𝐬𝐬𝐢𝐧𝐠 → `{len(missing_list)}/{len(all_tokens)}`"

        await msg_wait.edit_text(out)

    # ──── !PROMOTEALL ────

    elif lower == "!promoteall":
        if update.effective_chat.type == "private":
            await update.message.reply_text("⚠️ 𝐆𝐫𝐨𝐮𝐩 𝐎𝐧𝐥𝐲")
            return
        msg_wait = await update.message.reply_text("⚡ 𝐏𝐫𝐨𝐦𝐨𝐭𝐢𝐧𝐠 𝐀𝐥𝐥 𝐁𝐨𝐭𝐬...")
        promoted = []
        failed = []
        all_tokens = []
        for i in range(1, 11):
            t = os.environ.get(f"BOT_TOKEN_{i}", "").strip()
            if t:
                all_tokens.append((i, t))

        def get_bot_id(token):
            try:
                resp = requests.get(
                    f"https://api.telegram.org/bot{token}/getMe",
                    timeout=5
                ).json()
                if resp.get("ok"):
                    return resp["result"]["id"], resp["result"].get("username", "?")
                return None, None
            except Exception:
                return None, None

        loop2 = asyncio.get_event_loop()
        bot_infos = await loop2.run_in_executor(
            None,
            lambda: [get_bot_id(t) for _, t in all_tokens]
        )

        for (idx, _), (bot_id, uname) in zip(all_tokens, bot_infos):
            if not bot_id:
                failed.append(f"❌ 𝐁𝐨𝐭 #{idx} → 𝐅𝐚𝐢𝐥𝐞𝐝 𝐭𝐨 𝐆𝐞𝐭 𝐈𝐃")
                continue
            try:
                from telegram import ChatAdministratorRights
                await context.bot.promote_chat_member(
                    chat,
                    bot_id,
                    can_change_info=True,
                    can_delete_messages=True,
                    can_invite_users=True,
                    can_restrict_members=True,
                    can_pin_messages=True,
                    can_manage_chat=True,
                )
                promoted.append(f"✅ @{uname}")
            except Exception as e:
                failed.append(f"❌ @{uname} → `{str(e)[:30]}`")
            await asyncio.sleep(0.5)

        out = "👑 𝐏𝐫𝐨𝐦𝐨𝐭𝐞 𝐀𝐥𝐥 𝐑𝐞𝐬𝐮𝐥𝐭\n━━━━━━━━━━━━━━━\n"
        if promoted:
            out += "✅ 𝐏𝐫𝐨𝐦𝐨𝐭𝐞𝐝\n" + "\n".join(promoted) + "\n\n"
        if failed:
            out += "❌ 𝐅𝐚𝐢𝐥𝐞𝐝\n" + "\n".join(failed)
        await msg_wait.edit_text(out)

    # ──── -ABHISLIDE ────

    elif lower == "-abhislide" or lower.startswith("-abhislide "):
        name = None
        if update.message.reply_to_message and update.message.reply_to_message.from_user:
            name = update.message.reply_to_message.from_user.first_name or None
        else:
            arg_part = raw[len("-abhislide"):].strip()
            if arg_part:
                name = arg_part.split()[0]
        if not name:
            await context.bot.send_message(chat, "❓ 𝐓𝐚𝐫𝐠𝐞𝐭 𝐤𝐚 𝐧𝐚𝐚𝐦 𝐝𝐨:\n👉 `-abhislide <naam>` ya reply karo uske message pe")
            return

        if _as_read().get(str(chat), {}).get("active"):
            await context.bot.send_message(chat, "⚠️ 𝐀𝐛𝐡𝐢𝐒𝐥𝐢𝐝𝐞 𝐀𝐥𝐫𝐞𝐚𝐝𝐲 𝐀𝐜𝐭𝐢𝐯𝐞\n👉 𝐔𝐬𝐞 -𝐬𝐚𝐛𝐡𝐢𝐬𝐥𝐢𝐝𝐞 𝐭𝐨 𝐬𝐭𝐨𝐩")
            return

        state = _as_read()
        state[str(chat)] = {"active": True, "name": name, "next_index": 0, "whose_turn": 0}
        _as_write(state)
        await context.bot.send_message(
            chat,
            f"🎭 𝐀𝐛𝐡𝐢𝐒𝐥𝐢𝐝𝐞 𝐒𝐭𝐚𝐫𝐭𝐞𝐝\n━━━━━━━━━━━━━━━\n"
            f"👤 𝐓𝐚𝐫𝐠𝐞𝐭 → `{name}`\n"
            f"⏱️ 𝐃𝐞𝐥𝐚𝐲 → `{_as_get_delay()}𝐦𝐬`"
        )

    elif lower == "-sabhislide":
        if not _as_read().get(str(chat), {}).get("active"):
            await context.bot.send_message(chat, "⚠️ 𝐍𝐨 𝐀𝐜𝐭𝐢𝐯𝐞 𝐀𝐛𝐡𝐢𝐒𝐥𝐢𝐝𝐞")
            return
        _as_deactivate(str(chat))
        await context.bot.send_message(chat, "🛑 𝐀𝐛𝐡𝐢𝐒𝐥𝐢𝐝𝐞 𝐒𝐭𝐨𝐩𝐩𝐞𝐝")

    # ──── -PLUS / -SPLUS (ULTRA FAST MODE) ────

    elif lower == "-plus":
        if plus_mode:
            await update.message.reply_text("⚡ 𝐔𝐋𝐓𝐑𝐀 𝐅𝐀𝐒𝐓 already active → use -splus to stop")
            return
        plus_prev = {"spm": delay_spm, "nc": delay_nc, "pfp": delay_pfp, "spray": delay_spray}
        delay_spm = delay_nc = delay_pfp = delay_spray = 100
        _as_set_delay(100)
        plus_mode = True
        await update.message.reply_text(
            "⚡ 𝐔𝐋𝐓𝐑𝐀 𝐅𝐀𝐒𝐓 𝐌𝐎𝐃𝐄 𝐀𝐂𝐓𝐈𝐕𝐄\n━━━━━━━━━━━━━━━\n"
            "🔥 𝐀𝐥𝐥 𝐝𝐞𝐥𝐚𝐲𝐬 → `100ms`\n"
            "💨 𝐒𝐩𝐫𝐚𝐲 / 𝐒𝐥𝐢𝐝𝐞 / 𝐏𝐅𝐏 / 𝐍𝐂 = 𝐌𝐀𝐗 𝐒𝐏𝐄𝐄𝐃\n"
            "👉 -𝐬𝐩𝐥𝐮𝐬 𝐭𝐨 𝐫𝐞𝐬𝐭𝐨𝐫𝐞"
        )

    elif lower == "-splus":
        if not plus_mode:
            await update.message.reply_text("⚠️ 𝐔𝐥𝐭𝐫𝐚 𝐅𝐚𝐬𝐭 𝐌𝐨𝐝𝐞 𝐢𝐬 𝐧𝐨𝐭 𝐚𝐜𝐭𝐢𝐯𝐞")
            return
        delay_spm   = plus_prev.get("spm", 500)
        delay_nc    = plus_prev.get("nc", 500)
        delay_pfp   = plus_prev.get("pfp", 500)
        delay_spray = plus_prev.get("spray", 500)
        _as_set_delay(delay_spm)
        plus_mode = False
        await update.message.reply_text(
            "✅ 𝐔𝐋𝐓𝐑𝐀 𝐅𝐀𝐒𝐓 𝐒𝐓𝐎𝐏𝐏𝐄𝐃\n━━━━━━━━━━━━━━━\n"
            f"⏱️ 𝐒𝐩𝐦 → `{delay_spm}ms`\n"
            f"⏱️ 𝐍𝐂 → `{delay_nc}ms`\n"
            f"⏱️ 𝐏𝐅𝐏 → `{delay_pfp}ms`\n"
            f"⏱️ 𝐒𝐩𝐫𝐚𝐲 → `{delay_spray}ms`"
        )

    # ──── -ADDBOT <TOKEN> ────

    elif lower.startswith("-addbot "):
        parts = raw.split(None, 1)
        if len(parts) < 2:
            await update.message.reply_text("❌ -addbot <BOT_TOKEN>")
            return
        new_token = parts[1].strip()
        status_msg = await update.message.reply_text("🔍 𝐕𝐚𝐥𝐢𝐝𝐚𝐭𝐢𝐧𝐠 𝐓𝐨𝐤𝐞𝐧...")
        try:
            loop_ab = asyncio.get_event_loop()
            def validate_tok():
                return requests.get(
                    f"https://api.telegram.org/bot{new_token}/getMe",
                    timeout=5
                ).json()
            resp = await loop_ab.run_in_executor(None, validate_tok)
            if not resp.get("ok"):
                await status_msg.edit_text("❌ 𝐈𝐧𝐯𝐚𝐥𝐢𝐝 𝐁𝐨𝐭 𝐓𝐨𝐤𝐞𝐧")
                return
            uname = resp["result"].get("username", "?")
            bot_name = resp["result"].get("first_name", "?")
        except Exception as e:
            await status_msg.edit_text(f"❌ 𝐓𝐨𝐤𝐞𝐧 𝐂𝐡𝐞𝐜𝐤 𝐅𝐚𝐢𝐥𝐞𝐝 → `{str(e)[:40]}`")
            return
        import subprocess as _sp
        env_ab = os.environ.copy()
        env_ab["BOT_TOKEN"] = new_token
        env_ab["BOT_INDEX"] = str(10 + len(extra_bot_procs))
        proc_ab = _sp.Popen(
            [sys.executable, os.path.join(os.path.dirname(__file__), "bot.py")],
            env=env_ab,
            stdout=_sp.DEVNULL,
            stderr=_sp.DEVNULL,
        )
        extra_bot_procs.append(proc_ab)
        await status_msg.edit_text(
            f"✅ 𝐁𝐨𝐭 𝐀𝐝𝐝𝐞𝐝 & 𝐒𝐭𝐚𝐫𝐭𝐞𝐝\n━━━━━━━━━━━━━━━\n"
            f"🤖 {bot_name} (@{uname})\n"
            f"🔢 𝐈𝐧𝐬𝐭𝐚𝐧𝐜𝐞 #{10 + len(extra_bot_procs) - 1}"
        )

    # ──── -MYID ────

    elif lower == "-myid":
        u = update.effective_user
        uname_str = f"@{u.username}" if u.username else "𝐍𝐨 𝐔𝐬𝐞𝐫𝐧𝐚𝐦𝐞"
        await update.message.reply_text(
            f"🆔 𝐘𝐎𝐔𝐑 𝐈𝐃\n━━━━━━━━━━━━━━━\n"
            f"🔢 `{u.id}`\n"
            f"📛 {u.first_name or ''} {u.last_name or ''}\n"
            f"🔗 {uname_str}"
        )

    # ──── -MUSIC <SONG> ────

    elif lower.startswith("-music "):
        music_arg = raw[7:].strip()
        if not music_arg:
            await update.message.reply_text("❌ -music <song name>")
            return
        asyncio.create_task(_do_music_download(update, context, music_arg))

    # ──── -TEMPESTVOICE <TEXT> ────

    elif lower.startswith("-tempestvoice "):
        tv_text = raw[14:].strip()
        if not tv_text:
            await update.message.reply_text("❌ -tempestvoice <text>")
            return
        asyncio.create_task(_send_edge_voice(update, context, tv_text, "en-US-GuyNeural", "🔱 𝐓𝐞𝐦𝐩𝐞𝐬𝐭 𝐕𝐨𝐢𝐜𝐞"))

    # ──── -ANIMEVN <TEXT> ────

    elif lower.startswith("-animevn "):
        av_text = raw[9:].strip()
        if not av_text:
            await update.message.reply_text("❌ -animevn <text>")
            return
        asyncio.create_task(_send_edge_voice(update, context, av_text, "ja-JP-NanamiNeural", "🌸 𝐀𝐧𝐢𝐦𝐞 𝐕𝐨𝐢𝐜𝐞"))

    # ──── -AR / -SAR (per-chat 10-bot auto react) ────

    elif lower == "-ar":
        if chat in ar_chats:
            await update.message.reply_text("⚠️ 𝐀𝐮𝐭𝐨 𝐑𝐞𝐚𝐜𝐭 𝐚𝐥𝐫𝐞𝐚𝐝𝐲 𝐚𝐜𝐭𝐢𝐯𝐞 → use -sar to stop")
            return
        ar_chats.add(chat)
        await update.message.reply_text(
            "⚡ 𝐀𝐔𝐓𝐎 𝐑𝐄𝐀𝐂𝐓 𝐀𝐂𝐓𝐈𝐕𝐄\n━━━━━━━━━━━━━━━\n"
            "🎭 𝐀𝐥𝐥 𝟏𝟎 𝐛𝐨𝐭𝐬 𝐰𝐢𝐥𝐥 𝐫𝐞𝐚𝐜𝐭 𝐰𝐢𝐭𝐡 𝐮𝐧𝐢𝐪𝐮𝐞 𝐞𝐦𝐨𝐣𝐢\n"
            f"🎯 𝐄𝐦𝐨𝐣𝐢𝐬 → {'  '.join(AR_EMOJIS)}\n"
            "👉 -𝐬𝐚𝐫 𝐭𝐨 𝐬𝐭𝐨𝐩"
        )

    elif lower == "-sar":
        if chat not in ar_chats:
            await update.message.reply_text("⚠️ 𝐀𝐮𝐭𝐨 𝐑𝐞𝐚𝐜𝐭 𝐢𝐬 𝐧𝐨𝐭 𝐚𝐜𝐭𝐢𝐯𝐞")
            return
        ar_chats.discard(chat)
        await update.message.reply_text("🛑 𝐀𝐮𝐭𝐨 𝐑𝐞𝐚𝐜𝐭 𝐒𝐭𝐨𝐩𝐩𝐞𝐝")

    # ──── -REPLYABHI <TEXT> <COUNT> ────

    elif lower.startswith("-replyabhi "):
        ra_parts = raw.split(None, 2)
        if len(ra_parts) < 3:
            await update.message.reply_text("❌ -ReplyAbhi <text> <count>")
            return
        try:
            ra_count = int(ra_parts[-1])
            ra_text = ra_parts[1] if len(ra_parts) == 3 else " ".join(ra_parts[1:-1])
        except ValueError:
            await update.message.reply_text("❌ 𝐋𝐚𝐬𝐭 𝐚𝐫𝐠 𝐦𝐮𝐬𝐭 𝐛𝐞 𝐚 𝐧𝐮𝐦𝐛𝐞𝐫")
            return
        ra_targets = await get_targets(update, context, "")
        if not ra_targets:
            await update.message.reply_text("❌ 𝐑𝐞𝐩𝐥𝐲 𝐭𝐨 𝐚 𝐦𝐞𝐬𝐬𝐚𝐠𝐞 𝐟𝐢𝐫𝐬𝐭")
            return
        for ra_uid in ra_targets:
            replyabhi_users[ra_uid] = {"text": ra_text, "count": min(ra_count, 100)}
        added_ra = [str(u) for u in ra_targets]
        await update.message.reply_text(f"☄️ 𝐑𝐞𝐩𝐥𝐲𝐀𝐛𝐡𝐢 → `{', '.join(added_ra)}` × `{min(ra_count, 100)}`")

    # ──── -HH / -SHH (heart raid alias) ────

    elif lower == "-hh" or lower.startswith("-hh "):
        hh_parts = raw.split(None, 1)
        context.args = hh_parts[1].split() if len(hh_parts) > 1 else []
        await cmd_hrr(update, context)

    elif lower == "-shh":
        context.args = []
        await cmd_shrr(update, context)

    # ──── -FLAG / -SFLAG (flag raid alias) ────

    elif lower == "-flag" or lower.startswith("-flag "):
        fl_parts = raw.split(None, 1)
        context.args = fl_parts[1].split() if len(fl_parts) > 1 else []
        await cmd_flag(update, context)

    elif lower == "-sflag":
        context.args = []
        await cmd_sflag(update, context)

    # ──── -RR / -SRR (reply raid alias) ────

    elif lower == "-rr" or lower.startswith("-rr "):
        rr_parts = raw.split(None, 1)
        context.args = rr_parts[1].split() if len(rr_parts) > 1 else []
        await cmd_rr(update, context)

    elif lower == "-srr":
        context.args = []
        await cmd_srr(update, context)

    # ──── -SPECIALNC / -SSPECIALNC ────

    elif lower.startswith("-specialnc") and (len(lower) == len("-specialnc") or lower[len("-specialnc")] == " "):
        snc_parts = raw.split(None, 1)
        context.args = snc_parts[1].split() if len(snc_parts) > 1 else []
        await cmd_specialnc(update, context)

    elif lower == "-sspecialnc" or lower.startswith("-sspecialnc "):
        snc_parts = raw.split(None, 1)
        context.args = snc_parts[1].split() if len(snc_parts) > 1 else []
        await cmd_sspecialnc(update, context)

    # ──── !INFO ────

    elif lower.startswith("!info"):
        info_parts = raw.split(None, 1)
        context.args = info_parts[1].split() if len(info_parts) > 1 else []
        await cmd_info(update, context)

    else:
        # ──── GENERIC - AND ! DISPATCHER ────
        # Routes -cmd or !cmd to the matching slash command handler
        # so every /command also works as -command and !command
        parts = raw.split(None, 1)
        cmd_name = parts[0][1:].lower()          # strip the - or !
        args_str = parts[1] if len(parts) > 1 else ""
        context.args = args_str.split() if args_str else []

        DISPATCH = {
            # Admin
            "addadmin":     cmd_addadmin,
            "deladmin":     cmd_deladmin,
            "admins":       cmd_admins,
            # Ban / Kick
            "ban":          cmd_ban,
            "unban":        cmd_unban,
            "banlist":      cmd_banlist,
            "gkick":        cmd_gkick,
            # Warn
            "warn":         cmd_warn,
            "unwarn":       cmd_unwarn,
            "warnlist":     cmd_warnlist,
            # Basic
            "start":        cmd_start,
            "menu":         cmd_menu,
            "ping":         cmd_ping,
            "status":       cmd_status,
            "flip":         cmd_flip,
            "dice":         cmd_dice,
            "info":         cmd_info,
            "copy":         cmd_copy,
            "normal":       cmd_normal,
            # Raid
            "reply":        cmd_reply,
            "sreply":       cmd_sreply,
            "rr":           cmd_rr,
            "srr":          cmd_srr,
            "flag":         cmd_flag,
            "sflag":        cmd_sflag,
            "hrr":          cmd_hrr,
            "shrr":         cmd_shrr,
            "replygod":     cmd_replygod,
            "sgod":         cmd_sgod,
            "replyyabhi":   cmd_replyyabhi,
            "sabhi":        cmd_sabhi,
            # Spray / Spam
            "spray":        cmd_spray,
            "dspray":       cmd_dspray,
            "timespam":     cmd_timespam,
            "stimespam":    cmd_stimespam,
            "timeslide":    cmd_timeslide,
            "stimeslide":   cmd_stimeslide,
            # Mute
            "mute":         cmd_mute,
            "unmute":       cmd_unmute,
            "gmute":        cmd_gmute,
            "gunmute":      cmd_gunmute,
            "mutelist":     cmd_mutelist,
            # Group mod
            "lock":         cmd_lock,
            "unlock":       cmd_unlock,
            "purge":        cmd_purge,
            "kick":         cmd_kick,
            # Auto react / FastGC
            "ar":           cmd_ar,
            "sar":          cmd_sar,
            "fastgc":       cmd_fastgc,
            # Special NC
            "specialnc":    cmd_specialnc,
            "sspecialnc":   cmd_sspecialnc,
            # Features
            "adfeatures":   cmd_adfeatures,
            "features":     cmd_features,
            # Notes
            "notesadd":     cmd_notesadd,
            "noteslist":    cmd_noteslist,
            "notesdelete":  cmd_notesdelete,
            # Banner
            "banner":       cmd_banner,
            "rembanner":    cmd_rembanner,
            # Tools
            "tts":          cmd_tts,
            "qrcode":       cmd_qrcode,
            "fancy":        cmd_fancy,
            "style":        cmd_style,
            "emoji":        cmd_emoji,
            "calc":         cmd_calc,
            "weather":      cmd_weather,
            "ip":           cmd_ip,
            "short":        cmd_short,
            "song":         cmd_song,
            "music":        cmd_song,
            "addbots":      cmd_addbots,
            "mutelist":     cmd_mutelist,
            "myid":         lambda u, c: u.message.reply_text(
                f"🆔 𝐘𝐎𝐔𝐑 𝐈𝐃\n━━━━━━━━━━━━━━━\n🔢 `{u.effective_user.id}`\n"
                f"🔗 {'@'+u.effective_user.username if u.effective_user.username else 'NoUsername'}"
            ),
        }

        handler = DISPATCH.get(cmd_name)
        if handler:
            _prefix_preauth.add(uid)
            try:
                await handler(update, context)
            except Exception as e:
                print(f"[PREFIX_DISPATCH_ERR] -{cmd_name}: {e}")
                try:
                    await update.message.reply_text(f"⚠️ 𝐄𝐫𝐫𝐨𝐫 → `{str(e)[:80]}`")
                except Exception:
                    pass
            finally:
                _prefix_preauth.discard(uid)


# ────────────────────────────────────────────────
#                   AUTO HANDLER
# ────────────────────────────────────────────────

async def auto_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user:
        return

    sender = update.effective_user.id
    chat = update.effective_chat.id
    msg = update.message

    if sender == context.bot.id:
        return

    # ── GLOBAL BAN ENGINE ──
    if sender in global_banned and not is_admin(sender):
        try:
            await context.bot.ban_chat_member(chat, sender)
        except Exception:
            pass
        try:
            await msg.delete()
        except Exception:
            pass
        return

    # ── MUTE ENGINE ──
    if sender in global_muted or sender in muted_users:
        try:
            await msg.delete()
        except Exception:
            pass
        return

    # ── GROUP LOCK ENGINE ──
    if chat in group_locks and not is_admin(sender):
        try:
            await msg.delete()
        except Exception:
            pass
        return

    # ── AUTO REACT (global single emoji) ──
    if auto_react_emoji:
        try:
            await context.bot.set_message_reaction(
                chat,
                msg.message_id,
                reaction=[ReactionTypeEmoji(emoji=auto_react_emoji)],
            )
        except Exception:
            pass

    # ── AR (per-chat 10-bot react: each bot reacts with its own emoji on sudo msgs) ──
    if chat in ar_chats and is_admin(sender):
        ar_emoji = AR_EMOJIS[BOT_INDEX % len(AR_EMOJIS)]
        try:
            await context.bot.set_message_reaction(
                chat,
                msg.message_id,
                reaction=[ReactionTypeEmoji(emoji=ar_emoji)],
            )
        except Exception:
            pass

    # ── SPECIAL NC ──
    if sender in special_nc:
        data = special_nc[sender]
        if data.get("chat_id") == chat or True:
            nickname = data.get("nickname", "")
            idx = special_nc_index.get(sender, 0)
            nc_text = SPECIAL_NC_TEXTS[idx % len(SPECIAL_NC_TEXTS)]
            fancy_name = to_fancy(nickname, idx % 10)
            user_link = f"[{fancy_name}](tg://user?id={sender})"
            special_nc_index[sender] = idx + 1
            try:
                await msg.reply_text(
                    f"{nc_text}\n━━━━━━━━━━━━━━━\n👑 {user_link} 👑\n━━━━━━━━━━━━━━━",
                    parse_mode=ParseMode.MARKDOWN
                )
            except Exception:
                pass

    # ── CUSTOM FEATURES ──
    text_lower = (msg.text or "").lower().strip()
    if text_lower and text_lower in custom_features:
        try:
            await msg.reply_text(custom_features[text_lower])
        except Exception:
            pass

    # ── RAID ENGINES ──
    try:
        if sender in reply_users:
            await msg.reply_text(random.choice(reply_list))

        if sender in replygod_users:
            for _ in range(3):
                await msg.reply_text(random.choice(reply_texts))
                await asyncio.sleep(0.5)

        if sender in flag_users:
            await msg.reply_text(random.choice(flag_texts))

        if sender in hrr_users:
            await msg.reply_text(random.choice(heart_replies))

        if sender in rr_users:
            bot_msg = await msg.reply_text(random.choice(fun_texts))
            try:
                await context.bot.set_message_reaction(
                    chat, bot_msg.message_id,
                    reaction=[ReactionTypeEmoji(emoji="🤣")],
                )
            except Exception:
                pass

        if sender in replyabhi_users:
            data = replyabhi_users.get(sender)
            if data:
                count = int(data.get("count", 0))
                text_val = data.get("text", "")
                if count > 0:
                    await msg.reply_text(text_val)
                    data["count"] = count - 1
                else:
                    replyabhi_users.pop(sender, None)

    except Exception as e:
        print(f"[AUTO_HANDLER_ERR] {e}")


# ────────────────────────────────────────────────
#              DISTRIBUTED ABHISLIDE POLLER
# ────────────────────────────────────────────────

async def _abhislide_poller(app):
    """Runs inside every bot process. Each bot sends only when it's its turn."""
    while True:
        try:
            if os.path.exists(ABHISLIDE_STATE_FILE):
                with open(ABHISLIDE_STATE_FILE) as _f:
                    try:
                        snap = json.load(_f)
                    except Exception:
                        snap = {}
                for chat_id_str, info in list(snap.items()):
                    if not info.get("active"):
                        continue
                    result = _as_claim(chat_id_str)
                    if result is None:
                        continue
                    msg_idx, name = result
                    slide_text = ABHISLIDE_TEXTS[msg_idx]
                    from zoneinfo import ZoneInfo
                    now_time = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%I:%M %p")
                    msg_out = slide_text.replace("{name}", name).replace("{time}", now_time)
                    try:
                        await app.bot.send_message(int(chat_id_str), msg_out)
                    except Exception:
                        pass
        except Exception:
            pass
        await asyncio.sleep(_as_get_delay() / 1000)


# ────────────────────────────────────────────────
#                   MAIN
# ────────────────────────────────────────────────

def main():
    if not BOT_TOKEN:
        print("❌ BOT_TOKEN not set! Add it to environment variables.")
        return

    async def _on_startup(application):
        asyncio.create_task(_abhislide_poller(application))

    app = Application.builder().token(BOT_TOKEN).post_init(_on_startup).build()

    # Admin
    app.add_handler(CommandHandler("addadmin", cmd_addadmin))
    app.add_handler(CommandHandler("deladmin", cmd_deladmin))
    app.add_handler(CommandHandler("admins", cmd_admins))

    # Ban / Kick
    app.add_handler(CommandHandler("ban", cmd_ban))
    app.add_handler(CommandHandler("unban", cmd_unban))
    app.add_handler(CommandHandler("banlist", cmd_banlist))
    app.add_handler(CommandHandler("gkick", cmd_gkick))

    # Warn
    app.add_handler(CommandHandler("warn", cmd_warn))
    app.add_handler(CommandHandler("unwarn", cmd_unwarn))
    app.add_handler(CommandHandler("warnlist", cmd_warnlist))

    # Basic
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("menu", cmd_menu))
    app.add_handler(CommandHandler("ping", cmd_ping))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(CommandHandler("flip", cmd_flip))
    app.add_handler(CommandHandler("dice", cmd_dice))
    app.add_handler(CommandHandler("info", cmd_info))

    # Raid
    app.add_handler(CommandHandler("reply", cmd_reply))
    app.add_handler(CommandHandler("sreply", cmd_sreply))
    app.add_handler(CommandHandler("rr", cmd_rr))
    app.add_handler(CommandHandler("srr", cmd_srr))
    app.add_handler(CommandHandler("flag", cmd_flag))
    app.add_handler(CommandHandler("sflag", cmd_sflag))
    app.add_handler(CommandHandler("hrr", cmd_hrr))
    app.add_handler(CommandHandler("shrr", cmd_shrr))
    app.add_handler(CommandHandler("replygod", cmd_replygod))
    app.add_handler(CommandHandler("sgod", cmd_sgod))
    app.add_handler(CommandHandler("replyyabhi", cmd_replyyabhi))
    app.add_handler(CommandHandler("sabhi", cmd_sabhi))

    # Spray / Spam
    app.add_handler(CommandHandler("spray", cmd_spray))
    app.add_handler(CommandHandler("dspray", cmd_dspray))
    app.add_handler(CommandHandler("timespam", cmd_timespam))
    app.add_handler(CommandHandler("stimespam", cmd_stimespam))
    app.add_handler(CommandHandler("timeslide", cmd_timeslide))
    app.add_handler(CommandHandler("stimeslide", cmd_stimeslide))

    # Mute
    app.add_handler(CommandHandler("mute", cmd_mute))
    app.add_handler(CommandHandler("unmute", cmd_unmute))
    app.add_handler(CommandHandler("gmute", cmd_gmute))
    app.add_handler(CommandHandler("gunmute", cmd_gunmute))
    app.add_handler(CommandHandler("mutelist", cmd_mutelist))

    # Group mod
    app.add_handler(CommandHandler("lock", cmd_lock))
    app.add_handler(CommandHandler("unlock", cmd_unlock))
    app.add_handler(CommandHandler("purge", cmd_purge))
    app.add_handler(CommandHandler("kick", cmd_kick))

    # Auto
    app.add_handler(CommandHandler("ar", cmd_ar))
    app.add_handler(CommandHandler("sar", cmd_sar))
    app.add_handler(CommandHandler("fastgc", cmd_fastgc))

    # Special NC & Features
    app.add_handler(CommandHandler("specialnc", cmd_specialnc))
    app.add_handler(CommandHandler("sspecialnc", cmd_sspecialnc))
    app.add_handler(CommandHandler("adfeatures", cmd_adfeatures))
    app.add_handler(CommandHandler("features", cmd_features))

    # Notes
    app.add_handler(CommandHandler("notesadd", cmd_notesadd))
    app.add_handler(CommandHandler("noteslist", cmd_noteslist))
    app.add_handler(CommandHandler("notesdelete", cmd_notesdelete))

    # Banner
    app.add_handler(CommandHandler("banner", cmd_banner))
    app.add_handler(CommandHandler("rembanner", cmd_rembanner))

    # Tools
    app.add_handler(CommandHandler("tts", cmd_tts))
    app.add_handler(CommandHandler("qrcode", cmd_qrcode))
    app.add_handler(CommandHandler("fancy", cmd_fancy))
    app.add_handler(CommandHandler("style", cmd_style))
    app.add_handler(CommandHandler("emoji", cmd_emoji))
    app.add_handler(CommandHandler("calc", cmd_calc))
    app.add_handler(CommandHandler("weather", cmd_weather))
    app.add_handler(CommandHandler("ip", cmd_ip))
    app.add_handler(CommandHandler("short", cmd_short))
    app.add_handler(CommandHandler("song", cmd_song))
    app.add_handler(CommandHandler("copy", cmd_copy))
    app.add_handler(CommandHandler("normal", cmd_normal))
    app.add_handler(CommandHandler("addbots", cmd_addbots))

    # Prefix (!/-) handler — runs before generic auto_handler
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND & (
            filters.Regex(r"^!") | filters.Regex(r"^-")
        ),
        prefix_handler
    ))

    # Auto handler (mute, react, raids, features) — last
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, auto_handler))

    # Global error handler — surfaces silent crashes to console
    async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
        import traceback
        err = context.error
        tb = "".join(traceback.format_exception(type(err), err, err.__traceback__))
        print(f"[BOT_ERROR] {err}\n{tb}")

    app.add_error_handler(error_handler)

    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("🤖 ABHI GOD BOT STARTED")
    print(f"👑 Owner ID → {OWNER_ID}")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
