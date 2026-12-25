"""Offline regression tests with synthetic public release metadata and ZIP files."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
from zipfile import ZipFile, ZipInfo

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

    def test_incremental_art_is_pinned_and_not_an_app(self):
        art = sample("portraits")
        art.update(tag_name=ci.ART_V2, prerelease=True, html_url=f"{ci.SITE}/releases/tag/{ci.ART_V2}")
        art["assets"] = [
            dict(name=name, state="uploaded", size=10, digest="sha256:" + checksum,
                 browser_download_url=f"{ci.SITE}/releases/download/{ci.ART_V2}/{name}")
            for package, checksum in ci.ART_DIGESTS.items()
            for name in (package, package + ".sha256")
        ]
        self.assertEqual(ci.select([art, sample("portraits"), sample("v0.2.0")], "")[0], "v0.2.0")
        for changes in ({"assets": art["assets"][:2]}, {"prerelease": False}):
            with self.assertRaises(ValueError):
                ci.validate_release({**art, **changes})
        art["assets"][2]["digest"] = "sha256:" + "0" * 64
        with self.assertRaises(ValueError):
            ci.validate_release(art)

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
        for name in ("notes/v0.1.1-beta.md", "images/icon.png", "images/search.webp"):
            self.assertTrue(ci.public_file(name))
        for name in ("src/main.rs", "account.json", "account/1.json", "HANDOVER.md", "notes/internal.md",
                     "images/other.png"):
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

    def test_injected_build_version(self):
        exe = b"MZ" + bytes(58) + (64).to_bytes(4, "little") + b'PE\0\0\x64\x86'
        page = b'const APP_VERSION = "v0.8.2"'
        injected = b"v0.1.6-beta" + ci.REPO.encode()
        ci.check_program(exe + injected + page, "v0.1.6-beta")
        for bad in (page + b"v0.1.6-beta", injected, injected + page + b"v0.1.5-beta" + ci.REPO.encode()):
            with self.assertRaises(ValueError):
                ci.check_program(exe + bad, "v0.1.6-beta")
        with self.assertRaises(ValueError):
            ci.check_program(exe + injected + page, "v0.8.2")

    def test_follow_archive_limits(self):
        def entry(name, size):
            item = ZipInfo(name)
            item.file_size = size
            return item

        archive = Mock()
        archive.infolist.return_value = [entry(ci.CV2, 83 * ci.MIB), entry(ci.EMPTY_MARKER, 0)]
        self.assertEqual(len(ci.zip_files(archive, 384 * ci.MIB, follow=True)), 2)
        with self.assertRaises(ValueError):
            ci.zip_files(archive, 256 * ci.MIB)
        for name, size in ((ci.CV2, 97 * ci.MIB), ("other.dll", 65 * ci.MIB),
                           ("other", 0), (ci.EMPTY_MARKER, 1), ("../other", 1)):
            archive.infolist.return_value = [entry(name, size)]
            with self.assertRaises(ValueError):
                ci.zip_files(archive, 384 * ci.MIB, follow=True)
        archive.infolist.return_value = [entry(str(i), 1) for i in range(2277)]
        ci.zip_files(archive, 384 * ci.MIB, follow=True)
        with self.assertRaises(ValueError):
            ci.zip_files(archive, 256 * ci.MIB)
        for count, size in ((2401, 1), (7, 60 * ci.MIB)):
            archive.infolist.return_value = [entry(str(i), size) for i in range(count)]
            with self.assertRaisesRegex(ValueError, "archive size"):
                ci.zip_files(archive, 384 * ci.MIB, follow=True)

    def test_follow_manifest_rejects_missing_changed_or_extra_files(self):
        tag = "v0.1.6-beta"
        name = ci.FOLLOW + "Follow.exe"
        images = {ci.APP + f"/assets/{i}.png": b"image" for i in range(1100)}
        def manifest(items):
            h = hashlib.sha256()
            for path, data in sorted(items.items()):
                h.update(path.encode() + b"\0" + hashlib.sha256(data).digest())
            return h.hexdigest()

        good = {name: b"helper"}
        exe = b"MZ" + bytes(58) + (64).to_bytes(4, "little") + b'PE\0\0\x64\x86'
        with tempfile.TemporaryDirectory() as folder, patch.object(ci, "IMAGE_SETS", [("v0.1.0-beta", 1102, manifest(images))]), \
                patch.dict(ci.FOLLOW_SETS, {tag: manifest(good)}):
            package = Path(folder) / "mock.zip"
            for bundle in (good, {}, {name: b"changed"}, {**good, ci.FOLLOW + "my_account.json": b"{}"}):
                with ZipFile(package, "w") as out:
                    out.writestr(f"{ci.APP}/{ci.APP}.exe", exe + f'const APP_VERSION = "{tag}"'.encode())
                    out.writestr(f"{ci.APP}/README-使用说明.md", "# 星铁排轴计算器使用说明")
                    for k, v in {**images, **bundle}.items():
                        out.writestr(k, v)
                if bundle == good:
                    ci.inspect_package(package, tag)
                else:
                    with self.assertRaisesRegex(ValueError, "Follow component"):
                        ci.inspect_package(package, tag)

    def test_image_set_follows_the_release_that_added_files(self):
        old, new = ci.IMAGE_SETS[-1], ci.IMAGE_SETS[0]
        for tag, row in (("v0.1.0-beta", old), ("v0.1.6-beta", old), ("v0.2.0-beta", new),
                         ("v0.2.0", new), ("v1.0.0", new)):
            self.assertEqual(ci.image_set(tag), row[1:])

    def test_sync_component_needs_its_notices_and_nothing_else(self):
        tag = "v0.2.0"
        exe = b"MZ" + bytes(58) + (64).to_bytes(4, "little") + b'PE\0\0\x64\x86'
        images = {ci.APP + f"/assets/{i}.png": b"image" for i in range(1100)}
        notice = b"MIT License\nCopyright (c) 2024 IceDynamix"
        good = {name: notice for name in ci.SYNC_FILES} | {ci.SYNC_EXE: exe}
        helper = {ci.FOLLOW + "Follow.exe": b"helper"}

        def manifest(items):
            h = hashlib.sha256()
            for path, data in sorted(items.items()):
                h.update(path.encode() + b"\0" + hashlib.sha256(data).digest())
            return h.hexdigest()

        dropped = dict(good)
        del dropped[ci.SYNC + "licenses/reliquary.txt"]
        cases = (
            (good, tag, None),
            (dropped, tag, "game sync files"),
            ({**good, ci.SYNC + "capture.log": b"data"}, tag, "game sync files"),
            ({**good, ci.SYNC + "licenses/reliquary.txt": b"MIT License"}, tag, "copyright notice"),
            ({**good, ci.SYNC_EXE: b"script"}, tag, "Windows x64"),
            (good, "v0.1.6-beta", "game sync files"),
        )
        with tempfile.TemporaryDirectory() as folder, patch.object(ci, "IMAGE_SETS", [("v0.1.0-beta", 1102, manifest(images))]), \
                patch.dict(ci.FOLLOW_SETS, {t: manifest(helper) for t in (tag, "v0.1.6-beta")}):
            package = Path(folder) / "mock.zip"
            for sync, version, problem in cases:
                with ZipFile(package, "w") as out:
                    out.writestr(f"{ci.APP}/{ci.APP}.exe", exe + f'const APP_VERSION = "{version}"'.encode())
                    out.writestr(f"{ci.APP}/README-使用说明.md", "# 星铁排轴计算器使用说明")
                    for name, data in {**images, **helper, **sync}.items():
                        out.writestr(name, data)
                if problem is None:
                    ci.inspect_package(package, version)
                else:
                    with self.assertRaisesRegex(ValueError, problem):
                        ci.inspect_package(package, version)

    def test_metadata_fallback_never_authenticates_downloads(self):
        error = ci.HTTPError(ci.FEED, 403, "limited", {}, None)
        with patch.dict(ci.os.environ, FEED_TOKEN="dummy"), patch.object(ci, "urlopen", side_effect=error), \
                patch.object(ci.http.client, "HTTPSConnection") as connect, tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "feed"
            response = connect.return_value.getresponse.return_value
            response.status = 200
            response.read.return_value = b"[]"
            ci.download(ci.FEED, target, 100)
            self.assertEqual(target.read_bytes(), b"[]")
            connect.assert_called_once_with("api.github.com", timeout=60)
            with self.assertRaises(RuntimeError):
                ci.download(ci.SITE + "/releases/download/tag/file.zip", target, 100)
            connect.assert_called_once()
            response.status = 302
            with self.assertRaises(ValueError):
                ci.download(ci.FEED, target, 100)
            response.status = 200
            with self.assertRaises(ValueError):
                ci.download(ci.FEED, target, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
