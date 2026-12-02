import unittest

from core.http_client import steam32_to_steam64, steam64_to_steam32


class TestSteamIdConversion(unittest.TestCase):
    def test_roundtrip(self):
        steam64 = "76561198000000000"
        steam32 = steam64_to_steam32(steam64)
        self.assertEqual(steam32, str(76561198000000000 - 76561197960265728))
        self.assertEqual(steam32_to_steam64(steam32), steam64)

    def test_invalid(self):
        self.assertEqual(steam64_to_steam32("not-a-number"), "")
        self.assertEqual(steam32_to_steam64(""), "")

    def test_int_input(self):
        self.assertEqual(steam64_to_steam32(76561197960265729), "1")


if __name__ == "__main__":
    unittest.main()
