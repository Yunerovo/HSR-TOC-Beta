"""Anonymous checks of published files. Never extract archives or execute downloads."""
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zipfile import ZipFile

REPO = "Yunerovo/HSR-TOC-Beta"
SITE = "https://github.com/" + REPO
FEED = "https://api.github.com/repos/" + REPO + "/releases"
APP = "HSR-Timeline-Solver"
WINDOWS = APP + "-windows-x64.zip"
ART = "HSR-Portraits.zip"
ART_V2 = "portraits-v2"
FULL = "HSR-Portraits-101.zip"
PATCH = "HSR-Portraits-99-to-101.zip"
ART_PACKS = {"portraits": {ART: 99}, ART_V2: {FULL: 101, PATCH: 2}}
ART_DIGESTS = {
    FULL: "fbeb9ee2506bd5305c8b3b0121d39a58120fbf59e9f66c8e077b1989f365156c",
    PATCH: "fa66a7279aaa482c3028be3c7a239fe665dbd876e7d0fb0ced1fc9c7b067b6b3",
}
MIB = 1024 * 1024
# Independent baselines from public, previously verified downloads.
PINS = {
    "v0.2.9": "643456b8de7746e6f85f84036d790a7c5c1655d966eeb751723b9bac4b14fd4f",
    "v0.2.8": "565ff1123e9c5c4cbc26a3d52966320b1913b6d23c929252b49060116d10a6b2",
    "v0.2.7": "8279d127516622e6b63cf032bf37c5a8e76743aa194af5a6f26fdbf3674b7b7a",
    "v0.2.6": "b5e380b6b6155503ffb7b38a7f0552a3e6001b20b6e44cdaac243e60083adc43",
    "v0.2.5": "0b82b2f41b936d97351fe1f9a5ab86ae735281e2c4ac6b6ef6552114e1e61dd4",
    "v0.2.4": "a2c50ea9d41dce1ce3b7c6902f631913a2bac785a0f7a2796c6871a7c3b21d07",
    "v0.2.3": "dc31a69b035cd095c3d5f320a79d68d201c17c39595dddeb6fd2925f7e59bb5e",
    "v0.2.2": "6582a82320a0d82221716f5bc85aa2802303224479c70fd6075d53803c41eb72",
    "v0.2.1": "5cd2f5fc5d4ea904f7059293e11ad416907526ff3ab284e5c6dc0ebc36d471aa",
    "v0.2.0": "0748b44f97ff150957a50f7aafd4b87096c86f3cb4f791581e697c8c2c392d0f",
    "v0.1.6-beta": "2ef211d960045ea15a1a82fe33f6e4f90ecdaed10e529012cd64e9edaa0e4d6a",
    "v0.1.5-beta": "1545eb4d5cfa4fb6382a8c6fc5f110a941f47ba7aab8d89b070df0c2bd926b69",
    "v0.1.2-beta": "2201de1527f74856e81757eacd95516eb5b0687cce38f5365b3aeaff70548a56",
    "portraits": "d4fffbbfc7030d63463e6a19c581998b9ab1290bc5d82f79370877ea4b0daba7",
    "v0.1.0-beta": "bf618c0cdf9f7dc8921fd22018bc57c45e2724c79faa075503b1be288a47ec99",
    "v0.1.1-beta": "b61d7160035779fae9a2b7ff43317515e9b3791f5ae7e47f9b036c7d715e007d",
}
# Number of files outside follow/ and sync/, then the hash of sorted public image
# paths, NUL separators and binary image digests. Newest entry first.
IMAGE_SETS = [
    ("v0.2.0-beta", 1118, "72751a6e75a1a4b7a15948475c77011bce3de12813020e11047847a10ef7e35a"),
    ("v0.1.0-beta", 1102, "83ea2cd992d85e3789f05c5c63b1dec54f511cd2478c26a93094f47a27015012"),
]
TAG = r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-beta(?:\.([1-9][0-9]*))?)?"
# Each reviewed Follow bundle has its own path + content manifest. An
# unrecognized build must not silently widen the public file allowlist.
FOLLOW_SETS = {
    "v0.2.9": "d3f18cc2311c1c118698547abf71e1196a97501ef900dd3f632bb0d4acf55b62",
    "v0.2.8": "0edf0d9c8900a8f8ab797d617fcf34a65cf2e380381d0b4303e06696241a37a9",
    "v0.2.7": "8c49dcf4bac6887edd8a9da10703afc9a47922897f456b8993cbba7e6371e369",
    "v0.2.6": "3c2d6611285c87678b2da681b68973a31fe9d7d1e4d538e52a3c1eaa5f1e2758",
    "v0.2.5": "e7b0c2e6c94fdc686f50633df991f2a06af0ea5ea7cbecc28171953ea36b625e",
    "v0.2.4": "e769a7c6555d6ef3c956d73cb11f6791c8dcd017fec3de51acd49557ed4947b9",
    "v0.2.3": "0e93e2296bed62d5f0c3c7e5d24b65a1de1cf3960dd95a29349017cd311207de",
    "v0.2.2": "0a83e20edcb42dc8bca20d7131b5ea16c7ab1aab344db49ff9ec78b1ddb0d055",
    "v0.2.1": "4368ab47f192f10508fab97a32200aa8fe00f6c4f9b62748069b63e18d7204cd",
    "v0.2.0": "84a71b7387885270cc2c91758fe882432cfb3b11e1f5103a463dc033cda7cc93",
    "v0.1.6-beta": "0c6752cabe7cade1bd8767eb7d3f2458ddb2aa813c6d162527aafe93537c5d5b",
}
FOLLOW = APP + "/follow/"
CV2 = FOLLOW + "_internal/cv2/cv2.pyd"
EMPTY_MARKER = FOLLOW + "_internal/numpy-2.5.4.dist-info/REQUESTED"
# The game sync component is adapted from MIT licensed code, so its notices are required.
SYNC = APP + "/sync/"
SYNC_EXE = SYNC + "Sync.exe"
SYNC_NOTICES = {SYNC + "licenses/reliquary-archiver.txt", SYNC + "licenses/reliquary.txt"}
SYNC_FILES = SYNC_NOTICES | {SYNC_EXE, SYNC + "licenses/ThirdParty.txt"}
PUBLIC_FILES = {
    "README.md", ".github/workflows/distribution.yml",
    # Older release tags still contain the PNG.
    "images/replay.png", "images/icon.png", "images/search.webp", "images/lineup.webp",
    "images/character.webp", "images/replay.webp", "images/accounts.webp",
    ".github/distribution/verify.py", ".github/distribution/test_verify.py",
    ".github/ISSUE_TEMPLATE/01-calculation.md", ".github/ISSUE_TEMPLATE/02-search.md",
    ".github/ISSUE_TEMPLATE/03-desktop.md", ".github/ISSUE_TEMPLATE/04-suggestion.md",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def public_file(name):
    return name in PUBLIC_FILES or bool(re.fullmatch(r"notes/" + TAG + r"\.md", name))


def check_repository():
    index = subprocess.check_output(["git", "ls-files", "--stage", "-z"])
    for record in index.rstrip(b"\0").split(b"\0"):
        meta, path = record.split(b"\t", 1)
        require(meta.startswith(b"100644 ") and public_file(path.decode()),
                "Unexpected tracked file or mode in public checkout")
    print("Public checkout matches the distribution file list")


def version(tag):
    match = re.fullmatch(TAG, tag)
    require(match is not None, "Unsupported release tag")
    major, minor, patch, beta, serial = match.groups()
    key = int(major), int(minor), int(patch), int(beta is None), int(serial or 0)
    require(max(key) < 2**32, "Version component out of range")
    return key


FEED_URLS = {FEED} | {FEED + "/tags/" + tag for tag in ART_PACKS}


def release_metadata(url, dest, limit):
    # Shared runners can exhaust the anonymous API quota. Only the fixed
    # metadata endpoints may use the read-only job token, never redirects.
    require(url in FEED_URLS, "Unexpected API endpoint")
    conn = http.client.HTTPSConnection("api.github.com", timeout=60)
    try:
        conn.request("GET", url.removeprefix("https://api.github.com"), headers={
            "User-Agent": "Public-distribution-check",
            "Authorization": "Bearer " + os.environ["FEED_TOKEN"],
        })
        response = conn.getresponse()
        require(response.status == 200, f"Release metadata HTTP {response.status}")
        data = response.read(limit + 1)
        require(len(data) <= limit, "Release metadata exceeds size limit")
        dest.write_bytes(data)
    finally:
        conn.close()


def download(url, dest, limit):
    # All release assets and source archives must work without credentials.
    for attempt in range(3):
        try:
            request = Request(url, headers={"User-Agent": "Public-distribution-check"})
            with urlopen(request, timeout=60) as response, dest.open("wb") as out:
                require(response.status == 200 and response.url.startswith("https://"),
                        "Unexpected HTTP response")
                while chunk := response.read(MIB):
                    require(out.tell() + len(chunk) <= limit, "Download exceeds size limit")
                    out.write(chunk)
                length = response.headers.get("Content-Length")
                if length and out.tell() != int(length):
                    raise OSError("Truncated download")
            return
        except OSError as error:
            status = error.code if isinstance(error, HTTPError) else type(error).__name__
            if (status in (403, 429) and url in FEED_URLS
                    and os.getenv("FEED_TOKEN")):
                print(f"Anonymous API HTTP {status}; using read-only release metadata")
                return release_metadata(url, dest, limit)
            if status in (403, 429) or attempt == 2:
                raise RuntimeError(f"Anonymous download failed ({status}) at {url}") from None
            time.sleep(5 * (attempt + 1))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def image_set(tag):
    return next((count, value) for since, count, value in IMAGE_SETS if version(tag) >= version(since))


def validate_release(row):
    tag = row["tag_name"]
    archives = ART_PACKS.get(tag, {WINDOWS: None})
    if tag == ART_V2:
        require(row["prerelease"] is True, "Artwork must not replace the latest app")
    if tag not in ART_PACKS:
        version(tag)
        require(row["prerelease"] is ("-beta" in tag), "Incorrect prerelease flag")
    require(row["draft"] is False and row["html_url"] == f"{SITE}/releases/tag/{tag}",
            "Invalid public release page")
    items = row["assets"]
    expected = {file for name in archives for file in (name, name + ".sha256")}
    require(len(items) == len(expected) and {a["name"] for a in items} == expected,
            f"{tag}: unexpected archives or checksums")
    for asset in items:
        name = asset["name"]
        require(asset["browser_download_url"] == f"{SITE}/releases/download/{tag}/{name}",
                f"{tag}: unexpected download link")
        require(asset["state"] == "uploaded" and 0 < asset["size"] <=
                (512 * MIB if name in archives else 256), f"{tag}: missing or invalid upload")
        require(re.fullmatch(r"sha256:[0-9a-f]{64}", asset.get("digest") or ""),
                f"{tag}: invalid server digest")
        pin = ART_DIGESTS.get(name) if tag == ART_V2 else PINS.get(tag)
        if name in archives and pin:
            require(asset["digest"] == "sha256:" + pin, f"{tag}: pinned ZIP changed")
    return tag


def select(feed, event):
    require(isinstance(feed, list) and feed, "Empty release feed")
    releases = {validate_release(row): row for row in feed}
    require(len(releases) == len(feed), "Duplicate release tag")
    versions = set(releases) - ART_PACKS.keys()
    require(versions, "No desktop release visible to the updater")
    latest = max(versions, key=version)
    require(version(latest) >= version("v0.1.1-beta"), "Update feed regressed")
    if event:
        require(event in releases, "Published release missing from the public feed")
    return latest, releases


def zip_files(archive, budget, *, follow=False):
    entries = archive.infolist()
    size = sum(i.file_size for i in entries)
    require(len(entries) <= (2400 if follow else 1200) and size <= budget,
            f"Unexpected archive size: {len(entries)} entries, {size} bytes")
    seen = set()
    for entry in entries:
        name = entry.filename
        maximum = (96 if follow and name == CV2 else 64) * MIB
        valid_size = (entry.file_size == 0 if follow and name == EMPTY_MARKER
                      else 0 < entry.file_size <= maximum)
        require(name == entry.orig_filename and "\\" not in name and ":" not in name
                and all(part not in ("", ".", "..") for part in name.split("/"))
                and name.casefold() not in seen and valid_size
                and stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG),
                "Invalid or duplicate archive member")
        seen.add(name.casefold())
    return sorted(entry.filename for entry in entries)


