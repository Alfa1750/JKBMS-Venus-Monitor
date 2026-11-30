import unittest

from src.jk_frame import FrameAssembler, FrameError, PREAMBLE, validate_frame


def make_frame(payload_byte=0):
    frame = bytearray(300)
    frame[:4] = PREAMBLE
    frame[4] = 0x02
    frame[5:299] = bytes([payload_byte]) * 294
    frame[299] = sum(frame[:299]) & 0xFF
    return bytes(frame)


class FrameTests(unittest.TestCase):
    def test_validate_valid(self):
        self.assertEqual(validate_frame(make_frame()), make_frame())

    def test_checksum(self):
        bad = bytearray(make_frame())
        bad[80] ^= 1
        with self.assertRaises(FrameError):
            validate_frame(bytes(bad))

    def test_wrong_length(self):
        with self.assertRaises(FrameError):
            validate_frame(bytes(299))

    def test_split_notifications(self):
        f = make_frame()
        a = FrameAssembler()
        self.assertEqual(a.feed(f[:31]), [])
        self.assertEqual(a.feed(f[31:180]), [])
        self.assertEqual(a.feed(f[180:]), [f])

    def test_noise_and_resync(self):
        f = make_frame()
        a = FrameAssembler()
        self.assertEqual(a.feed(b"noise"+f[:3]), [])
        self.assertEqual(a.feed(f[3:]), [f])

    def test_multiple_frames(self):
        a = FrameAssembler()
        f1, f2 = make_frame(1), make_frame(2)
        self.assertEqual(a.feed(f1+f2), [f1, f2])

    def test_invalid_frame_resynchronizes_to_following_frame(self):
        a = FrameAssembler()
        bad = bytearray(make_frame(1))
        bad[80] ^= 0x01
        good = make_frame(2)
        self.assertEqual(a.feed(bytes(bad)+good), [good])


if __name__ == "__main__":
    unittest.main()
