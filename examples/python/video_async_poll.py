"""Submit once, or resume a known task with --task-id."""
import argparse
import os
from pathlib import Path
import tempfile
import time
from urllib.parse import quote, urljoin

import requests

URL = "https://cliprelayai.com/v1/video/generations"


def download(url, output):
    url = urljoin(URL, url)
    if not url.startswith("https://"):
        raise SystemExit("Expected an HTTPS video URL.")
    # Signed media URLs do not need the API key.
    with requests.get(url, stream=True, timeout=(10, 90)) as response:
        response.raise_for_status()
        with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
            part = Path(tmp) / "video.part"
            with part.open("wb") as f:
                for chunk in response.iter_content(1024 * 1024):
                    f.write(chunk)
            with part.open("rb") as f:
                if f.read(8)[4:] != b"ftyp":
                    raise SystemExit("Unexpected video format. Check the task before retrying.")
            os.link(part, output)  # Publish only a complete file, without overwriting.


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prompt", default="Slow orbit around a ceramic vase in warm sunlight.")
    mode.add_argument("--task-id")
    parser.add_argument("--out", type=Path, default=Path("video.mp4"))
    args = parser.parse_args()
    key = os.getenv("CLIPRELAY_API_KEY", "").strip()
    if not key or key == "sk-your-cliprelay-api-key":
        parser.error("Set CLIPRELAY_API_KEY.")
    if args.out.exists() or not args.out.parent.is_dir():
        parser.error("Choose a new output path in an existing directory.")
    headers = {"Authorization": f"Bearer {key}"}
    task = args.task_id
    if task is None:
        response = requests.post(URL, headers=headers, timeout=(10, 180),
                                 allow_redirects=False, json={
                                     "model": "seedance-2.5", "prompt": args.prompt,
                                     "duration": 5, "resolution": "480p", "aspect_ratio": "16:9",
                                 })
        response.raise_for_status()
        task = response.json().get("task_id")
    if not task or task in (".", ".."):
        raise SystemExit("Missing or invalid task ID. Check request history before resubmitting.")
    print(f"Task ID: {task}", flush=True)
    deadline = time.monotonic() + 1800
    while time.monotonic() < deadline:
        response = requests.get(f"{URL}/{quote(task, safe='')}", headers=headers,
                                timeout=(10, 60), allow_redirects=False)
        if response.status_code == 429 or response.status_code >= 500:
            time.sleep(30)
            continue
        response.raise_for_status()
        job = response.json()
        status = job["status"]
        if status == "completed":
            download(job.get("video_url") or job["url"], args.out)
            print(f"Saved {args.out}")
            return
        if status not in ("queued", "pending", "in_progress"):
            raise SystemExit(f"Task stopped: {status}")
        time.sleep(15)
    raise SystemExit("Polling timed out. Resume with --task-id.")


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, KeyError, OSError) as exc:
        code = getattr(getattr(exc, "response", None), "status_code", "")
        raise SystemExit(f"{type(exc).__name__} {code}. Resume by ID or check request history.") from None
