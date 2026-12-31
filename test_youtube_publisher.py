import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock,patch
import youtube_publisher as y

class YouTubeTests(unittest.TestCase):
    def setUp(self):
        self.root=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.source=self.root/'video.mov'
        self.source.write_bytes(b'owner video')
        self.enterContext(patch.dict(os.environ,YOUTUBE_ENABLED='true',GITHUB_RUN_ID='test',GITHUB_RUN_ATTEMPT='1'))
        self.enterContext(patch('requests.sessions.Session.request',side_effect=AssertionError('Network disabled')))
        self.client=MagicMock()
        self.client.channels().list().execute.return_value={'items':[{'id':y.CHANNEL_ID}]}
        self.client.videos().insert().next_chunk.return_value=(None,{'id':'abcdefghijk'})
        self.client.videos().list().execute.return_value={'items':[{'status':{'uploadStatus':'processed','privacyStatus':'public'}}]}
        self.enterContext(patch.object(y,'service',return_value=self.client))
        self.marker={'kind':'video','youtube_required':True,'media_keys':['id-hash',hashlib.sha256(self.source.read_bytes()).hexdigest()]}

    def test_upload_same_bytes_general_audience_and_skip_repeat(self):
        y.publish('2026-12-31',self.marker,self.source,'#watrmark #printyourmark',self.root)
        data=self.client.videos().insert.call_args.kwargs
        self.assertFalse(data['body']['status']['selfDeclaredMadeForKids'])
        self.assertEqual(data['body']['status']['privacyStatus'],'public')
        self.assertEqual(data['media_body'].getbytes(0,100),b'owner video')
        self.assertTrue((self.root/'2026-12-31.youtube-published.json').exists())
        before=self.client.videos().insert.call_count
        y.publish('2026-12-31',self.marker,self.source,'caption',self.root)
        self.assertEqual(self.client.videos().insert.call_count,before)

    def test_wrong_channel_blocks_before_attempt(self):
        self.client.channels().list().execute.return_value={'items':[{'id':'wrong-channel'}]}
        self.assertRaisesRegex(RuntimeError,'does not match',y.publish,'2026-12-31',self.marker,self.source,'caption',self.root)
        self.assertFalse((self.root/'2026-12-31.youtube-attempted.json').exists())

    def test_private_upload_is_not_reported_as_public_and_never_retried(self):
        self.client.videos().list().execute.return_value={'items':[{'status':{'uploadStatus':'processed','privacyStatus':'private'}}]}
        self.assertRaises(RuntimeError,y.publish,'2026-12-31',self.marker,self.source,'caption',self.root)
        self.assertTrue((self.root/'2026-12-31.youtube-submitted.json').exists())
        self.assertFalse((self.root/'2026-12-31.youtube-published.json').exists())
        self.assertRaisesRegex(RuntimeError,'already attempted',y.publish,'2026-12-31',self.marker,self.source,'caption',self.root)

    def test_disabled_or_image_post_never_uploads(self):
        y.publish('2026-12-31',{'kind':'image'},self.source,'caption',self.root)
        self.assertEqual(list(self.root.iterdir()),[self.source])
        with patch.dict(os.environ,YOUTUBE_ENABLED='false'):
            self.assertIsNone(y.check())

    def test_exception_is_sanitized_and_attempt_retained(self):
        self.client.videos().insert().next_chunk.side_effect=RuntimeError('secret-placeholder')
        with self.assertRaises(RuntimeError) as result:
            y.publish('2026-12-31',self.marker,self.source,'caption',self.root)
        self.assertNotIn('secret-placeholder',str(result.exception))
        self.assertTrue((self.root/'2026-12-31.youtube-attempted.json').exists())

    def test_converted_bytes_are_pinned_separately_from_source_deduplication(self):
        self.marker['video_sha256']=hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.marker['media_keys'][1]='original-drive-source-hash'
        y.publish('2026-12-31',self.marker,self.source,'caption',self.root)
        record=json.loads((self.root/'2026-12-31.youtube-published.json').read_text())
        self.assertEqual(record['media_keys'][1],'original-drive-source-hash')
        self.assertEqual(record['video_sha256'],self.marker['video_sha256'])
