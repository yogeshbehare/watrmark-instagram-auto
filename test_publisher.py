"""Offline regression tests. Never contact Meta or publish real content."""
import json
import os
import tempfile
import traceback
import unittest
from pathlib import Path
from unittest.mock import patch
import publisher as p

class PublisherTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch('requests.sessions.Session.request', side_effect=AssertionError('Network disabled')))
        self.enterContext(patch.dict(os.environ, {'GITHUB_RUN_ID':'offline', 'GITHUB_RUN_ATTEMPT':'1',
            'INSTAGRAM_TOKEN_INITIAL':'test-placeholder', 'GITHUB_SHA_PUBLIC':'a'*40,
            'GITHUB_REPOSITORY':'example/offline'}, clear=True))
        self.temp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        local_fonts = Path(__file__).resolve().parent.parent / 'fonts'
        if (local_fonts / 'DejaVuSans.ttf').exists():
            self.enterContext(patch.object(p, 'FONT', str(local_fonts / 'DejaVuSans.ttf')))
            self.enterContext(patch.object(p, 'FONT_BOLD', str(local_fonts / 'DejaVuSans-Bold.ttf')))

    def test_seven_posts_and_all_slides(self):
        total = 0
        for day in range(24, 31):
            post = p.load_content(f'2026-12-{day}')
            self.assertTrue(post)
            self.assertLessEqual(len(p.caption(post)), 2200)
            for i, slide in enumerate(post['slides'], 1):
                dest = self.temp / f'{day}-{i}.jpg'
                p.render(slide, i, len(post['slides']), dest)
                with p.Image.open(dest) as image:
                    image.load()
                    self.assertEqual((image.format, image.mode, image.size), ('JPEG','RGB',(1080,1350)))
                self.assertLess(dest.stat().st_size, 8_000_000)
                total += 1
        self.assertEqual(total, 25)

    def test_unified_account_selection(self):
        with patch.object(p, 'graph', return_value={'data':[
            {'id':'7','username':'other'}, {'id':'17841478004134304','username':'watrmarkprintyourmark'}]}) as api:
            self.assertEqual(p.account_id('placeholder'), '17841478004134304')
            self.assertEqual(api.call_args.args[1], 'me/assigned_instagram_accounts')
        for accounts in [[], [{'id':'7','username':'watrmarkprintyourmark'}],
                         [{'id':'17841478004134304','username':'other'}]]:
            with patch.object(p, 'graph', return_value={'data':accounts}):
                with self.assertRaises(RuntimeError): p.account_id('placeholder')

    def test_request_errors_do_not_expose_credentials(self):
        with patch.object(p.requests, 'request', side_effect=p.requests.Timeout('private-token-url')):
            try: p.graph('GET', 'me', 'placeholder')
            except RuntimeError: self.assertNotIn('private-token-url', traceback.format_exc())
            else: self.fail('Expected a sanitized error')

    def simulate(self, date):
        post = p.load_content(date)
        calls = []
        def api(method, path, token, **kwargs):
            if path == 'me/assigned_instagram_accounts':
                return {'data':[{'id':'17841478004134304','username':'watrmarkprintyourmark'}]}
            if method == 'GET': return {'status_code':'FINISHED'}
            calls.append((path, kwargs['data']))
            return {'id':str(len(calls))}
        with patch.object(p, 'ROOT', self.temp), patch.object(p, 'graph', side_effect=api), patch('builtins.print'):
            p.prepare(date, post)
            marker = self.temp / 'state' / f'{date}.attempted.json'
            self.assertTrue(marker.exists())
            with patch.dict(os.environ, {'GITHUB_RUN_ATTEMPT':'2'}):
                with self.assertRaises(RuntimeError): p.publish(date, post)
            self.assertFalse(calls)
            p.publish(date, post)
            self.assertTrue((self.temp/'state'/f'{date}.published.json').exists())
            with self.assertRaises(RuntimeError): p.publish(date, post)
        self.assertEqual(sum(path.endswith('/media_publish') for path, _ in calls), 1)
        self.assertEqual(len(calls), 2 if len(post['slides']) == 1 else len(post['slides'])+2)
        self.assertFalse((self.temp/'token.enc').exists())

    def test_single_image(self): self.simulate('2026-12-25')
    def test_carousel(self): self.simulate('2026-12-24')

    def test_invalid_content(self):
        with patch.object(p, 'ROOT', self.temp):
            (self.temp/'content').mkdir()
            for invalid in [[], {'slides':[None]}, {'slides':[]}]:
                (self.temp/'content'/'2026-12-24.json').write_text(json.dumps(invalid))
                with self.assertRaises(ValueError): p.load_content('2026-12-24')

if __name__ == '__main__': unittest.main()
