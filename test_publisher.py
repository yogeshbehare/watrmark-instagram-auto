"""Offline regression tests. Never contact Meta or publish real content."""
import json
import hashlib
from io import BytesIO
import os
import tempfile
import traceback
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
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

    def test_queued_content_and_six_unique_products(self):
        products = []
        for day in range(24, 31):
            post = p.load_content(f'2026-12-{day}')
            self.assertLessEqual(len(p.caption(post)), 2200)
            if day < 30:
                self.assertNotIn('slides', post)
                self.assertEqual(len(post['photos']), 3)
                products.append(post['caption'].split('https://www.amazon.in/dp/')[1].split()[0])
            else:
                for i, slide in enumerate(post['slides'], 1):
                    dest = self.temp / f'{day}-{i}.jpg'
                    p.render(slide, i, len(p.media_items(post)), dest)
                    with p.Image.open(dest) as image:
                        image.load()
                        self.assertEqual((image.format, image.mode, image.size), ('JPEG','RGB',(1080,1350)))
        self.assertEqual(len(set(products)), 6)

    def photo_response(self, data):
        response = MagicMock()
        response.__enter__.return_value = response
        response.status_code = 200
        response.iter_content.return_value = [data]
        return response

    def test_photo_snapshot_is_unchanged_and_verified(self):
        buffer = BytesIO()
        p.Image.new('RGB', (640, 640), 'white').save(buffer, 'JPEG')
        data = buffer.getvalue()
        photo = dict(p.load_content('2026-12-24')['photos'][0])
        photo['sha256'] = hashlib.sha256(data).hexdigest()
        dest = self.temp / 'photo.jpg'
        with patch.object(p.requests, 'get', return_value=self.photo_response(data)) as request:
            p.copy_photo(photo, dest)
            self.assertFalse(request.call_args.kwargs['allow_redirects'])
        self.assertEqual(dest.read_bytes(), data)
        dest.unlink()
        with patch.object(p.requests, 'get', return_value=self.photo_response(data + b'changed')):
            with self.assertRaisesRegex(ValueError, 'changed'): p.copy_photo(photo, dest)
        self.assertFalse(dest.exists())
        photo['url'] = 'https://example.com/unapproved.jpg'
        with self.assertRaises(ValueError): p.copy_photo(photo, dest)

    def test_missing_photo_blocks_preparation_without_text_fallback(self):
        post = p.load_content('2026-12-24')
        with patch.object(p, 'ROOT', self.temp), patch.object(p, 'copy_photo', side_effect=RuntimeError('unavailable')), patch.object(p, 'render') as render:
            with self.assertRaises(RuntimeError): p.prepare('2026-12-24', post)
        render.assert_not_called()
        self.assertFalse((self.temp / 'state').exists())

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

    def simulate(self, date, single=False):
        post = p.load_content(date)
        if single:
            key = 'photos' if 'photos' in post else 'slides'
            post[key] = post[key][:1]
        calls = []
        def photo_copy(photo, dest):
            dest.write_bytes(b'offline-photo')
        def api(method, path, token, **kwargs):
            if path == 'me/assigned_instagram_accounts':
                return {'data':[{'id':'17841478004134304','username':'watrmarkprintyourmark'}]}
            if method == 'GET': return {'status_code':'FINISHED'}
            calls.append((path, kwargs['data']))
            return {'id':str(len(calls))}
        with patch.object(p, 'ROOT', self.temp), patch.object(p, 'graph', side_effect=api), patch.object(p, 'copy_photo', side_effect=photo_copy), patch('builtins.print'):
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
        self.assertEqual(len(calls), 2 if len(p.media_items(post)) == 1 else len(p.media_items(post))+2)
        if 'photos' in post:
            media_calls = [data for path, data in calls if path.endswith('/media') and 'image_url' in data]
            self.assertEqual([data['alt_text'] for data in media_calls], [photo['alt'] for photo in post['photos']])
            self.assertTrue(all('is_ai_generated' not in data for _, data in calls))
        self.assertFalse((self.temp/'token.enc').exists())

    def test_single_image(self): self.simulate('2026-12-25', single=True)
    def test_text_cards_still_publish(self): self.simulate('2026-12-30')
    def test_carousel(self): self.simulate('2026-12-24')

    def test_brand_hashtags_are_added_and_normalized(self):
        post = p.load_content('2026-12-24')
        with patch.object(p, 'ROOT', self.temp):
            (self.temp / 'content').mkdir()
            for tags in [[], ['#NewYearNapkins'], ['#Watrmark', '#PrintYourMark', '#CocktailNapkins']]:
                post['hashtags'] = tags
                (self.temp / 'content' / '2026-12-24.json').write_text(json.dumps(post))
                loaded = p.load_content('2026-12-24')
                self.assertEqual(loaded['hashtags'][:2], ['#watrmark', '#printyourmark'])
                self.assertLessEqual(len(loaded['hashtags']), 5)
                for tag in tags:
                    if tag.lower() not in ['#watrmark', '#printyourmark']:
                        self.assertIn(tag, loaded['hashtags'])

    def test_invalid_content(self):
        with patch.object(p, 'ROOT', self.temp):
            (self.temp/'content').mkdir()
            for invalid in [[], {'slides':[None]}, {'slides':[]}, {'slides':[], 'photos':[]}, {'photos':[{}]}]:
                (self.temp/'content'/'2026-12-24.json').write_text(json.dumps(invalid))
                with self.assertRaises(ValueError): p.load_content('2026-12-24')

if __name__ == '__main__': unittest.main()
