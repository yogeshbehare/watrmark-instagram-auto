"""Render a dated Watrmark post and publish it through Meta's Instagram API."""
import json
import hashlib
from io import BytesIO
from urllib.parse import urlsplit
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
API = "https://graph.facebook.com/v27.0"
INDIA = ZoneInfo("Asia/Kolkata")
PALETTES = [
    ("#F5F1E8", "#142F32", "#E26A46"),
    ("#E8F1EB", "#153F38", "#C16343"),
    ("#F4E8E3", "#49363C", "#208078"),
    ("#E8ECEF", "#203C4C", "#DF8150"),
]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def post_day():
    day = os.getenv("POST_DATE") or datetime.now(INDIA).strftime("%Y-%m-%d")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
        raise ValueError("POST_DATE must be YYYY-MM-DD")
    datetime.strptime(day, "%Y-%m-%d")
    return day


def load_content(day):
    path = ROOT / "content" / f"{day}.json"
    if not path.exists():
        print(f"No reviewed content for {day}; skipping safely.")
        return None
    post = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(post, dict):
        raise ValueError("Post must be an object")
    if ("photos" in post) == ("slides" in post):
        raise ValueError("Use exactly one of photos or slides")
    if "photos" in post:
        photos = post["photos"]
        if not isinstance(photos, list) or not 1 <= len(photos) <= 10:
            raise ValueError("Post needs 1–10 photos")
        for photo in photos:
            if not isinstance(photo, dict):
                raise ValueError("Photo must be an object")
            validate_photo(photo)
    else:
        slides = post.get("slides")
        if not isinstance(slides, list) or not 1 <= len(slides) <= 10:
            raise ValueError("Post needs 1–10 slides")
        for slide in slides:
            if not isinstance(slide, dict) or not all(isinstance(slide.get(k), str) and slide[k].strip() for k in ("eyebrow", "headline", "body")):
                raise ValueError("Each slide needs eyebrow, headline, body text")
            if any(len(slide[k]) > limit for k, limit in (("eyebrow", 55), ("headline", 105), ("body", 190))):
                raise ValueError("Slide text is too long")
    if not isinstance(post.get("caption"), str) or not post["caption"].strip() or "#" in post["caption"] or len(post["caption"]) > 1300:
        raise ValueError("Caption is missing or too long")
    tags = post.get("hashtags", [])
    if not isinstance(tags, list) or len(tags) > 5 or any(not isinstance(t, str) or not re.fullmatch(r"#[A-Za-z0-9_]+", t) for t in tags):
        raise ValueError("Use at most five valid hashtags")
    branded_tags = ["#watrmark", "#printyourmark"]
    relevant = [tag for tag in tags if tag.lower() not in branded_tags]
    post["hashtags"] = branded_tags + relevant[:3]
    return post


def media_items(post):
    return post["photos"] if "photos" in post else post["slides"]


def validate_photo(photo):
    url = photo.get("url", "")
    if not isinstance(url, str):
        raise ValueError("Photo URL must be text")
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or parsed.netloc != "watrmark.com"
            or not re.fullmatch(r"/product-images/amazon-gallery/[A-Za-z0-9+_-]+\.jpg", parsed.path)
            or parsed.query or parsed.fragment):
        raise ValueError("Photo must be an approved Watrmark listing JPEG")
    if not isinstance(photo.get("sha256"), str) or not re.fullmatch(r"[a-f0-9]{64}", photo["sha256"]):
        raise ValueError("Photo needs its reviewed SHA-256 checksum")
    if not isinstance(photo.get("alt"), str) or not 1 <= len(photo["alt"].strip()) <= 1000:
        raise ValueError("Photo needs descriptive alt text")


