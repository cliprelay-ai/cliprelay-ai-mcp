"""Generate one Seedream 5.5 packshot per product, sequentially."""
import argparse
import base64
import hashlib
import io
import os
from pathlib import Path
import tempfile
from urllib.parse import urljoin

import requests
from PIL import Image

URL = "https://cliprelayai.com/v1/images/generations"


def generate(key, prompt):
    response = requests.post(
        URL, headers={"Authorization": f"Bearer {key}"}, timeout=(10, 300),
        allow_redirects=False, json={
            "model": "seedream-5.5", "prompt": prompt, "n": 1,
            "size": "1:1", "resolution": "1K", "response_format": "url",
        },
    )
    response.raise_for_status()
    item = response.json()["data"][0]
    if item.get("b64_json"):
        return base64.b64decode(item["b64_json"], validate=True)
    url = urljoin(URL, item["url"])
    if not url.startswith("https://"):
        raise ValueError("Expected HTTPS")
    media = requests.get(url, timeout=(10, 90))
    media.raise_for_status()
    return media.content


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("products", nargs="*", default=["amber perfume bottle", "blue travel mug"])
    parser.add_argument("--out", type=Path, default=Path("packshots"))
    args = parser.parse_args()
    key = os.getenv("CLIPRELAY_API_KEY", "").strip()
    if not key or key == "sk-your-cliprelay-api-key":
        parser.error("Set CLIPRELAY_API_KEY.")
    if any(not p.strip() for p in args.products):
        parser.error("Empty product description.")
    args.out.mkdir(parents=True, exist_ok=True)
    for product in args.products:
        prompt = (f"Studio product photo of {product.strip()}, centered on white, "
                  "soft shadow, crisp details, no text or watermark.")
        name = hashlib.sha256(prompt.encode()).hexdigest()[:16]
        target = args.out / f"{name}.png"
        if target.is_file():
            print(f"Skipping {target}")
            continue
        print(f"{product} -> {target}", flush=True)
        # Leave the marker on failure so a restart cannot silently repeat a paid POST.
        marker = target.with_suffix(".pending")
        if marker.exists():
            raise SystemExit(f"Check request history before removing {marker}.")
        marker.touch(exist_ok=False)
        try:
            with tempfile.TemporaryDirectory(dir=args.out) as tmp:
                part = Path(tmp) / "image.png"
                with Image.open(io.BytesIO(generate(key, prompt))) as image:
                    image.convert("RGBA").save(part)
                part.replace(target)
            marker.unlink()
        except (requests.RequestException, OSError, ValueError, KeyError, IndexError) as exc:
            code = getattr(getattr(exc, "response", None), "status_code", "")
            raise SystemExit(f"{type(exc).__name__} {code}. Check history before removing {marker}.") from None


if __name__ == "__main__":
    main()