def check_windows_x64(data):
    offset = int.from_bytes(data[60:64], "little")
    require(data.startswith(b"MZ") and data[offset:offset+6] == b"PE\0\0\x64\x86",
            "Expected a Windows x64 application")


def check_program(data, tag):
    check_windows_x64(data)
    found = re.findall(rb'const APP_VERSION = "(v[0-9a-z.-]+)"', data)
    # Public builds can replace the HTML template version at runtime. Check
    # the compiled version bound to this distribution channel, not arbitrary
    # version strings in help text or the import compatibility list.
    marker = rb"(v[0-9]+[.][0-9]+[.][0-9]+(?:-beta(?:[.][0-9]+)?)?)" + re.escape(REPO.encode())
    active = re.findall(marker, data)
    require(len(set(found)) == 1 and set(active or found) == {tag.encode()},
            "Desktop version does not match its release tag")


def inspect_package(path, tag):
    art = tag in ART_PACKS
    with ZipFile(path) as archive:
        follow = not art and version(tag) >= version("v0.1.6-beta")
        budget = (512 if art else 384 if follow else 256) * MIB
        names = zip_files(archive, budget, follow=follow)
        base_count = sum(not n.startswith((FOLLOW, SYNC)) for n in names)
        sync = not art and version(tag) >= version("v0.2.0-beta")
        require({n for n in names if n.startswith(SYNC)} == (SYNC_FILES if sync else set()),
                "Unexpected or missing game sync files")
        if tag == ART_V2:
            require(path.name in ART_PACKS[tag], "Unexpected portrait package")
            added = {"角色立绘/艾莲.png", "角色立绘/耀嘉音.png"}
            require(added <= set(names), "Missing 4.8 portraits")
        expected, manifest = (ART_PACKS[tag].get(path.name, 99), None) if art else image_set(tag)
        require(base_count == expected, "Unexpected ZIP member count")
        images = hashlib.sha256()
        helper = hashlib.sha256()
        for name in names:
            data = archive.read(name)  # Includes CRC validation.
            if art:
                require(re.fullmatch(r"角色立绘/[^/]+\.(png|webp)", name),
                        "Unexpected portrait file")
            elif name == f"{APP}/{APP}.exe":
                check_program(data, tag)
            elif name == f"{APP}/README-使用说明.md":
                require(data.decode("utf-8-sig").startswith("# 星铁排轴计算器使用说明"),
                        "Unexpected player guide")
            elif name == SYNC_EXE:
                check_windows_x64(data)
            elif name in SYNC_FILES:
                require(name not in SYNC_NOTICES or b"IceDynamix" in data and b"MIT License" in data,
                        "Missing copyright notice of the game sync component")
            elif follow and name.startswith(FOLLOW):
                helper.update(name.encode() + b"\0" + hashlib.sha256(data).digest())
            else:
                require(name.startswith(APP + "/assets/"), "Unexpected file in desktop ZIP")
                images.update(name.encode() + b"\0" + hashlib.sha256(data).digest())
        if follow:
            require(tag in FOLLOW_SETS, f"{tag}: no reviewed Follow manifest")
            require(helper.hexdigest() == FOLLOW_SETS[tag], "Follow component manifest changed")
            print(f"Verified Follow manifest: {sum(n.startswith(FOLLOW) for n in names)} files")
        if not art:
            require(f"{APP}/{APP}.exe" in names and f"{APP}/README-使用说明.md" in names
                    and images.hexdigest() == manifest, "Desktop image manifest changed")


