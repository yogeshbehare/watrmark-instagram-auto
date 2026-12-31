import http.server
import tempfile
import threading
import unittest
from pathlib import Path
import requests
from video_host import handler_for


class HostingTests(unittest.TestCase):
    def test_only_selected_file_is_served_with_ranges_and_no_directory_listing(self):
        with tempfile.TemporaryDirectory() as root:
            source=Path(root)/'approved.mp4'
            source.write_bytes(b'0123456789')
            (Path(root)/'private.json').write_text('never expose')
            server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler_for(source,'/random.mp4'))
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                url=f'http://127.0.0.1:{server.server_port}'
                for route in ('/','/private.json','/../private.json','/random.mp4?anything=1'):
                    self.assertEqual(requests.get(url+route,timeout=5).status_code,404)
                response=requests.get(url+'/random.mp4',headers={'Range':'bytes=2-5'},timeout=5)
                self.assertEqual(response.status_code,206)
                self.assertEqual(response.content,b'2345')
                self.assertEqual(response.headers['Content-Range'],'bytes 2-5/10')
                self.assertEqual(requests.head(url+'/random.mp4',timeout=5).headers['Content-Length'],'10')
                self.assertEqual(requests.get(url+'/random.mp4',timeout=5).content,b'0123456789')
                self.assertEqual(requests.get(url+'/random.mp4',headers={'Range':'bytes=99-'},timeout=5).status_code,416)
            finally:
                server.shutdown();server.server_close();thread.join(timeout=5)
