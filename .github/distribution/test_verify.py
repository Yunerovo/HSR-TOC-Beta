"""Offline regression tests with synthetic public release metadata and ZIP files."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify as ci


def sample(tag):
    name = ci.ART if tag == "portraits" else ci.WINDOWS
    assets = [{
        "name": item,
        "size": 10,
        "digest": "sha256:" + ci.PINS.get(tag, "0" * 64),
        "browser_download_url": f"{ci.SITE}/releases/download/{tag}/{item}",
        "state": "uploaded",
    } for item in (name, name + ".sha256")]
    return {"tag_name": tag, "draft": False, "prerelease": "-beta" in tag,
            "html_url": f"{ci.SITE}/releases/tag/{tag}", "assets": assets}


class ReleaseChecks(unittest.TestCase):
    def test_numeric_order_ignores_art_and_date(self):
        rows = [sample(t) for t in ("portraits", "v0.1.2-beta.10", "v0.1.2-beta.2")]
        self.assertEqual(ci.select(rows, "v0.1.2-beta.2")[0], "v0.1.2-beta.10")
        self.assertEqual(ci.select(rows + [sample("v0.1.2")], "")[0], "v0.1.2")

    def test_missing_or_regressed_update(self):
        for rows in ([], [sample("portraits")], [sample("v0.1.0-beta")]):
            with self.assertRaises(ValueError):
                ci.select(rows, "")
        with self.assertRaises(ValueError):
            ci.select([sample("v0.1.1-beta")], "v0.1.2-beta")

    def test_flags_and_versions(self):
        for tag in ("v1.0.0-rc", "v1.2.3-beta.0", "v1.2.3-beta.01", "v01.0.0"):
            with self.assertRaises(ValueError):
                ci.validate_release(sample(tag))
        for changes in ({"draft": True}, {"prerelease": False}):
            with self.assertRaises(ValueError):
                ci.validate_release({**sample("v1.2.3-beta"), **changes})

    def test_asset_metadata_and_pins(self):
        for changes in ({"state": "starter"}, {"size": 0}, {"digest": None},
                        {"digest": "sha256:" + "0"*64}, {"browser_download_url": "https://example.org/"}):
            row = sample("v0.1.1-beta")
            row["assets"][0].update(changes)
            with self.assertRaises(ValueError):
                ci.validate_release(row)
        for name in ("my_roster.json", "code.zip", "debug.pdb"):
            row = sample("v0.1.1-beta")
            row["assets"].append({"name": name})
            with self.assertRaises(ValueError):
                ci.validate_release(row)

    def test_public_paths(self):
        self.assertTrue(ci.public_file("notes/v0.1.1-beta.md"))
        for name in ("src/main.rs", "account.json", "HANDOVER.md", "notes/internal.md"):
            self.assertFalse(ci.public_file(name))

    def test_sidecar_must_match_file(self):
        row = sample("v0.1.9-beta")
        data = {ci.WINDOWS: b"example", ci.WINDOWS + ".sha256": b"bad checksum"}
        for a in row["assets"]:
            payload = data[a["name"]]
            a.update(size=len(payload), digest="sha256:" + hashlib.sha256(payload).hexdigest())

        def fake_download(url, dest, limit):
            dest.write_bytes(data[dest.name])

        with tempfile.TemporaryDirectory() as folder, patch.object(ci, "download", fake_download):
            with self.assertRaisesRegex(ValueError, "checksum file mismatch"):
                ci.check_downloads(row, Path(folder))

    def test_unlisted_file_replacing_an_image(self):
        with tempfile.TemporaryDirectory() as folder:
            package = Path(folder) / "sample.zip"
            with ZipFile(package, "w") as out:
                for n in range(98):
                    out.writestr(f"角色立绘/{n}.png", b"sample")
                out.writestr("my_battle.json", b"{}")
            with self.assertRaisesRegex(ValueError, "Unexpected portrait file"):
                ci.inspect_package(package, "portraits")

    def test_program_tag_must_match(self):
        data = b"MZ" + bytes(58) + (64).to_bytes(4, "little") + b'PE\0\0\x64\x86const APP_VERSION = "v0.1.1-beta"'
        ci.check_program(data, "v0.1.1-beta")
        with self.assertRaises(ValueError):
            ci.check_program(data, "v0.1.2-beta")


if __name__ == "__main__":
    unittest.main(verbosity=2)
