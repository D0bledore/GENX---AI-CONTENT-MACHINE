#!/usr/bin/env python3
"""
ElevenLabs — Darija voiceover for Al-Farasha Gen X brand intro (Facebook).
Target audience: Gen X Moroccans on Facebook.
Run:  python3 genx_audio.py
List: python3 genx_audio.py --list-voices
"""

import os
import sys
import random
import requests
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

API_KEY = os.getenv("ELEVENLABS_API_KEY")
AUDIO_DIR = Path(__file__).parent.parent / "audio"
AUDIO_DIR.mkdir(exist_ok=True)

VOICE_ID = "pqHfZKP75CvOlQylNhV4"  # Arabic-capable voice
COPY_DIR = Path(__file__).parent.parent / "copy"
DEFAULT_SCRIPT = COPY_DIR / "genx_01.txt"

WORD_LIST = [
    "amber", "cedar", "dune", "ember", "falcon",
    "grove", "haven", "indigo", "jasper", "kite",
    "lemon", "maple", "nectar", "oasis", "prism",
    "quartz", "raven", "sage", "terra", "umbra",
    "velvet", "walnut", "xenon", "yarrow", "zenith",
    "basalt", "cobalt", "drift", "flint", "gust",
]


def make_filename() -> str:
    day = datetime.now().strftime("%d-%m")
    word = random.choice(WORD_LIST)
    return f"{day}-{word}.mp3"


def generate_voiceover(text: str, output_file: str = None) -> Path:
    if output_file is None:
        output_file = make_filename()
    out_path = AUDIO_DIR / output_file
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
    headers = {
        "xi-api-key": API_KEY,
        "Content-Type": "application/json",
    }
    body = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.65,
            "similarity_boost": 0.80,
            "style": 0.35,
            "use_speaker_boost": True,
        },
    }
    resp = requests.post(url, headers=headers, json=body)
    resp.raise_for_status()
    with open(out_path, "wb") as f:
        f.write(resp.content)
    print(f"Voiceover saved: {out_path}")
    return out_path


def list_voices():
    headers = {"xi-api-key": API_KEY}
    resp = requests.get("https://api.elevenlabs.io/v1/voices", headers=headers)
    resp.raise_for_status()
    voices = resp.json()["voices"]
    for v in voices:
        labels = v.get("labels", {})
        print(f"{v['voice_id']} | {v['name']} | {labels}")


if __name__ == "__main__":
    if not API_KEY:
        print("Missing ELEVENLABS_API_KEY in .env")
        sys.exit(1)

    if "--list-voices" in sys.argv:
        list_voices()
    else:
        script_path = DEFAULT_SCRIPT
        if "--script" in sys.argv:
            idx = sys.argv.index("--script")
            script_path = Path(sys.argv[idx + 1])
        if not script_path.exists():
            print(f"Script file not found: {script_path}")
            sys.exit(1)
        text = script_path.read_text(encoding="utf-8").strip()
        print(f"Using script: {script_path}")
        generate_voiceover(text)