def check_source(tag, temp):
    path = temp / "public-source.zip"
    download(f"{SITE}/archive/refs/tags/{tag}.zip", path, 8 * MIB)
    with ZipFile(path) as archive:
        # GitHub adds directory entries and a tag-specific root.
        files = [m for m in archive.infolist() if not m.is_dir()]
        require(len(files) < 500 and sum(m.file_size for m in files) < 16 * MIB,
                "Unexpected public source archive size")
        paths = set()
        for entry in files:
            root, _, name = entry.filename.partition("/")
            require(root == REPO.split("/")[1] + "-" + tag.removeprefix("v")
                    and public_file(name) and name not in paths
                    and stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG),
                    "Unexpected content in GitHub source archive")
            paths.add(name)
        require("README.md" in paths and archive.testzip() is None, "Invalid public source ZIP")


def check_downloads(row, temp):
    tag = row["tag_name"]
    print(f"Checking {tag}")
    for asset in row["assets"]:
        path = temp / asset["name"]
        download(asset["browser_download_url"], path, asset["size"])
        require(path.stat().st_size == asset["size"] and
                "sha256:" + digest(path) == asset["digest"], f"{tag}: server digest mismatch")
    lines = []
    for name in ART_PACKS.get(tag, {WINDOWS: None}):
        checksum = digest(temp / name)
        require((temp / (name + ".sha256")).read_bytes() == f"{checksum}  {name}\n".encode(),
                f"{tag}: checksum file mismatch")
        try:
            inspect_package(temp / name, tag)
        except ValueError as exc:
            raise ValueError(f"{tag}: {name}: {exc}") from exc
        print(f"OK {tag} · {name} · SHA-256 {checksum}")
        lines.append(f"- {tag} · {name} · {(temp / name).stat().st_size:,} bytes · SHA-256 {checksum}")
    check_source(tag, temp)
    return "\n".join(lines)


def main():
    check_repository()
    event = os.getenv("EVENT_TAG", "")
    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder)
        page = temp / "releases.json"
        download(FEED, page, 2 * MIB)
        latest, releases = select(json.loads(page.read_bytes()), event)
        print(f"Newest update visible to players: {latest}")
        # The updater reads the first page. Fixed artwork may eventually age off it.
        for tag in ART_PACKS:
            if tag not in releases:
                download(FEED + "/tags/" + tag, page, 256 * 1024)
                row = json.loads(page.read_bytes())
                require(validate_release(row) == tag, "Missing portrait release")
                releases[tag] = row
        selected = {latest, *ART_PACKS}
        if event:
            selected.add(event)
        if os.getenv("GITHUB_EVENT_NAME") in ("push", "workflow_dispatch"):
            selected.update(releases)
        report = [f"## Public downloads · {latest}", ""]
        for tag in sorted(selected, reverse=True):
            report.append(check_downloads(releases[tag], temp))
        summary = os.getenv("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a", encoding="utf-8") as out:
                out.write("\n".join(report) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Distribution verification failed: {error}", file=sys.stderr)
        sys.exit(1)
