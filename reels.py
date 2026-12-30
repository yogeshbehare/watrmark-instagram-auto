"""Publish one private Drive video through Meta's resumable upload API."""
import hashlib
import json
import os
import sys
import re
from pathlib import Path

import requests
import publisher as ig

STATE = ig.ROOT / "state"
VIDEO = Path(os.getenv("RUNNER_TEMP", "/tmp")) / "watrmark-reel.mov"
DRIVE = "https://www.googleapis.com/drive/v3/files"


def drive():
    if not os.getenv("DRIVE_SERVICE_ACCOUNT_JSON") or not os.getenv("DRIVE_FOLDER_ID"):
        raise RuntimeError("Configure DRIVE_SERVICE_ACCOUNT_JSON and DRIVE_FOLDER_ID in Actions secrets")
    from google.oauth2.service_account import Credentials
    from google.auth.transport.requests import AuthorizedSession
    info = json.loads(os.environ["DRIVE_SERVICE_ACCOUNT_JSON"])
    return AuthorizedSession(Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/drive.readonly"]))


def videos(client):
    folder = os.environ["DRIVE_FOLDER_ID"].strip()
    if not re.fullmatch("[A-Za-z0-9_-]+", folder):
        raise ValueError("Invalid Drive folder ID")
    params = {"q": f"'{folder}' in parents and trashed=false and "
              "(mimeType='video/mp4' or mimeType='video/quicktime')",
              "fields": "nextPageToken,files(id,size,sha256Checksum)",
              "orderBy": "createdTime", "pageSize": 100}
    while True:
        response = client.get(DRIVE, params=params, timeout=45)
        if not response.ok:
            raise RuntimeError("Cannot list Drive videos")
        page = response.json()
        yield from page.get("files", [])
        if not page.get("nextPageToken"):
            break
        params["pageToken"] = page["nextPageToken"]


def select(client):
    seen = set()
    for path in STATE.glob("*.json"):
        if path.name.endswith((".attempted.json", ".published.json")):
            record = json.loads(path.read_text())
            seen.update(record.get("video_keys", []))
    for item in videos(client):
        key = hashlib.sha256(item["id"].encode()).hexdigest()
        if key in seen or item.get("sha256Checksum") in seen:
            continue
        digest = hashlib.sha256()
        with client.get(DRIVE + "/" + item["id"], params={"alt": "media"},
                        stream=True, timeout=120) as response:
            if response.status_code != 200:
                raise RuntimeError("Drive download failed")
            with VIDEO.open("wb") as out:
                for chunk in response.iter_content(1024 * 1024):
                    digest.update(chunk)
                    out.write(chunk)
        checksum = digest.hexdigest()
        if not VIDEO.stat().st_size or VIDEO.stat().st_size != int(item["size"]) or (
                item.get("sha256Checksum", checksum) != checksum):
            raise RuntimeError("Drive file changed or incomplete")
        if checksum not in seen:
            return [key, checksum]


def main(action):
    day = ig.post_day()
    if day != ig.datetime.now(ig.INDIA).date().isoformat():
        raise ValueError("Only today's Reel can be published")
    STATE.mkdir(exist_ok=True)
    attempt = STATE / f"{day}.attempted.json"
    published = STATE / f"{day}.published.json"
    if published.exists():
        return
    if action == "prepare":
        if attempt.exists():
            return
        keys = select(drive())
        if not keys:
            print("No unused video available. Skipping today.")
            return
        ig.account_id(ig.access_token())
        with attempt.open("x") as f:
            json.dump(dict(date=day, run=ig.run_identity(), video_keys=keys), f)
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            print(f"should_post=true\npost_date={day}", file=f)
        return
    if action != "publish":
        raise ValueError("Unknown action")
    marker = json.loads(attempt.read_text())
    if marker["run"] != ig.run_identity() or marker["video_keys"][1] != hashlib.sha256(
            VIDEO.read_bytes()).hexdigest():
        raise RuntimeError("Run or video mismatch")
    token = ig.access_token()
    account = ig.account_id(token)
    caption = ig.caption({"caption": "Planning a personalised print for your event or business? "
                          "DM Watrmark with your design idea and the item you have in mind.",
                          "hashtags": ["#watrmark", "#printyourmark"]})
    container = ig.graph("POST", f"{account}/media", token, data={
        "media_type": "REELS", "upload_type": "resumable", "share_to_feed": "true",
        "caption": caption})["id"]
    version = ig.API.rsplit("/", 1)[1]
    with VIDEO.open("rb") as data:
        upload = requests.post(f"https://rupload.facebook.com/ig-api-upload/{version}/{container}",
                               data=data, headers={"Authorization": f"OAuth {token}",
                               "offset": "0", "file_size": str(VIDEO.stat().st_size),
                               "Content-Type": "application/octet-stream"},
                               timeout=600, allow_redirects=False)
    if not upload.ok or not upload.json().get("success"):
        raise RuntimeError("Reel upload failed")
    ig.await_ready(container, token)
    result = ig.graph("POST", f"{account}/media_publish", token, data={"creation_id": container})
    published.write_text(json.dumps(dict(marker, media_id=result["id"]), indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
