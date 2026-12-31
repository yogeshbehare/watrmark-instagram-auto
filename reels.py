"""Publish one private Drive video through Meta's resumable upload API."""
import hashlib
import json
import os
import sys
import re
from urllib.parse import urlsplit
from pathlib import Path
from PIL import Image, ImageOps

import requests
import publisher as ig
import youtube_publisher as yt
import video_format
import video_host
import media_metadata

STATE = ig.ROOT / "state"
VIDEO = Path(os.getenv("RUNNER_TEMP", "/tmp")) / "watrmark-reel.mov"
MP4 = Path(os.getenv("RUNNER_TEMP", "/tmp")) / "watrmark-publish.mp4"
DRIVE = "https://www.googleapis.com/drive/v3/files"
UPLOAD_ROOT = "1K4m2Vnq2IhPjQm_U_ihKJ07a3alB8gXL"


def drive():
    if not os.getenv("DRIVE_SERVICE_ACCOUNT_JSON"):
        raise RuntimeError("Configure DRIVE_SERVICE_ACCOUNT_JSON and share the upload folders with its service account")
    from google.oauth2.service_account import Credentials
    from google.auth.transport.requests import AuthorizedSession
    info = json.loads(os.environ["DRIVE_SERVICE_ACCOUNT_JSON"])
    return AuthorizedSession(Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/drive.readonly"]))


def videos(client):
    # Known folders remain roots for installations that shared only Videos.
    folders = [UPLOAD_ROOT, "1zPSq7-97RymmaPfNFCLT2Ngu-VF2KxXF",
               "1LatD5r1nsreO5vlOdcMILn2ci9B07DEc", "18qNNGsIQLuMQ5mWuWogefNo7JTnsTzSX"]
    visited, items = set(), {}
    while folders:
        folder = folders.pop(0)
        if folder in visited:
            continue
        visited.add(folder)
        params = {"q": f"'{folder}' in parents and trashed=false",
                  "fields": "nextPageToken,files(id,size,sha256Checksum,mimeType,createdTime)",
                  "pageSize": 100}
        while True:
            response = client.get(DRIVE, params=params, timeout=45)
            if not response.ok:
                raise RuntimeError("Cannot list Drive upload folders; check service-account Viewer access")
            page = response.json()
            for item in page.get("files", []):
                mime = item.get("mimeType")
                if mime == "application/vnd.google-apps.folder":
                    folders.append(item["id"])
                elif mime in ("video/mp4", "video/quicktime", "image/jpeg", "image/png", "image/webp"):
                    items[item["id"]] = item
            if not page.get("nextPageToken"):
                break
            params["pageToken"] = page["nextPageToken"]
    yield from sorted(items.values(), key=lambda x: (x.get("createdTime", ""), x["id"]))


def select(client, include_seen=False):
    seen = set()
    for path in ([] if include_seen else STATE.glob("*.json")):
        if path.name.endswith((".attempted.json", ".published.json")):
            record = json.loads(path.read_text())
            seen.update(record.get("video_keys", []))
            seen.update(record.get("media_keys", []))
    for item in videos(client):
        key = hashlib.sha256(item["id"].encode()).hexdigest()
        if key in seen or item.get("sha256Checksum") in seen:
            continue
        is_image = item.get("mimeType", "").startswith("image/")
        limit = 30_000_000 if is_image else 1_000_000_000
        if not 0 < int(item["size"]) <= limit:
            raise RuntimeError("Uploaded media exceeds supported size; no fallback will be posted")
        digest = hashlib.sha256()
        with client.get(DRIVE + "/" + item["id"], params={"alt": "media"},
                        stream=True, timeout=120) as response:
            if response.status_code != 200:
                raise RuntimeError("Drive download failed")
            with VIDEO.open("wb") as out:
                for chunk in response.iter_content(1024 * 1024):
                    digest.update(chunk)
                    out.write(chunk)
                    if out.tell() > limit:
                        raise RuntimeError("Uploaded media exceeds supported size")
        checksum = digest.hexdigest()
        if not VIDEO.stat().st_size or VIDEO.stat().st_size != int(item["size"]) or (
                item.get("sha256Checksum", checksum) != checksum):
            raise RuntimeError("Drive file changed or incomplete")
        if checksum not in seen:
            return {"media_keys": [key, checksum], "kind": "image" if is_image else "video"}


def prepare_image(day):
    dest = ig.ROOT / "public" / day / "drive.jpg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(VIDEO) as source:
        if getattr(source, "is_animated", False):
            raise ValueError("Animated images are unsupported; upload a video instead")
        image = ImageOps.exif_transpose(source).convert("RGB")
        width, height = image.size
        if not 0.8 <= width / height <= 1.91:
            raise ValueError("Image aspect ratio must be between 4:5 and 1.91:1; crop before uploading")
        image.thumbnail((1440, 1800))
        if image.width < 320:
            raise ValueError("Image must be at least 320 pixels wide")
        image.save(dest, "JPEG", quality=92, optimize=True)
    if dest.stat().st_size > 8_000_000:
        raise ValueError("Image exceeds Instagram JPEG size limit")
    return hashlib.sha256(dest.read_bytes()).hexdigest()


def upload_reel(account, token, caption, source=None):
    source = source or VIDEO
    result = ig.graph("POST", f"{account}/media", token, data={
        "media_type": "REELS", "upload_type": "resumable", "caption": caption})
    container = str(result["id"])
    uri = result.get("uri")
    if uri:
        target = urlsplit(uri)
        if (target.scheme != "https" or target.netloc != "rupload.facebook.com"
                or not target.path.startswith("/ig-api-upload/") or target.query or target.fragment):
            raise RuntimeError("Unexpected Instagram upload destination")
    else:
        uri = f"https://rupload.facebook.com/ig-api-upload/{ig.API.rsplit('/',1)[1]}/{container}"
    print(f"Unpublished Instagram container: {container}")
    try:
        with source.open("rb") as data:
            response = requests.post(uri, data=data, headers={
                "Authorization": f"OAuth {token}", "offset": "0",
                "file_size": str(source.stat().st_size),
                "Content-Type": "application/octet-stream"}, timeout=600, allow_redirects=False)
        try:
            payload = response.json()
        except ValueError:
            payload = {}
        if not response.ok or payload.get("success") is not True:
            info = payload.get("debug_info", {})
            error = payload.get("error", {})
            # Only bounded machine identifiers may reach logs; never echo raw responses.
            detail = []
            for key, value in (("type", info.get("type", error.get("type"))),
                               ("code", error.get("code")), ("subcode", error.get("error_subcode"))):
                value = str(value or "")
                if re.fullmatch(r"[A-Za-z0-9_]{1,64}", value):
                    detail.append(f"{key}={value}")
            raise RuntimeError(f"Reel upload failed: HTTP {response.status_code}; " + "; ".join(detail))
    except requests.RequestException:
        raise RuntimeError("Reel upload connection failed; no publish request was sent") from None
    return container


def main(action):
    if action == 'inspect':
        container = os.environ['INSPECT_CONTAINER']
        if not re.fullmatch(r'[0-9]{10,25}', container):
            raise ValueError('Invalid container identifier')
        token = ig.access_token()
        ig.account_id(token)
        result = ig.graph('GET', container, token, params={'fields':'status_code,status'})
        for field in ('status_code', 'status'):
            value = str(result.get(field, '')).replace(token, '[redacted]')
            value = re.sub(r'https?://\S+', '[URL removed]', value)
            print(field + ':', value[:1000])
        return
    if action == "upload-check":
        selected = select(drive(), include_seen=True)
        if not selected or selected["kind"] != "video":
            raise RuntimeError("No uploaded video available for diagnostic")
        token = ig.access_token()
        account = ig.account_id(token)
        print("Video conversion:", video_format.prepare(VIDEO, MP4))
        container = upload_reel(account, token, "Watrmark upload diagnostic", MP4)
        ig.await_ready(container, token)
        print("Video upload and processing passed. No media_publish request was made.")
        return
    if action == "check":
        client = drive()
        response = client.get(DRIVE + "/" + UPLOAD_ROOT,
                              params={"fields": "capabilities(canEdit,canAddChildren)"}, timeout=45)
        if response.status_code != 200:
            raise RuntimeError("Upload root is not readable")
        capabilities = response.json().get("capabilities", {})
        if capabilities.get("canEdit") or capabilities.get("canAddChildren"):
            raise RuntimeError("Drive access must be Viewer only")
        items = list(videos(client))
        selected = select(client)
        ig.account_id(ig.access_token())
        yt.check(force=bool(os.getenv("YOUTUBE_OAUTH_JSON")))
        print("Read-only Drive and exact Instagram account checks passed.")
        print(f"YouTube enabled and checked: {yt.enabled()}")
        print(f"Supported files: {len(items)}; unused media available: {bool(selected)}")
        day = ig.post_day()
        posted = STATE / f'{day}.published.json'
        if posted.exists():
            marker = json.loads(posted.read_text())
            if marker.get('metadata_sha256'):
                metadata = media_metadata.for_source(marker['media_keys'][1])
                expected = ig.caption(metadata)
                token = ig.access_token()
                result = ig.graph('GET',marker['media_id'],token,
                    params={'fields':'caption,permalink'})
                if result.get('caption') != expected:
                    raise RuntimeError('Published Instagram caption differs from reviewed wording')
                print('Published Instagram caption and brand hashtags verified:',result.get('permalink'))
                if marker.get('youtube_required'):
                    yt_record = json.loads((STATE/f'{day}.youtube-published.json').read_text())
                    client = yt.check()
                    actual = client.videos().list(part='snippet,status',id=yt_record['video_id']).execute()['items'][0]
                    if (actual['snippet'].get('title') != metadata['title']
                            or actual['snippet'].get('description') != expected
                            or actual['status'].get('privacyStatus') != 'public'
                            or actual['status'].get('uploadStatus') != 'processed'
                            or actual['status'].get('selfDeclaredMadeForKids') is not False):
                        raise RuntimeError('Published YouTube metadata, audience or visibility differs from approved settings')
                    print('Public YouTube title, description, hashtags and general audience verified:',yt_record['url'])
        print("No attempt recorded and no Instagram media created.")
        return
    day = ig.post_day()
    if day != ig.datetime.now(ig.INDIA).date().isoformat():
        raise ValueError("Only today's Reel can be published")
    STATE.mkdir(exist_ok=True)
    url_recovery = action in ('url-prepare','url-publish')
    conversion_recovery = url_recovery or action in ("convert-prepare", "convert-publish")
    recovery = conversion_recovery or action in ("recover-prepare", "recover-publish")
    suffix = '.url-recovery' if url_recovery else '.conversion' if conversion_recovery else '.recovery' if recovery else ''
    attempt = STATE / f"{day}{suffix}.attempted.json"
    published = STATE / f"{day}.published.json"
    skipped = STATE / f"{day}.skipped.json"
    if published.exists() or skipped.exists():
        return
    if action in ("prepare", "recover-prepare", "convert-prepare", 'url-prepare'):
        if attempt.exists():
            return
        if recovery:
            original = json.loads((STATE / f"{day}.attempted.json").read_text())
            failed = original
            prior_recovery = STATE / f"{day}.recovery.attempted.json"
            if conversion_recovery and prior_recovery.exists():
                failed = json.loads(prior_recovery.read_text())
            prior_conversion = STATE / f'{day}.conversion.attempted.json'
            if url_recovery and prior_conversion.exists():
                failed = json.loads(prior_conversion.read_text())
            proof = json.loads((STATE / f"{day}.upload-failed.json").read_text())
            if (proof.get("run") != failed.get("run") or proof.get("media_publish_called") is not False
                    or proof.get("phase") != "upload" or proof.get("media_keys") != original.get("media_keys")):
                raise RuntimeError("No verified pre-publication upload failure; recovery blocked")
            if failed.get('media_keys') != original.get('media_keys') or any(
                    STATE.glob(f'{day}.youtube-*.json')):
                raise RuntimeError('Source mismatch or YouTube already attempted; recovery blocked')
            token = ig.access_token()
            account = ig.account_id(token)
            recent = ig.graph("GET", f"{account}/media", token, params={"fields":"id,timestamp", "limit":100}).get("data")
            if not isinstance(recent, list):
                raise RuntimeError("Cannot verify today's Instagram publications")
            for item in recent:
                timestamp = ig.datetime.fromisoformat(item["timestamp"].replace("Z", "+00:00"))
                if timestamp.astimezone(ig.INDIA).date().isoformat() == day:
                    raise RuntimeError("Instagram already has a post today; recovery blocked")
            keys = select(drive(), include_seen=True)
            if not keys or keys.get("media_keys") != original.get("media_keys") or keys.get("kind") != "video":
                raise RuntimeError("Recovery source does not match the failed video")
            keys["recovery_of"] = failed["run"]
        else:
            keys = select(drive())
        if not keys:
            skipped.write_text(json.dumps(dict(date=day, reason="no_unused_media")))
            with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                print("skipped=true", file=f)
            print("No unused image or video available. Skipping today.")
            return
        ig.account_id(ig.access_token())
        keys["youtube_required"] = keys["kind"] == "video" and yt.enabled()
        if keys["youtube_required"]:
            yt.check()
        if keys["kind"] == "image":
            keys["image_sha256"] = prepare_image(day)
        else:
            keys.update(video_format.prepare(VIDEO, MP4))
            print('Validated converted MP4:', {k: keys[k] for k in
                  ('video_format', 'duration_seconds', 'width', 'height', 'has_audio')})
        metadata = media_metadata.for_source(keys['media_keys'][1])
        keys['metadata_sha256'] = metadata['metadata_sha256']
        keys['youtube_title'] = metadata['title']
        with attempt.open("x") as f:
            json.dump(dict(date=day, run=ig.run_identity(), **keys), f)
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            print(f"should_post=true\npost_date={day}", file=f)
        return
    if action not in ("publish", "recover-publish", "convert-publish", 'url-publish'):
        raise ValueError("Unknown action")
    marker = json.loads(attempt.read_text())
    if marker["run"] != ig.run_identity() or marker.get("media_keys", marker.get("video_keys"))[1] != hashlib.sha256(
            VIDEO.read_bytes()).hexdigest():
        raise RuntimeError("Run or video mismatch")
    video = MP4 if marker.get('video_sha256') else VIDEO
    if marker.get('video_sha256') and hashlib.sha256(video.read_bytes()).hexdigest() != marker['video_sha256']:
        raise RuntimeError('Prepared MP4 changed; no publishing attempted')
    token = ig.access_token()
    account = ig.account_id(token)
    metadata = media_metadata.for_source(marker['media_keys'][1])
    if marker.get('metadata_sha256') and metadata['metadata_sha256'] != marker['metadata_sha256']:
        raise RuntimeError('Reviewed metadata changed after preparation')
    caption = ig.caption(metadata)
    if marker.get("kind") == "image":
        image = ig.ROOT / "public" / day / "drive.jpg"
        if hashlib.sha256(image.read_bytes()).hexdigest() != marker["image_sha256"]:
            raise RuntimeError("Prepared image changed")
        url = (f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/"
               f"{os.environ['GITHUB_SHA_PUBLIC']}/public/{day}/drive.jpg")
        container = ig.graph("POST", f"{account}/media", token,
                             data={"image_url": url, "caption": caption})["id"]
        ig.await_ready(container, token)
        result = ig.graph("POST", f"{account}/media_publish", token, data={"creation_id": container})
        published.write_text(json.dumps(dict(marker, media_id=result["id"]), indent=2))
        return
    try:
        with video_host.temporary_url(video) as url:
            container = ig.graph('POST',f'{account}/media',token,data={
                'media_type':'REELS','video_url':url,'caption':caption,
                'thumb_offset':min(5000,int(marker.get('duration_seconds',3)*1000/3))})['id']
            print('Instagram asynchronous video container:',container)
            ig.await_ready(container, token)
    except RuntimeError:
        (STATE / f"{day}.upload-failed.json").write_text(json.dumps(dict(
            date=day, run=marker["run"], phase="upload", media_publish_called=False,
            media_keys=marker["media_keys"]),indent=2))
        raise
    result = ig.graph("POST", f"{account}/media_publish", token, data={"creation_id": container})
    published.write_text(json.dumps(dict(marker, media_id=result["id"]), indent=2))
    try:
        details = ig.graph('GET', result['id'], token, params={'fields': 'permalink'})
        published.write_text(json.dumps(dict(marker, media_id=result['id'],
            permalink=details.get('permalink')), indent=2))
    except RuntimeError:
        print('Instagram published; permalink lookup unavailable. Published marker retained.')
    yt.publish(day, marker, video, caption, STATE)


if __name__ == "__main__":
    main(sys.argv[1])

