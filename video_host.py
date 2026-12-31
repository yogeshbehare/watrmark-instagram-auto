"""Expose only one approved marketing MP4 during Meta's asynchronous URL fetch."""
import contextlib
import http.server
import os
import re
import secrets
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path
import requests


def handler_for(path, route):
    class VideoHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_HEAD(self):
            self.serve(False)

        def do_GET(self):
            self.serve(True)

        def serve(self, body):
            if self.path != route:
                self.send_error(404)
                return
            size = path.stat().st_size
            start, end = 0, size - 1
            partial = self.headers.get('Range')
            if partial:
                match = re.fullmatch(r'bytes=(\d+)-(\d*)', partial)
                if not match:
                    self.send_error(416)
                    return
                start = int(match[1])
                end = min(int(match[2]) if match[2] else end, end)
                if not 0 <= start <= end < size:
                    self.send_error(416)
                    return
            self.send_response(206 if partial else 200)
            self.send_header('Content-Type', 'video/mp4')
            self.send_header('Accept-Ranges', 'bytes')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(end - start + 1))
            if partial:
                self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
            self.end_headers()
            if body:
                try:
                    with path.open('rb') as media:
                        media.seek(start)
                        remaining = end - start + 1
                        while remaining:
                            data = media.read(min(1024 * 1024, remaining))
                            if not data:
                                break
                            self.wfile.write(data)
                            remaining -= len(data)
                except (BrokenPipeError, ConnectionResetError):
                    pass
    return VideoHandler


@contextlib.contextmanager
def temporary_url(path):
    """No Drive sharing change, directory listing, credentials, or persistent hosting."""
    executable = shutil.which('cloudflared')
    if not executable:
        raise RuntimeError('Temporary video host is unavailable; no publishing attempted')
    route = '/' + secrets.token_hex(32) + '.mp4'
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler_for(Path(path), route))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    process = None
    try:
        with tempfile.TemporaryDirectory(prefix='watrmark-video-host-') as temp:
            log = Path(temp) / 'tunnel.log'
            with log.open('wb') as output:
                process = subprocess.Popen([executable, 'tunnel', '--no-autoupdate',
                    '--protocol', 'http2', '--url', f'http://127.0.0.1:{server.server_port}'],
                    stdout=output, stderr=output, env={'PATH':os.environ.get('PATH','')})
                url = None
                for _ in range(45):
                    if process.poll() is not None:
                        break
                    match = re.search(r'https://[a-z0-9-]+\.trycloudflare\.com',log.read_text(errors='replace'))
                    if match:
                        candidate = match[0] + route
                        try:
                            response = requests.get(candidate,headers={'Range':'bytes=0-31'},timeout=10)
                            if response.status_code == 206 and len(response.content) == 32:
                                url = candidate
                                break
                        except requests.RequestException:
                            pass
                    time.sleep(2)
                if not url:
                    raise RuntimeError('Temporary video link could not be verified; no publishing attempted')
                print('Temporary MP4 link verified; only the approved video is exposed until processing ends.')
                yield url
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
