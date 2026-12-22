"""Fail if the dev container's ESPHome image tag differs from esphome in uv.lock."""

import re
import sys
import tomllib
from pathlib import Path

root = Path(__file__).resolve().parent.parent

lock = tomllib.loads((root / "uv.lock").read_text(encoding="utf-8"))
locked = next(p["version"] for p in lock["package"] if p["name"] == "esphome")

devcontainer = (root / ".devcontainer" / "devcontainer.json").read_text(encoding="utf-8")
match = re.search(r'"image":\s*"ghcr\.io/esphome/esphome:([^"]+)"', devcontainer)
if not match:
    sys.exit("devcontainer.json: no ghcr.io/esphome/esphome image found")

if match[1] != locked:
    sys.exit(f"devcontainer.json image is esphome {match[1]}, uv.lock has {locked}")
