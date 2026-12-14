# -*- coding: utf-8 -*-
"""
ROYAL BR RANK GLORY — Non-Active & Fast Guest Account Generator
Integrated from Guest Generator reference for ROYAL Web System.
Default: 4 accounts, ROYAL prefix, Non-Active mode.
"""

import hmac
import hashlib
import re
import requests
import string
import random
import json
import time
import os
import sys
import uuid
import threading
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Optional, List, Any, Tuple
from urllib.parse import quote

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import urllib3
import socket

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
try:
    import urllib3.util.connection as _u3_conn
    _u3_conn.allowed_gai_family = lambda: socket.AF_INET
except Exception:
    pass

# ==================== CONFIG ====================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ACCOUNTS_FILE = os.path.join(CURRENT_DIR, "accounts.json")


class Config:
    ACCOUNTS_FILE = ACCOUNTS_FILE
    API_HEX_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    API_SECRET_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"

    AES_KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
    AES_IV = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])

    CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    APP_ID = 100067
    RELEASE_VER = "OB55"
    GAME_VERSION = "1.132.21"
    GAME_VERSION_CODE = "2019121229"
    GA_SV = "1794926872"
    UNITY_VERSION = "2018.4.12f1"

    URL_GUEST_REGISTER = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
    URL_TOKEN_GRANT = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
    URL_MAJOR_LOGIN = "https://loginbp.ppmainecoonghj.com/MajorLogin"

def build_login_and_data_payloads(
    access_token: str, open_id: str, platform: Any, game_version: str,
    lang_code: str = "en", region: str = "BD", client_ip: Optional[str] = None,
    device_id: Optional[str] = None, device_profile: Optional[Dict[str, Any]] = None
) -> Tuple[bytes, bytes]:
    device_id = device_id or f"Google|{uuid.uuid4()}"
    plat_str = str(platform)
    plat_int = int(platform) if str(platform).isdigit() else 4
    now_str_val = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    reg_upper = region.upper()
    if not client_ip or client_ip == "direct":
        ip_pool = REGIONAL_IPS.get(reg_upper, REGIONAL_IPS["BD"])
        client_ip = random.choice(ip_pool)

    major_login = dict(_REAL_CLIENT_PROFILE)
    area_city, area_state = random.choice(REGIONAL_AREAS.get(reg_upper, REGIONAL_AREAS["BD"]))
    major_login[90] = area_city
    major_login[91] = area_state
    major_login[107] = _VERCFG_SIGN_CACHE.get(reg_upper, DEFAULT_VERCFG_SIGN)
    if isinstance(device_profile, dict):
        if device_profile.get("system_software"): major_login[8] = str(device_profile["system_software"])
        if device_profile.get("gpu_renderer"): major_login[17] = str(device_profile["gpu_renderer"])
        if device_profile.get("gpu_version"): major_login[18] = str(device_profile["gpu_version"])
        if device_profile.get("model"): major_login[25] = str(device_profile["model"])
    major_login.update({
        3:   now_str_val,
        4:   "free fire",
        5:   1 if plat_str in ("1", "4") else plat_int,
        7:   str(game_version),
        11:  "WIFI",
        19:  device_id,
        20:  client_ip,
        21:  lang_code,
        22:  str(open_id),
        23:  plat_str,
        26:  reg_upper,
        29:  str(access_token),
        30:  1,
        42:  "WIFI",
        73:  2,
        76:  1,
        78:  3,
        79:  2,
        81:  "64",
        83:  "2019121229",
        85:  3,
        86:  "OpenGLES2",
        87:  4095,
        88:  plat_int,
        92:  random.randint(5000, 9000),
        93:  "android",
        95:  111207,
        97:  1,
        98:  1,
        99:  plat_str,
        100: plat_str,
        102: _FIELD_102_BYTES,
    })

    get_login_data = dict(major_login)
    get_login_data[99] = "0"
    get_login_data[103] = 1

    cipher1 = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
    enc_ml = cipher1.encrypt(pad(create_proto(major_login), AES.block_size))

    cipher2 = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
    enc_ld = cipher2.encrypt(pad(create_proto(get_login_data), AES.block_size))

    return enc_ml, enc_ld


