import hashlib
import tempfile
import unittest
from pathlib import Path
import video_format as v


class ConversionTests(unittest.TestCase):
    def setUp(self):
        self.root=Path(self.enterContext(tempfile.TemporaryDirectory()))

    def fixture(self, audio=True):
        source=self.root/'source.mov'
        args=['ffmpeg','-nostdin','-v','error','-f','lavfi','-i','color=c=blue:s=320x568:r=25:d=3.2']
        if audio:
            args+=['-f','lavfi','-i','anullsrc=r=44100:cl=mono','-shortest']
        args+=['-c:v','mpeg4','-c:a','pcm_s16le','-t','3.2',str(source)]
        v.run(args)
        return source

    def test_actual_mov_conversion_preserves_source_and_duration(self):
        source=self.fixture()
        original=hashlib.sha256(source.read_bytes()).hexdigest()
        dest=self.root/'ready.mp4'
        record=v.prepare(source,dest)
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),original)
        self.assertNotEqual(record['video_sha256'],original)
        self.assertTrue(record['has_audio'])
        self.assertEqual((record['width'],record['height']),(320,568))
        self.assertAlmostEqual(record['duration_seconds'],3.2,delta=.2)
        self.assertEqual(v.probe(dest)['streams'][0]['codec_name'],'h264')

    def test_silent_video_does_not_gain_audio(self):
        record=v.prepare(self.fixture(audio=False),self.root/'ready.mp4')
        self.assertFalse(record['has_audio'])

    def test_corrupt_file_fails_without_output(self):
        source=self.root/'bad.mov'
        source.write_bytes(b'not a video')
        self.assertRaises(RuntimeError,v.prepare,source,self.root/'ready.mp4')
        self.assertFalse((self.root/'ready.mp4').exists())
