import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from PIL import Image
import reels as r

class MediaTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.multiple(r, STATE=self.tmp / 'state', VIDEO=self.tmp / 'media', MP4=self.tmp/'converted.mp4'))
        r.STATE.mkdir()
        self.enterContext(patch.object(r.ig, 'ROOT', self.tmp))
        self.enterContext(patch.dict(r.os.environ, GITHUB_RUN_ID='1', GITHUB_RUN_ATTEMPT='1',
            GITHUB_OUTPUT=str(self.tmp/'out'), POST_DATE='', INSTAGRAM_TOKEN_INITIAL='mock',
            GITHUB_REPOSITORY='example/repo', GITHUB_SHA_PUBLIC='a'*40))
        self.enterContext(patch('requests.sessions.Session.request', side_effect=AssertionError('Network disabled')))
        self.account = self.enterContext(patch.object(r.ig, 'account_id', return_value='123'))
        self.graph = self.enterContext(patch.object(r.ig, 'graph', side_effect=[{'id':'container'}, {'id':'media'}, {'permalink':'https://www.instagram.com/reel/example/'}]))
        self.enterContext(patch.object(r.ig, 'await_ready'))
        def convert(source, dest):
            dest.write_bytes(b'converted-'+(source.read_bytes() if source.exists() else b'video'))
            return dict(video_sha256=r.hashlib.sha256(dest.read_bytes()).hexdigest(),
                        video_format='mp4-h264-aac-v1',duration_seconds=3.2,
                        width=720,height=1280,has_audio=True)
        self.convert = self.enterContext(patch.object(r.video_format,'prepare',side_effect=convert))
        self.host = self.enterContext(patch.object(r.video_host,'temporary_url'))
        self.host.return_value.__enter__.return_value='https://temporary.example/video.mp4'

    def client(self, data):
        client = MagicMock()
        response = client.get.return_value.__enter__.return_value
        response.status_code = 200
        response.iter_content.side_effect = lambda *a: iter([data])
        return client

    def test_empty_queue_skips_entire_day_without_meta(self):
        with patch.object(r, 'drive'), patch.object(r, 'videos', return_value=[]):
            r.main('prepare')
            self.assertTrue((r.STATE/f'{r.ig.post_day()}.skipped.json').exists())
            with patch.object(r, 'select') as select:
                r.main('prepare')
                select.assert_not_called()
        self.account.assert_not_called()
        self.graph.assert_not_called()

    def publish_media(self, data, mime):
        client = self.client(data)
        item = {'id':'one', 'size':str(len(data)), 'mimeType':mime}
        with patch.object(r, 'drive', return_value=client), patch.object(r, 'videos', return_value=[item]), patch.object(r.requests, 'post') as post:
            post.return_value.json.return_value = {'success':True}
            r.main('prepare')
            r.main('prepare')
            self.assertEqual(client.get.call_count, 1)
            with patch.dict(r.os.environ, GITHUB_RUN_ATTEMPT='2'):
                self.assertRaises(RuntimeError, r.main, 'publish')
            r.main('publish')
            r.main('publish')
            self.assertEqual(self.graph.call_count, 2 if mime.startswith('image/') else 3)
            self.assertIsNone(r.select(client))
            with patch.object(r, 'videos', return_value=[dict(item, id='copied-file')]):
                self.assertIsNone(r.select(client))
            return post.call_count

    def test_video_converts_once_and_deduplicates_original_copies(self):
        self.assertEqual(self.publish_media(b'video-bytes', 'video/quicktime'), 0)
        self.assertEqual(self.graph.call_args_list[0].kwargs['data']['media_type'], 'REELS')
        self.assertEqual(self.graph.call_args_list[0].kwargs['data']['video_url'],'https://temporary.example/video.mp4')
        self.convert.assert_called_once()
        self.assertEqual(r.VIDEO.read_bytes(),b'video-bytes')
        marker=json.loads((r.STATE/f'{r.ig.post_day()}.published.json').read_text())
        self.assertEqual(marker['video_sha256'],r.hashlib.sha256(r.MP4.read_bytes()).hexdigest())

    def test_png_image_publishes_jpeg_without_text_generation(self):
        source = self.tmp/'source.png'
        Image.new('RGBA', (640,800), 'white').save(source)
        self.assertEqual(self.publish_media(source.read_bytes(), 'image/png'), 0)
        data = self.graph.call_args_list[0].kwargs['data']
        self.assertIn('/public/'+r.ig.post_day()+'/drive.jpg', data['image_url'])
        self.assertNotIn('is_ai_generated', data)
        self.assertIn('#watrmark', data['caption'])

    def test_existing_legacy_video_attempt_blocks_repeat(self):
        (r.STATE/'old.attempted.json').write_text(json.dumps({'video_keys':[r.hashlib.sha256(b'one').hexdigest()]}))
        client = self.client(b'abc')
        with patch.object(r,'videos',return_value=[{'id':'one','size':'3'}]):
            self.assertIsNone(r.select(client))
        client.get.assert_not_called()

    def test_recursive_folder_listing_and_global_oldest_order(self):
        client = MagicMock()
        def get(url, params, **kwargs):
            folder = params['q'].split("'")[1]
            entries = {r.UPLOAD_ROOT:[{'id':'child','mimeType':'application/vnd.google-apps.folder'}],
                'child':[{'id':'photo','mimeType':'image/png','createdTime':'2026-01-01'}],
                '1zPSq7-97RymmaPfNFCLT2Ngu-VF2KxXF':[{'id':'video','mimeType':'video/mp4','createdTime':'2026-01-02'}]}
            response = MagicMock()
            response.json.return_value = {'files':entries.get(folder,[])}
            return response
        client.get.side_effect = get
        self.assertEqual([i['id'] for i in r.videos(client)], ['photo','video'])

    def test_missing_credentials_fail_without_fallback(self):
        with patch.dict(r.os.environ, DRIVE_SERVICE_ACCOUNT_JSON=''):
            self.assertRaisesRegex(RuntimeError, 'DRIVE_SERVICE_ACCOUNT_JSON', r.drive)
        self.graph.assert_not_called()

    def test_check_mode_never_creates_media_or_state(self):
        client = MagicMock()
        client.get.return_value.status_code = 200
        client.get.return_value.json.return_value = {'capabilities':{'canEdit':False,'canAddChildren':False}}
        with patch.object(r,'drive',return_value=client), patch.object(r,'videos',return_value=[]), patch.object(r,'select',return_value=None):
            r.main('check')
        self.account.assert_called_once()
        self.graph.assert_not_called()
        self.assertEqual(list(r.STATE.iterdir()), [])

    def test_check_rejects_edit_access(self):
        client = MagicMock()
        client.get.return_value.status_code = 200
        client.get.return_value.json.return_value = {'capabilities':{'canEdit':True}}
        with patch.object(r,'drive',return_value=client):
            self.assertRaisesRegex(RuntimeError,'Viewer only',r.main,'check')
        self.graph.assert_not_called()

    def test_upload_failure_reports_only_safe_machine_details(self):
        r.VIDEO.write_bytes(b'abc')
        response = MagicMock(status_code=400,ok=False)
        response.json.return_value = {'debug_info':{'type':'ProcessingFailed','message':'secret-placeholder'}}
        self.graph.side_effect = [{'id':'123','uri':'https://rupload.facebook.com/ig-api-upload/v27.0/123'}]
        with patch.object(r.requests,'post',return_value=response):
            with self.assertRaises(RuntimeError) as result:
                r.upload_reel('account','secret-placeholder','caption')
        self.assertIn('HTTP 400',str(result.exception))
        self.assertIn('ProcessingFailed',str(result.exception))
        self.assertNotIn('secret-placeholder',str(result.exception))

    def test_upload_never_sends_token_to_unexpected_host(self):
        self.graph.side_effect = [{'id':'123','uri':'https://example.com/ig-api-upload/123'}]
        with patch.object(r.requests,'post') as post:
            self.assertRaisesRegex(RuntimeError,'Unexpected',r.upload_reel,'account','token','caption')
        post.assert_not_called()

    def test_upload_diagnostic_never_publishes_or_records_attempt(self):
        with patch.object(r,'drive'),patch.object(r,'select',return_value={'kind':'video'}),patch.object(r,'upload_reel',return_value='container'):
            r.main('upload-check')
        self.graph.assert_not_called()
        self.assertEqual(list(r.STATE.iterdir()),[])

    def recovery_files(self):
        day=r.ig.post_day()
        original={'run':'failed:1','media_keys':['id','source'],'kind':'video'}
        (r.STATE/f'{day}.attempted.json').write_text(json.dumps(original))
        (r.STATE/f'{day}.upload-failed.json').write_text(json.dumps(dict(
            original,phase='upload',media_publish_called=False)))
        return day,original

    def test_recovery_preserves_original_attempt_and_requires_zero_posts(self):
        day,original=self.recovery_files()
        self.graph.side_effect=[{'data':[]}]
        with patch.object(r,'drive'),patch.object(r,'select',return_value={k:v for k,v in original.items() if k!='run'}):
            r.main('recover-prepare')
        self.assertEqual(json.loads((r.STATE/f'{day}.attempted.json').read_text()),original)
        recovery=json.loads((r.STATE/f'{day}.recovery.attempted.json').read_text())
        self.assertEqual(recovery['recovery_of'],'failed:1')
        self.assertEqual(recovery['run'],'1:1')

    def test_recovery_blocks_when_instagram_already_has_today_post(self):
        self.recovery_files()
        self.graph.side_effect=[{'data':[{'id':'existing','timestamp':r.ig.datetime.now(r.ig.INDIA).isoformat()}]}]
        with patch.object(r,'drive'),patch.object(r,'select') as select:
            self.assertRaisesRegex(RuntimeError,'already has a post',r.main,'recover-prepare')
            select.assert_not_called()

    def test_ambiguous_failure_blocks_recovery(self):
        day,original=self.recovery_files()
        (r.STATE/f'{day}.upload-failed.json').write_text(json.dumps(dict(original,
            phase='publish',media_publish_called=True)))
        self.assertRaisesRegex(RuntimeError,'recovery blocked',r.main,'recover-prepare')

    def test_conversion_recovery_preserves_both_prior_attempts(self):
        day,original=self.recovery_files()
        prior=dict(original,run='recovery:1',recovery_of=original['run'])
        prior_path=r.STATE/f'{day}.recovery.attempted.json'
        prior_path.write_text(json.dumps(prior))
        proof=r.STATE/f'{day}.upload-failed.json'
        proof.write_text(json.dumps(dict(prior,phase='upload',media_publish_called=False)))
        self.graph.side_effect=[{'data':[]}]
        with patch.object(r,'drive'),patch.object(r,'select',return_value=dict(media_keys=original['media_keys'],kind='video')):
            r.main('convert-prepare')
            r.main('convert-prepare')
        self.assertEqual(json.loads(prior_path.read_text()),prior)
        self.assertEqual(json.loads((r.STATE/f'{day}.attempted.json').read_text()),original)
        self.assertEqual(json.loads((r.STATE/f'{day}.conversion.attempted.json').read_text())['recovery_of'],'recovery:1')
        self.convert.assert_called_once()

    def test_conversion_recovery_blocks_stale_failure_proof(self):
        day,original=self.recovery_files()
        (r.STATE/f'{day}.recovery.attempted.json').write_text(json.dumps(dict(original,run='newer:1')))
        self.assertRaisesRegex(RuntimeError,'recovery blocked',r.main,'convert-prepare')
        self.convert.assert_not_called()

    def test_conversion_recovery_blocks_existing_youtube_attempt(self):
        day,_=self.recovery_files()
        (r.STATE/f'{day}.youtube-attempted.json').write_text('{}')
        self.assertRaisesRegex(RuntimeError,'YouTube already attempted',r.main,'convert-prepare')

    def test_conversion_failure_never_records_attempt(self):
        with patch.object(r,'drive'),patch.object(r,'select',return_value={'kind':'video','media_keys':['id','hash']}):
            self.convert.side_effect=RuntimeError('Conversion failed')
            self.assertRaisesRegex(RuntimeError,'Conversion failed',r.main,'prepare')
        self.assertEqual(list(r.STATE.iterdir()),[])

    def test_url_recovery_requires_latest_conversion_failure(self):
        day,original=self.recovery_files()
        converted=dict(original,run='converted:1')
        (r.STATE/f'{day}.conversion.attempted.json').write_text(json.dumps(converted))
        with self.assertRaisesRegex(RuntimeError,'recovery blocked'):
            r.main('url-prepare')
        (r.STATE/f'{day}.upload-failed.json').write_text(json.dumps(dict(converted,phase='upload',media_publish_called=False)))
        self.graph.side_effect=[{'data':[]}]
        with patch.object(r,'drive'),patch.object(r,'select',return_value=dict(media_keys=original['media_keys'],kind='video')):
            r.main('url-prepare')
        self.assertEqual(json.loads((r.STATE/f'{day}.url-recovery.attempted.json').read_text())['recovery_of'],'converted:1')
