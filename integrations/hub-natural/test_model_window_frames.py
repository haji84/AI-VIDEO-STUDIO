"""Synthetic-only tests; no owner media, model, network or output files."""
import base64
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from model_window_frames import extract_window_strip
from pipeline import Hold, sha_file


@unittest.skipUnless(shutil.which('ffmpeg'), 'FFmpeg required')
class WindowFramesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        cls.file = cls.root / 'synthetic.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                        'testsrc2=size=320x240:rate=10:duration=4', '-c:v', 'libx264',
                        '-pix_fmt', 'yuv420p', str(cls.file)], check=True, timeout=30)
        cls.digest = sha_file(cls.file)

    def extract(self, **overrides):
        return extract_window_strip(self.root, self.file.name,
            dict(sourceSha256=self.digest, start=0., end=3.) | overrides)

    def test_real_strip_decodes_and_times_are_ordered(self):
        result = self.extract()
        self.assertEqual(result['requestedTimes'], [.75, 1.5, 2.25])
        self.assertEqual(len(set(result['observedTimes'])), 3)
        for requested, actual in zip(result['requestedTimes'], result['observedTimes']):
            self.assertLessEqual(abs(requested-actual), .25)
            self.assertTrue(0 < actual < 3)
        decoded = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'image2pipe',
            '-i', 'pipe:0', '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1'],
            input=base64.b64decode(result['image'], validate=True), capture_output=True,
            check=True, timeout=30)
        self.assertEqual(len(decoded.stdout), 768*144*3)
        self.assertEqual(sha_file(self.file), self.digest)
        self.assertEqual(list(self.root.iterdir()), [self.file])

    def test_wrong_sha_holds(self):
        with self.assertRaisesRegex(Hold, 'WINDOW_FRAME_SHA_MISMATCH'):
            self.extract(sourceSha256='0'*64)

    def test_missing_frames_hold(self):
        with self.assertRaises(Hold):
            self.extract(start=4., end=5.)

    def test_unresolvable_short_window_holds(self):
        with self.assertRaises(Hold):
            self.extract(start=1.001, end=1.01)

    def test_invalid_numbers_hold(self):
        for end in (True, float('nan'), 10**1000, 0.):
            with self.subTest(end=type(end).__name__), self.assertRaises(Hold):
                self.extract(end=end)

    def test_absolute_path_holds(self):
        with self.assertRaises(Hold):
            extract_window_strip(self.root, str(self.file),
                dict(sourceSha256=self.digest, start=0., end=3.))


if __name__ == '__main__':
    unittest.main()
