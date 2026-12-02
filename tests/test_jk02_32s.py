import unittest

from src.jk_frame import PREAMBLE
from src.jk02_32s import decode_jk02_32s


def frame32():
    f = bytearray(300)
    f[:4] = PREAMBLE
    f[4] = 2
    # JK02_32S cell voltages (slots 1-4), plus 32S field offsets.
    for i, v in enumerate((3300, 3310, 3320, 3290)):
        f[6 + i * 2:8 + i * 2] = v.to_bytes(2, "little")
    f[70:74] = (15).to_bytes(4, "little")  # enabled cells bitmask at 54+16
    # Later region is offset 32.
    f[150:154] = (13000).to_bytes(4, "little")  # voltage mV at 118+32
    f[158:162] = (1000).to_bytes(4, "little", signed=True) # current mA at 126+32
    f[173] = 75 # SOC at 141+32
    f[174:178] = (100000).to_bytes(4, "little") # remain Ah milli
    f[178:182] = (200000).to_bytes(4, "little") # nominal Ah milli
    f[299] = sum(f[:299]) & 0xFF
    return bytes(f)


class DecoderTests(unittest.TestCase):
    def test_decodes_values(self):
        m = decode_jk02_32s(frame32())
        self.assertEqual(m.voltage, 13.0)
        self.assertEqual(m.current, 1.0)
        self.assertEqual(m.power, 13.0)
        self.assertEqual(m.soc, 75)
        for actual, expected in zip(m.cell_voltages, (3.3, 3.31, 3.32, 3.29)):
            with self.subTest(cell_voltage=expected):
                self.assertAlmostEqual(actual, expected)
        self.assertAlmostEqual(m.min_cell_voltage, 3.29)
        self.assertAlmostEqual(m.max_cell_voltage, 3.32)
        self.assertAlmostEqual(m.delta_cell_voltage, 0.03)
        self.assertEqual(m.full_capacity_ah, 200.0)

    def test_rejects_non_cell_info(self):
        f = bytearray(frame32())
        f[4] = 3
        f[299] = sum(f[:299]) & 0xFF
        with self.assertRaises(ValueError):
            decode_jk02_32s(bytes(f))


if __name__ == "__main__":
    unittest.main()
