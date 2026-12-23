"""Render a dated Watrmark post and publish it through Meta's Instagram API."""
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from cryptography.fernet import Fernet
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
API = "https://graph.instagram.com/v27.0"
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
    slides = post.get("slides")
    if not isinstance(slides, list) or not 1 <= len(slides) <= 10:
        raise ValueError("Post needs 1–10 slides")
    for slide in slides:
        if not all(isinstance(slide.get(k), str) for k in ("eyebrow", "headline", "body")):
            raise ValueError("Each slide needs eyebrow, headline, body text")
        if any(len(slide[k]) > limit for k, limit in (("eyebrow", 55), ("headline", 105), ("body", 190))):
            raise ValueError("Slide text is too long")
    if not isinstance(post.get("caption"), str) or len(post["caption"]) > 1300:
        raise ValueError("Caption is missing or too long")
    tags = post.get("hashtags", [])
    if not isinstance(tags, list) or len(tags) > 5 or any(not re.fullmatch(r"#[A-Za-z0-9_]+", t) for t in tags):
        raise ValueError("Use at most five valid hashtags")
    return post


def line_wrap(draw, text, font, width):
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        line = ""
        for word in words:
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
    d.text((102, 135), slide["eyebrow"].upper(), font=ImageFont.truetype(FONT_BOLD, 27), fill=ink)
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


def token_store():
    key = os.environ["TOKEN_ENCRYPTION_KEY"]
    f = Fernet(key.encode("ascii"))
    path = ROOT / "token.enc"
    if path.exists():
        data = json.loads(f.decrypt(path.read_bytes()).decode("utf-8"))
    else:
        data = {"token": os.environ["INSTAGRAM_TOKEN_INITIAL"], "refreshed_at": datetime.now(ZoneInfo("UTC")).isoformat()}
    if datetime.now(ZoneInfo("UTC")) - datetime.fromisoformat(data["refreshed_at"]) > timedelta(days=7):
        response = requests.get("https://graph.instagram.com/refresh_access_token",
            params={"grant_type": "ig_refresh_token", "access_token": data["token"]}, timeout=30)
        if not response.ok:
            raise RuntimeError(f"Instagram token refresh returned HTTP {response.status_code}")
        data = {"token": response.json()["access_token"], "refreshed_at": datetime.now(ZoneInfo("UTC")).isoformat()}
    path.write_bytes(f.encrypt(json.dumps(data).encode("utf-8")))
    return data["token"]


def graph(method, path, token, **kwargs):
    response = requests.request(method, f"{API}/{path}", headers={"Authorization": f"Bearer {token}"},
                                timeout=50, **kwargs)
    if not response.ok:
        # Meta's response can echo request details; do not leak credentials to job logs.
        raise RuntimeError(f"Instagram API returned HTTP {response.status_code} at {path.split('/')[0]}")
    return response.json()


def account_id(token):
    result = graph("GET", "me", token, params={"fields": "user_id,username"})
    account = result.get("data", [result])
    account = account[0] if isinstance(account, list) and account else account
    if not isinstance(account, dict):
        raise RuntimeError("Could not read Instagram account details")
    username = str(account.get("username", "")).lower().lstrip("@")
    if username != "watrmarkprintyourmark":
        raise RuntimeError("Connected Instagram account is not @watrmarkprintyourmark; no post made")
    ig_id = str(account.get("user_id", ""))
    if not ig_id.isdigit():
        raise RuntimeError("Instagram professional account ID was not returned")
    return ig_id


def await_ready(container, token):
    for _ in range(5):
        result = graph("GET", container, token, params={"fields": "status_code"})
        if result.get("status_code") == "FINISHED":
            return
        if result.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Media container status: {result['status_code']}")
        time.sleep(60)
    raise RuntimeError("Media container did not become ready within five minutes")


def prepare(day, post):
    account_id(token_store())
    target = ROOT / "public" / day
    target.mkdir(parents=True, exist_ok=True)
    for i, slide in enumerate(post["slides"], 1):
        render(slide, i, len(post["slides"]), target / f"{i:02}.jpg")
    state = ROOT / "state"
    state.mkdir(exist_ok=True)
    (state / f"{day}.attempted.json").write_text(json.dumps({
        "date": day, "slide_count": len(post["slides"]),
        "warning": "An attempt was recorded before API calls. Verify Instagram before retrying."
    }, indent=2), encoding="utf-8")


def publish(day, post):
    token = token_store()
    ig_id = account_id(token)
    sha = os.environ["GITHUB_SHA_PUBLIC"]
    repo = os.environ["GITHUB_REPOSITORY"]
    count = len(post["slides"])
    children = []
    for i in range(1, count + 1):
        public_url = f"https://raw.githubusercontent.com/{repo}/{sha}/public/{day}/{i:02}.jpg"
        data = {"image_url": public_url}
        if count > 1:
            data["is_carousel_item"] = "true"
        else:
            data["caption"] = caption(post)
            data["is_ai_generated"] = "true"
        item = graph("POST", f"{ig_id}/media", token, data=data)["id"]
        children.append(item)
        await_ready(item, token)
    if count > 1:
        container = graph("POST", f"{ig_id}/media", token, data={
            "media_type": "CAROUSEL", "children": ",".join(children),
            "caption": caption(post), "is_ai_generated": "true"
        })["id"]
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
        should_post = post is not None and not attempted.exists()
        if should_post:
            prepare(day, post)
        else:
            print("Already attempted or no content; no duplicate post.")
        output = os.getenv("GITHUB_OUTPUT")
        if output:
            with open(output, "a", encoding="utf-8") as stream:
                stream.write(f"should_post={str(should_post).lower()}\n")
    else:
        if post is None or not attempted.exists():
            raise RuntimeError("Post was not prepared")
        publish(day, post)


if __name__ == "__main__":
    main()
