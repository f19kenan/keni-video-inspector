import unittest
from inspector import fps, summarize

class InspectorTests(unittest.TestCase):
    def test_fraction(self):
        self.assertEqual(fps('30000/1001'), 29.97)
        self.assertIsNone(fps('0/0'))
        self.assertIsNone(fps(None))
    def test_hdr(self):
        result = summarize({'streams': [{'codec_type':'video','color_transfer':'smpte2084','avg_frame_rate':'60/1','width':1080,'height':1920,'codec_name':'hevc'}]})
        self.assertEqual(result['dynamic_range_signal'], 'HDR (PQ)')
        self.assertEqual(result['fps'], 60)
    def test_empty(self):
        self.assertEqual(summarize({})['dynamic_range_signal'], 'Unknown / not signaled')
        self.assertIn('No video stream found.', summarize({})['short_form_notes'])
    def test_cover_art(self):
        self.assertIsNone(summarize({'streams':[{'codec_type':'video','disposition':{'attached_pic':1}}]})['video_codec'])
