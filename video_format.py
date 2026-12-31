"""Create a private, validated MP4 for both platforms; never alter the Drive original."""
import hashlib
import json
import math
import struct
import subprocess
from fractions import Fraction
from pathlib import Path


def run(args, timeout=1800):
    try:
        result = subprocess.run(args, capture_output=True, timeout=timeout, check=True)
        return result.stdout
    except (OSError, subprocess.SubprocessError):
        # ffmpeg output can contain embedded metadata. Never echo it into public logs.
        raise RuntimeError("Video conversion/validation failed; no publishing attempted") from None


def probe(path):
    return json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format',
                           '-of', 'json', str(path)], timeout=90))


def atoms(path, start=0, end=None):
    """Read ISO BMFF headers without loading the media payload into memory."""
    end = path.stat().st_size if end is None else end
    with path.open('rb') as media:
        offset = start
        while offset < end:
            media.seek(offset)
            header = media.read(8)
            if len(header) != 8:
                raise RuntimeError('Invalid MP4 structure')
            size, kind = struct.unpack('>I4s', header)
            header_size = 8
            if size == 1:
                size = struct.unpack('>Q', media.read(8))[0]
                header_size = 16
            elif size == 0:
                size = end - offset
            if size < header_size or offset + size > end:
                raise RuntimeError('Invalid MP4 structure')
            yield kind, offset, offset + header_size, offset + size
            offset += size


def validate(path, original_duration, has_audio):
    info = probe(path)
    streams = info['streams']
    video = [s for s in streams if s['codec_type'] == 'video']
    audio = [s for s in streams if s['codec_type'] == 'audio']
    duration = float(info['format']['duration'])
    if len(video) != 1 or len(audio) != int(has_audio) or not 3 <= duration <= 900:
        raise RuntimeError('Converted video streams or duration are invalid')
    v = video[0]
    if (v.get('codec_name') != 'h264' or v.get('pix_fmt') != 'yuv420p'
            or v.get('field_order') not in ('progressive', 'unknown')
            or not 0 < v['width'] <= 1080 or not 0 < v['height'] <= 1920
            or v['width'] % 2 or v['height'] % 2
            or not 23 <= float(Fraction(v['avg_frame_rate'])) <= 60
            or abs(duration - original_duration) > 0.5):
        raise RuntimeError('Converted video does not meet publishing requirements')
    if audio and (audio[0].get('codec_name') != 'aac'
                  or int(audio[0]['sample_rate']) != 48000 or audio[0]['channels'] != 2):
        raise RuntimeError('Converted audio does not meet publishing requirements')
    if not 0 < path.stat().st_size <= 300_000_000:
        raise RuntimeError('Converted video exceeds supported size')
    top = list(atoms(path))
    kinds = [a[0] for a in top]
    if b'moov' not in kinds or b'mdat' not in kinds or kinds.index(b'moov') > kinds.index(b'mdat'):
        raise RuntimeError('MP4 fast-start layout is missing')
    def check_children(start, end):
        for kind, _, payload, finish in atoms(path, start, end):
            if kind == b'edts':
                raise RuntimeError('MP4 edit lists are unsupported')
            if kind in (b'moov', b'trak'):
                check_children(payload, finish)
    check_children(0, path.stat().st_size)
    run(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', str(path),
         '-map', '0:v:0', '-map', '0:a:0?', '-f', 'null', '-'])
    return dict(video_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                video_format='mp4-h264-aac-v1', duration_seconds=round(duration, 3),
                width=v['width'], height=v['height'], has_audio=has_audio)


def prepare(source, destination):
    source, destination = Path(source), Path(destination)
    info = probe(source)
    video = [s for s in info['streams'] if s['codec_type'] == 'video'
             and not s.get('disposition', {}).get('attached_pic')]
    if len(video) != 1:
        raise RuntimeError('Upload must contain one video stream')
    duration = float(info['format']['duration'])
    if not math.isfinite(duration) or not 3 <= duration <= 899.5:
        raise RuntimeError('Video must be 3 seconds to under 15 minutes; no automatic trimming')
    if video[0].get('color_transfer') in ('smpte2084', 'arib-std-b67'):
        raise RuntimeError('HDR video needs an SDR export before automatic publishing')
    has_audio = any(s['codec_type'] == 'audio' for s in info['streams'])
    args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(source),
            '-map', '0:v:0', '-map', '0:a:0?', '-sn', '-dn',
            '-vf', "bwdif=mode=send_frame:parity=auto:deint=interlaced,scale=w='min(1080,iw)':h='min(1920,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1,fps=30,format=yuv420p",
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-profile:v', 'high',
            '-maxrate', '10M', '-bufsize', '20M', '-g', '60', '-keyint_min', '60',
            '-sc_threshold', '0', '-flags', '+cgop', '-bf', '2', '-threads', '2',
            '-c:a', 'aac', '-profile:a', 'aac_low', '-b:a', '128k', '-ar', '48000', '-ac', '2',
            '-map_metadata', '-1', '-map_chapters', '-1', '-movflags', '+faststart',
            '-use_editlist', '0', '-avoid_negative_ts', 'make_zero', str(destination)]
    run(args)
    return validate(destination, duration, has_audio)
