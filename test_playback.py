import unittest
from playback import Playback
class Tests(unittest.TestCase):
    def test_repeats_rounds(self):
        p=Playback(5,2); count=1
        while p.advance(3):count+=1
        self.assertEqual(count,30)
    def test_skip(self):
        p=Playback(10,1)
        self.assertTrue(p.advance(2,False)); self.assertEqual((p.index,p.play),(1,1))
        self.assertFalse(p.advance(2,False))
    def test_single(self):
        self.assertFalse(Playback().advance(1))
    def test_custom(self):
        p=Playback(20,1); count=1
        while p.advance(1):count+=1
        self.assertEqual(count,20)
if __name__=='__main__':unittest.main()
