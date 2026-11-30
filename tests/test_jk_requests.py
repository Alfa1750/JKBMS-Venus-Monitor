import unittest
from src.jk_requests import build_read_request


class ReadRequestTests(unittest.TestCase):
    def test_request_structure(self):
        for command in (0x96, 0x97):
            f = build_read_request(command)
            self.assertEqual(len(f), 20)
            self.assertEqual(f[:4], bytes((0xAA, 0x55, 0x90, 0xEB)))
            self.assertEqual(f[4], command)
            self.assertEqual(f[5:19], bytes(14))
            self.assertEqual(f[19], sum(f[:19]) & 0xff)

    def test_forbidden_commands(self):
        for command in (0x9B, 0xA0, 0xFF, 0x00):
            with self.assertRaises(ValueError):
                build_read_request(command)


if __name__ == "__main__":
    unittest.main()
