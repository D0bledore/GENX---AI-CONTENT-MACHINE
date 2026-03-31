#!/usr/bin/env python3
"""
Kling AI — text-to-video for Al-Farasha Gen X brand intro (Facebook).
Cinematic Moroccan nostalgia montage targeting Gen X.
Model: kling-v1-5 | Mode: pro | Duration: 5s | Aspect: 9:16
Run:    nohup python3 genx_video.py &
Status: python3 genx_video.py --status
"""

import os
import sys
import time
import json
import base64
import hmac
import hashlib
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

ACCESS_KEY = os.getenv("KLING_ACCESS_KEY")
SECRET_KEY = os.getenv("KLING_SECRET_KEY")
BASE_URL = "https://api.klingai.com"
OUTPUT_DIR = Path(__file__).parent.parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)
PROGRESS_FILE = OUTPUT_DIR / "genx_progress.json"

PROMPT = (
    "A cinematic nostalgic montage evoking 1980s Morocco: "
    "a golden butterfly emerging from the arched doorway of an ancient medina at sunset, "
    "old city walls bathed in warm amber light, traditional Moroccan lanterns glowing, "
    "a cheering football stadium crowd in vintage style, "
    "an oud resting against a tiled wall with sound waves shimmering in the air, "
    "children studying under argan trees in soft afternoon light. "
    "All elements dissolve into a glowing golden butterfly rising upward. "
    "Nostalgic film grain, warm saffron and terracotta tones, cinematic slow motion, "
    "dreamlike atmosphere. Vertical format. Camera static."
)

NEGATIVE_PROMPT = (
    "modern buildings, smartphones, tourists, western clothing, "
    "camera movement, shaky, blurry, dark, cold colors, "
    "text, logos, watermarks, horror, ugly, low quality"
)


def save_progress(state: dict):
    state["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(PROGRESS_FILE, "w") as f:
        json.dump(state, f, indent=2)


def show_status():
    if not PROGRESS_FILE.exists():
        print("No progress file found. Has the job been started?")
        return
    with open(PROGRESS_FILE) as f:
        data = json.load(f)
    print(json.dumps(data, indent=2))


def generate_token(expiry: int = 1800) -> str:
    header = base64.urlsafe_b64encode(
        json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode()
    ).rstrip(b"=").decode()

    payload = base64.urlsafe_b64encode(
        json.dumps({
            "iss": ACCESS_KEY,
            "exp": int(time.time()) + expiry,
            "nbf": int(time.time()) - 300,
        }, separators=(",", ":")).encode()
    ).rstrip(b"=").decode()

    signing_input = f"{header}.{payload}"
    signature = base64.urlsafe_b64encode(
        hmac.new(SECRET_KEY.encode(), signing_input.encode(), hashlib.sha256).digest()
    ).rstrip(b"=").decode()

    return f"{signing_input}.{signature}"


def submit_job() -> str:
    save_progress({"status": "submitting", "task_id": None, "video_url": None, "video_path": None})

    token = generate_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    body = {
        "model_name": "kling-v1-5",
        "prompt": PROMPT,
        "negative_prompt": NEGATIVE_PROMPT,
        "cfg_scale": 0.5,
        "mode": "pro",
        "duration": "5",
        "aspect_ratio": "9:16",
    }
    resp = requests.post(f"{BASE_URL}/v1/videos/text2video", headers=headers, json=body)
    if not resp.ok:
        print(f"API error {resp.status_code}: {resp.text}")
        resp.raise_for_status()
    data = resp.json()
    task_id = data["data"]["task_id"]
    save_progress({"status": "submitted", "task_id": task_id, "elapsed_seconds": 0, "video_url": None, "video_path": None})
    print(f"Task ID: {task_id}")
    return task_id


def poll_job(task_id: str, interval: int = 10, timeout: int = 600) -> str:
    start = time.time()
    while time.time() - start < timeout:
        token = generate_token()
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get(
            f"{BASE_URL}/v1/videos/text2video/{task_id}", headers=headers
        )
        resp.raise_for_status()
        data = resp.json()
        status = data["data"]["task_status"]
        elapsed = int(time.time() - start)
        print(f"[{elapsed}s] Status: {status}")
        save_progress({"status": status, "task_id": task_id, "elapsed_seconds": elapsed, "video_url": None, "video_path": None})

        if status == "succeed":
            url = data["data"]["task_result"]["videos"][0]["url"]
            save_progress({"status": "downloading", "task_id": task_id, "elapsed_seconds": elapsed, "video_url": url, "video_path": None})
            return url
        elif status == "failed":
            save_progress({"status": "failed", "task_id": task_id, "error": data})
            sys.exit(1)

        time.sleep(interval)

    save_progress({"status": "timeout", "task_id": task_id})
    sys.exit(1)


def download_video(url: str, filename: str = "genx_raw.mp4") -> Path:
    out_path = OUTPUT_DIR / filename
    print(f"Downloading to {out_path} ...")
    resp = requests.get(url, stream=True)
    resp.raise_for_status()
    with open(out_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
    save_progress({"status": "done", "video_path": str(out_path)})
    print("Download complete.")
    return out_path


if __name__ == "__main__":
    if "--status" in sys.argv:
        show_status()
        sys.exit(0)

    if not ACCESS_KEY or not SECRET_KEY:
        print("Missing KLING_ACCESS_KEY or KLING_SECRET_KEY in .env")
        sys.exit(1)

    task_id = submit_job()
    video_url = poll_job(task_id)
    video_path = download_video(video_url)
    print(f"\nVideo saved: {video_path}")
