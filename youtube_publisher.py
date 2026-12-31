"""Direct YouTube uploads from the same Drive video; no third-party service."""
import json
import os
import re
import time
import hashlib
import publisher as ig

CHANNEL_ID = 'UCDc0U60EufTWvs8EdpM1XAg'
SCOPES = ['https://www.googleapis.com/auth/youtube.upload',
          'https://www.googleapis.com/auth/youtube.readonly']


def enabled():
    return os.getenv('YOUTUBE_ENABLED', '').lower() == 'true'


def service():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    try:
        info = json.loads(os.environ['YOUTUBE_OAUTH_JSON'])
        credentials = Credentials.from_authorized_user_info(info, SCOPES)
        credentials.refresh(Request())
        return build('youtube', 'v3', credentials=credentials, cache_discovery=False)
    except Exception:
        raise RuntimeError('YouTube authorization failed; reconnect securely') from None


def check(client=None, force=False):
    if not enabled() and not force:
        return None
    client = client or service()
    try:
        channels = client.channels().list(part='id,snippet',mine=True).execute().get('items',[])
    except Exception:
        raise RuntimeError('Cannot verify the YouTube channel') from None
    if len(channels) != 1 or channels[0].get('id') != CHANNEL_ID:
        raise RuntimeError('YouTube connection does not match @Watrmark_Printyourmark')
    return client


def publish(day, marker, source, caption, state):
    if not marker.get('youtube_required'):
        return
    if not enabled() or marker.get('kind') != 'video':
        raise RuntimeError('Prepared YouTube upload configuration changed')
    success = state / f'{day}.youtube-published.json'
    attempt = state / f'{day}.youtube-attempted.json'
    submitted = state / f'{day}.youtube-submitted.json'
    if success.exists():
        return
    if attempt.exists():
        raise RuntimeError('YouTube already attempted; inspect Studio before retrying')
    if hashlib.sha256(source.read_bytes()).hexdigest() != marker.get('video_sha256', marker['media_keys'][1]):
        raise RuntimeError('YouTube source bytes changed')
    client = check()
    from googleapiclient.http import MediaFileUpload
    record = dict(date=day,run=ig.run_identity(),channel_id=CHANNEL_ID,
                  media_keys=marker['media_keys'], video_sha256=marker.get('video_sha256', marker['media_keys'][1]),
                  title=marker.get('youtube_title',f'Custom printing with Watrmark | {day}'),
                  metadata_sha256=marker.get('metadata_sha256'))
    with attempt.open('x') as out:
        json.dump(record,out)
    try:
        request = client.videos().insert(part='snippet,status',body={
            'snippet':{'title':marker.get('youtube_title',f'Custom printing with Watrmark | {day}'),
                       'description':caption, 'tags':['watrmark','printyourmark'],
                       'categoryId':'26'},
            'status':{'privacyStatus':'public','selfDeclaredMadeForKids':False}},
            media_body=MediaFileUpload(str(source),mimetype='video/mp4' if source.suffix == '.mp4' else 'application/octet-stream',
                                      chunksize=8*1024*1024,resumable=True))
        result = None
        while result is None:
            _, result = request.next_chunk(num_retries=0)
        video_id = result.get('id','')
        if not re.fullmatch(r'[A-Za-z0-9_-]{11}',video_id):
            raise RuntimeError('No valid YouTube video identifier returned')
        submitted.write_text(json.dumps(dict(record,video_id=video_id),indent=2))
        for poll in range(20):
            items = client.videos().list(part='status',id=video_id).execute().get('items',[])
            status = items[0].get('status',{}) if len(items)==1 else {}
            safe_status = {key:value for key,value in status.items()
                if key in ('uploadStatus','privacyStatus','failureReason','rejectionReason')
                and isinstance(value,str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}',value)}
            (state / f'{day}.youtube-status.json').write_text(json.dumps(
                dict(record,video_id=video_id,status=safe_status),indent=2))
            if status.get('uploadStatus') in ('failed','rejected','deleted'):
                raise RuntimeError('YouTube rejected the upload; inspect Studio')
            if status.get('uploadStatus') == 'processed':
                if status.get('privacyStatus') != 'public':
                    raise RuntimeError('YouTube upload is not public; inspect project/channel restrictions')
                success.write_text(json.dumps(dict(record,video_id=video_id,
                    url=f'https://www.youtube.com/watch?v={video_id}'),indent=2))
                return
            if poll < 19:
                time.sleep(15)
        raise RuntimeError('YouTube processing is unconfirmed; inspect Studio before retrying')
    except Exception as error:
        http_status = getattr(getattr(error,'resp',None),'status',None)
        if isinstance(http_status,int):
            (state / f'{day}.youtube-error.json').write_text(json.dumps(
                dict(record,http_status=http_status),indent=2))
        raise RuntimeError('YouTube upload did not reach confirmed public status; inspect saved state and Studio before retrying') from None
