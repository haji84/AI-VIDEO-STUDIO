import base64
import io
from pathlib import Path
import subprocess
import tempfile
import unittest

import numpy as np
from PIL import Image

from engine.direction_frames import contact_sheet
from engine.highlight_candidates import _choose_moments, _visual_signal, discover
from engine.media_tools import resolve_tools


class HighlightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.folder = Path(cls.temp.name)
        cls.ff = resolve_tools()['ffmpeg']

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def clip(self, name, duration, pattern=None, audio=None, gop=2):
        path = self.folder/(name+'.mp4')
        args = [self.ff, '-v','error','-nostdin','-y','-f','lavfi','-i',
                f'color=black:s=96x54:r=4:d={duration}']
        if audio:
            args += ['-f','lavfi','-i',f'aevalsrc={audio}:s=8000:d={duration}']
        if pattern:
            args += ['-vf',pattern]
        subprocess.run(args+['-c:v','libx264','-threads','1','-g',str(gop),
            '-sc_threshold','0','-c:a','aac','-shortest',str(path)],check=True)
        return str(path)

    def test_quiet_visual_event_after_previous_sample_and_late_event(self):
        file = self.clip('quiet',60,
            "drawbox=x=9:y=3:w=60:h=47:c=white:t=fill:enable='between(t,6,7)',"
            "drawbox=x=36:y=0:w=53:h=53:c=white:t=fill:enable='between(t,54,55)'")
        result = contact_sheet([dict(path=file,durationSec=60)],highlights=True)
        detected = [s for s in result['samples'] if s.get('highlight')]
        self.assertTrue(any(5.5 <= s['at'] <= 7.5 for s in detected))
        self.assertTrue(any(53.5 <= s['at'] <= 55.5 for s in detected))
        self.assertTrue(all(s['highlight']['audio'] is None for s in detected))
        self.assertLessEqual(len(result['samples']),7)
        for s in result['samples']:
            with Image.open(io.BytesIO(base64.b64decode(s['contextImage']))) as image:
                self.assertEqual(image.size,(768,144))
            self.assertEqual(s['contextTimes'][1],s['at'])
        self.assertEqual(result['scans'][0]['frames'],120)

    def test_audio_peak_in_static_footage_and_flat_signal(self):
        file = self.clip('audio',35,audio="0.4*sin(2*PI*440*t)*between(t\\,23\\,24)")
        found,_ = discover(self.ff,file,35,True,7)
        self.assertTrue(any(22.5<=t<=24 and sig and sig['audio']>.3 and sig['visual']==0
                            for t,sig in found))
        flat = self.clip('sustained',35,audio="0.4*sin(2*PI*440*t)")
        found,_ = discover(self.ff,flat,35,True,7)
        self.assertTrue(all(sig is None for _,sig in found))
        self.assertGreater(found[-1][0],30)

    def test_long_source_reaches_end_and_sparse_keyframes_trigger_full_scan(self):
        draw = "drawbox=x=0:y=0:w=96:h=54:c=white:t=fill:enable='between(t,95,96)'"
        for gop, expected in [(4,'keyframes'),(60,'2fps')]:
            file=self.clip('long'+str(gop),100,draw,gop=gop)
            found, report=discover(self.ff,file,100,False,7)
            self.assertEqual(report['mode'],expected)
            self.assertGreaterEqual(report['lastSec'],99)
            self.assertTrue(any(sig and 94<=at<=97 for at,sig in found))

    def test_tiny_source_and_old_sheet_remain_usable(self):
        file=self.clip('tiny',.25)
        for highlights in (False,True):
            result=contact_sheet([dict(path=file,durationSec=.25)],highlights=highlights)
            self.assertEqual(len(result['samples']),1)
            self.assertEqual(result['samples'][0]['at'],0)
            self.assertNotIn('highlight',result['samples'][0])
            self.assertEqual('contextImage' in result['samples'][0],highlights)
            self.assertEqual('scans' in result,highlights)

    def test_sustained_visual_movement_is_not_a_repeated_peak(self):
        frames=np.tile(np.array([30,130],np.uint8),100)[:,None].repeat(576,axis=1)
        scores=_visual_signal(np.arange(200)/2,frames,200)
        self.assertEqual(np.count_nonzero(scores[5:]),0)

    def test_strong_candidates_cover_the_recording_and_quiet_regions_stay_quiet(self):
        times = np.arange(600)/2
        frames = np.zeros((600, 576), np.uint8)
        # Dense early peaks followed by several weaker but distinct late ones.
        peaks = [*range(4, 95, 6), 150, 240, 330, 440, 565]
        for n, idx in enumerate(peaks):
            frames[idx] = 250-n*5
        visual = _visual_signal(times, frames, len(frames))
        self.assertGreater(visual[4], visual[565])
        self.assertLess(visual[4], 1)
        picks = _choose_moments(times, frames, visual, None, 300, 7)
        events = [time for time, signal in picks if signal]
        self.assertEqual(len({int(t//50) for t in events}),6)
        self.assertTrue(all(min(abs(t-i/2) for i in peaks)<=.5 for t in events))
        sparse = visual.copy()
        sparse[100:] = 0
        contextual = _choose_moments(times, frames, sparse, None, 300, 7)
        self.assertTrue(all(t<50 for t, sig in contextual if sig))
        self.assertTrue(any(t>250 and sig is None for t, sig in contextual))
