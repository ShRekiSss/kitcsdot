import os
import tempfile
import unittest

from core import steam_detect

VDF = '''"users"
{
	"76561198000000001"
	{
		"AccountName"		"alpha"
		"PersonaName"		"Alpha Cat"
	}
	"76561198000000002"
	{
		"AccountName"		"beta"
		"PersonaName"		"Beta Cat"
	}
}
'''


class TestSteamDetect(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.steam_path = os.path.join(self.tmp.name, "steam.exe")
        userdata = os.path.join(self.tmp.name, "userdata")
        os.makedirs(userdata)
        self.vdf_path = os.path.join(userdata, "loginusers.vdf")
        with open(self.vdf_path, "w", encoding="utf-8") as f:
            f.write(VDF)

    def tearDown(self):
        self.tmp.cleanup()

    def test_local_accounts(self):
        accounts = steam_detect.local_accounts(self.steam_path)
        self.assertEqual(len(accounts), 2)
        self.assertEqual(accounts[0], ("76561198000000001", "alpha", "Alpha Cat"))
        self.assertEqual(accounts[1][0], "76561198000000002")

    def test_local_accounts_missing(self):
        self.assertEqual(steam_detect.local_accounts(""), [])
        # другой каталог, где нет userdata/loginusers.vdf
        missing = os.path.join(self.tmp.name, "missing", "steam.exe")
        self.assertEqual(steam_detect.local_accounts(missing), [])

    def test_find_steam_type(self):
        self.assertIsInstance(steam_detect.find_steam(), str)

    def test_is_steam_running_type(self):
        self.assertIsInstance(steam_detect.is_steam_running(), bool)


if __name__ == "__main__":
    unittest.main()