def copy_photo(photo, dest):
    """Snapshot the reviewed JPEG unchanged; never fall back to a text card."""
    validate_photo(photo)
    try:
        with requests.get(photo["url"], timeout=30, allow_redirects=False, stream=True) as response:
            if response.status_code != 200:
                raise RuntimeError("Approved product photo is unavailable")
            data = bytearray()
            for chunk in response.iter_content(65536):
                data.extend(chunk)
                if len(data) > 8_000_000:
                    raise ValueError("Product photo exceeds 8 MB")
    except requests.RequestException:
        raise RuntimeError("Product photo download failed") from None
    if hashlib.sha256(data).hexdigest() != photo["sha256"]:
        raise ValueError("Product photo changed; review the image before publishing")
    with Image.open(BytesIO(data)) as image:
        image.load()
        width, height = image.size
        if (image.format != "JPEG" or image.mode != "RGB" or not 320 <= width <= 1440
                or not 0.8 <= width / height <= 1.91):
            raise ValueError("Product photo is not an Instagram-compatible RGB JPEG")
    dest.write_bytes(data)


def line_wrap(draw, text, font, width):
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        line = ""
        for word in words:
            if draw.textlength(word, font=font) > width:
                raise ValueError("Word is too wide for card")
            candidate = f"{line} {word}".strip()
            if draw.textbbox((0, 0), candidate, font=font)[2] <= width:
                line = candidate
            else:
                if line:
                    lines.append(line)
                line = word
        lines.append(line)
    return lines


def render(slide, index, total, dest):
    bg, ink, accent = PALETTES[(index - 1) % len(PALETTES)]
    im = Image.new("RGB", (1080, 1350), bg)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((58, 58, 1022, 1292), radius=42, outline=ink, width=3)
    d.ellipse((810, -115, 1180, 255), fill=accent)
    d.ellipse((-120, 1120, 180, 1420), outline=accent, width=13)
    d.rectangle((102, 286, 219, 300), fill=accent)
    label = slide["eyebrow"].upper()
    label_font = ImageFont.truetype(FONT_BOLD, 27)
    if len(label.splitlines()) != 1 or d.textlength(label, font=label_font) > 690:
        raise ValueError("Eyebrow does not fit")
    d.text((102, 135), label, font=label_font, fill=ink)
    title_font = ImageFont.truetype(FONT_BOLD, 66)
    title_lines = line_wrap(d, slide["headline"], title_font, 840)
    if len(title_lines) > 6:
        raise ValueError("Headline needs fewer words to fit")
    y = 350
    for line in title_lines:
        d.text((102, y), line, font=title_font, fill=ink)
        y += 90
    body_font = ImageFont.truetype(FONT, 34)
    body_y = max(915, y + 65)
    body_lines = line_wrap(d, slide["body"], body_font, 845)
    if body_y + len(body_lines) * 54 > 1170:
        raise ValueError("Body text needs fewer words to fit")
    for line in body_lines:
        d.text((102, body_y), line, font=body_font, fill=ink)
        body_y += 54
    d.line((102, 1210, 978, 1210), fill=ink, width=2)
    d.text((102, 1232), "CUSTOM PRINTING  •  MUMBAI", font=ImageFont.truetype(FONT_BOLD, 20), fill=ink)
    d.text((900, 1232), f"{index:02}/{total:02}", font=ImageFont.truetype(FONT_BOLD, 20), fill=ink)
    im.save(dest, "JPEG", quality=90, optimize=True)


def caption(post):
    contact = "📱 +91 95949 82306\n✉️ info.watrmark@gmail.com\n🌐 watrmark.com"
    value = post["caption"].strip() + "\n\n" + contact + "\n\n" + " ".join(post.get("hashtags", []))
    if len(value) > 2200:
        raise ValueError("Instagram caption exceeds 2200 characters")
    return value


def access_token():
    # Unified Login SUAT stays in Actions secrets, never in public repository state.
    token = os.environ["INSTAGRAM_TOKEN_INITIAL"].strip()
    if not token:
        raise RuntimeError("Instagram token is missing")
    return token


def graph(method, path, token, **kwargs):
    try:
        response = requests.request(
            method, f"{API}/{path}", headers={"Authorization": f"Bearer {token}"},
            timeout=50, allow_redirects=False, **kwargs)
        if not 200 <= response.status_code < 300:
            raise RuntimeError(f"Instagram API returned HTTP {response.status_code}")
        return response.json()
    except (requests.RequestException, ValueError):
        raise RuntimeError("Instagram request failed; reconnect if authorization expired") from None


def account_id(token):
    result = graph("GET", "me/assigned_instagram_accounts", token,
                   params={"fields": "id,username", "limit": 100})
    accounts = result.get("data", [])
    matches = [a for a in accounts if isinstance(a, dict)
               and str(a.get("username", "")).lower().lstrip("@") == "watrmarkprintyourmark"]
    if len(matches) != 1:
        raise RuntimeError("Expected one authorized @watrmarkprintyourmark account; no post made")
    ig_id = str(matches[0].get("id", ""))
    if ig_id != "17841478004134304":
        raise RuntimeError("Instagram account ID does not match Watrmark; no post made")
    return ig_id


def await_ready(container, token):
    for poll in range(6):
        result = graph("GET", container, token, params={"fields": "status_code"})
        if result.get("status_code") == "FINISHED":
            return
        if result.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Media container status: {result['status_code']}")
        if poll < 5:
            time.sleep(60)
    raise RuntimeError("Media container did not become ready within five minutes")


def run_identity():
    return os.environ["GITHUB_RUN_ID"] + ":" + os.environ["GITHUB_RUN_ATTEMPT"]


def prepare(day, post):
    target = ROOT / "public" / day
    target.mkdir(parents=True, exist_ok=True)
    items = media_items(post)
    for i, item in enumerate(items, 1):
        dest = target / f"{i:02}.jpg"
        if "photos" in post:
            copy_photo(item, dest)
        else:
            render(item, i, len(items), dest)
    account_id(access_token())
    state = ROOT / "state"
    state.mkdir(exist_ok=True)
    (state / f"{day}.attempted.json").write_text(json.dumps({
        "date": day, "run": run_identity(), "slide_count": len(media_items(post)),
        "warning": "An attempt was recorded before media creation. Verify Instagram before retrying."
    }, indent=2), encoding="utf-8")


def publish(day, post):
    state = ROOT / "state"
    marker = json.loads((state / f"{day}.attempted.json").read_text())
    if marker.get("run") != run_identity() or (state / f"{day}.published.json").exists():
        raise RuntimeError("Already published or attempt belongs to another run")
    token = access_token()
    ig_id = account_id(token)
    sha = os.environ["GITHUB_SHA_PUBLIC"]
    repo = os.environ["GITHUB_REPOSITORY"]
    count = len(media_items(post))
    children = []
    for i in range(1, count + 1):
        public_url = f"https://raw.githubusercontent.com/{repo}/{sha}/public/{day}/{i:02}.jpg"
        data = {"image_url": public_url}
        if "photos" in post:
            data["alt_text"] = post["photos"][i - 1]["alt"]
        if count > 1:
            data["is_carousel_item"] = "true"
        else:
            data["caption"] = caption(post)
            if "slides" in post:
                data["is_ai_generated"] = "true"
        item = graph("POST", f"{ig_id}/media", token, data=data)["id"]
        children.append(item)
        await_ready(item, token)
    if count > 1:
        data = {"media_type": "CAROUSEL", "children": ",".join(children), "caption": caption(post)}
        if "slides" in post:
            data["is_ai_generated"] = "true"
        container = graph("POST", f"{ig_id}/media", token, data=data)["id"]
        await_ready(container, token)
    else:
        container = children[0]
    result = graph("POST", f"{ig_id}/media_publish", token, data={"creation_id": container})
    media_id = result["id"]
    (ROOT / "state" / f"{day}.published.json").write_text(
        json.dumps({"date": day, "media_id": media_id}, indent=2), encoding="utf-8")
    print(f"Published Instagram media ID {media_id}")


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command not in ("prepare", "publish"):
        raise SystemExit("Use: python publisher.py prepare|publish")
    day = post_day()
    post = load_content(day)
    attempted = ROOT / "state" / f"{day}.attempted.json"
    if command == "prepare":
        should_post = post is not None and not attempted.exists() and not (ROOT / "state" / f"{day}.published.json").exists()
        if should_post:
            prepare(day, post)
        else:
            print("Already attempted or no content; no duplicate post.")
        output = os.getenv("GITHUB_OUTPUT")
        if output:
            with open(output, "a", encoding="utf-8") as stream:
                stream.write(f"post_date={day}\n")
                stream.write(f"should_post={str(should_post).lower()}\n")
    else:
        if post is None or not attempted.exists():
            raise RuntimeError("Post was not prepared")
        publish(day, post)


if __name__ == "__main__":
    main()
