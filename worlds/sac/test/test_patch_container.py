import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import Utils
from worlds.Files import AutoPatchRegister
from worlds.sac.iso_patcher.build import make_patch
from worlds.sac.iso_patcher.container import SACPatch
from worlds.sac.iso_patcher.filenames import EXECUTABLE, LEVEL_FILES
from worlds.sac.iso_patcher.iso import ISOImage, sha256_file, write_patched_iso
from worlds.sac.iso_patcher.patches.menu_branding import app_branding

NEW_LEVEL = b"SNR2" + bytes(range(256)) * 20
# The fixture disc has no IMAGE.ZIP, so the executable stands in as the branded file.
BRANDED_EXECUTABLE = {"archipelago": b"\x7fELFAP", "multiworldgg": b"\x7fELFMWGG"}


def both(value, size):
    return value.to_bytes(size, "little") + value.to_bytes(size, "big")


def record(name, sector, size, directory=False):
    result = bytearray(33 + len(name) + (not len(name) % 2))
    result[0] = len(result)
    result[2:10] = both(sector, 4)
    result[10:18] = both(size, 4)
    result[25] = 2 if directory else 0
    result[28:32] = both(1, 2)
    result[32] = len(name)
    result[33:33 + len(name)] = name
    return result


def fixture():
    """A tiny ISO9660 disc with the executable and LEVEL1."""
    image = bytearray(24 * 2048)
    descriptor = bytearray(2048)
    descriptor[:7] = b"\x01CD001\x01"
    descriptor[80:88] = both(24, 4)
    descriptor[128:132] = both(2048, 2)
    descriptor[156:190] = record(b"\0", 20, 2048, True)
    image[16 * 2048:17 * 2048] = descriptor
    image[17 * 2048:17 * 2048 + 7] = b"\xffCD001\x01"
    root = record(b"\0", 20, 2048, True) + record(b"\1", 20, 2048, True)
    root += record(b"BIN", 21, 2048, True)
    root += record(b"SCUS_976.23;1", 23, 4)
    image[20 * 2048:20 * 2048 + len(root)] = root
    directory = record(b"\0", 21, 2048, True) + record(b"\1", 20, 2048, True)
    directory += record(b"LEVEL1.REL;1", 22, 8)
    image[21 * 2048:21 * 2048 + len(directory)] = directory
    image[22 * 2048:22 * 2048 + 8] = b"SNR2abcd"
    image[23 * 2048:23 * 2048 + 4] = b"\x7fELF"
    return bytes(image)


class SACPatchTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.clean = self.folder / "clean.iso"
        self.clean.write_bytes(fixture())
        self.expected = {}
        for branding, executable in BRANDED_EXECUTABLE.items():
            self.expected[branding] = self.folder / f"expected-{branding}.iso"
            write_patched_iso(self.clean, self.expected[branding],
                              {LEVEL_FILES[1]: NEW_LEVEL, EXECUTABLE: executable})
        self.patch = make_patch("sac-iso-v1-0123456789abcdef01234567", sha256_file(self.clean),
                                {branding: sha256_file(path) for branding, path in self.expected.items()},
                                {LEVEL_FILES[1]: (b"SNR2abcd", NEW_LEVEL)},
                                {branding: {EXECUTABLE: (b"\x7fELF", executable)}
                                 for branding, executable in BRANDED_EXECUTABLE.items()})
        self.files = sorted(path.name for path in self.folder.iterdir())
        for name, value in (("IMAGE_ARCHIVE", EXECUTABLE), ("add_ratchet_actors", lambda data: data)):
            stub = mock.patch(f"worlds.sac.iso_patcher.container.{name}", value)
            stub.start()
            self.addCleanup(stub.stop)

    def test_registered_handler(self):
        self.assertIs(AutoPatchRegister.get_handler("example.apsac"), SACPatch)

    def test_write_read_and_apply_each_branding(self):
        patch_file = self.folder / "slot.apsac"
        self.patch.player, self.patch.player_name = 3, "Agent"
        self.patch.write(str(patch_file))

        reread = SACPatch(str(patch_file))
        reread.read()
        self.assertEqual((reread.player, reread.player_name), (3, "Agent"))
        self.assertEqual(reread.brandings, ["archipelago", "multiworldgg"])
        for branding, expected in self.expected.items():
            with self.subTest(branding=branding):
                progress = []
                out = self.folder / f"out-{branding}.iso"
                reread.apply(self.clean, out, branding, lambda *step, steps=progress: steps.append(step))
                self.assertEqual(out.read_bytes(), expected.read_bytes())
                self.assertEqual(progress[-1][1], 1.0)
        self.assertEqual(self.clean.read_bytes(), fixture())

        with zipfile.ZipFile(patch_file) as archive:
            manifest = json.loads(archive.read("archipelago.json"))
        self.assertEqual(manifest["procedure"], "custom")
        self.assertEqual(manifest["result_file_ending"], ".iso")

    def test_reads_files_back(self):
        out = self.folder / "out.iso"
        self.patch.apply(self.clean, out, "archipelago")
        with out.open("rb") as stream:
            self.assertEqual(ISOImage(stream).read_file(LEVEL_FILES[1]), NEW_LEVEL)

    def test_unknown_branding(self):
        with self.assertRaisesRegex(ValueError, "no other menu"):
            self.patch.apply(self.clean, self.folder / "out.iso", "other")

    def test_choose_branding_follows_the_app(self):
        with mock.patch.object(Utils, "instance_name", "MultiworldGG", create=True):
            self.assertEqual(app_branding(), "multiworldgg")
            self.assertEqual(self.patch.choose_branding(), "multiworldgg")
            del self.patch.build["result_sha256"]["multiworldgg"]
            self.assertEqual(self.patch.choose_branding(), "archipelago")
        self.assertEqual(app_branding(), "archipelago")

    def test_never_overwrites(self):
        with self.assertRaises(FileExistsError):
            self.patch.apply(self.clean, self.clean, "archipelago")
        self.assertEqual(self.clean.read_bytes(), fixture())

    def test_wrong_iso(self):
        with self.assertRaisesRegex(ValueError, "clean copy"):
            self.patch.apply(self.expected["archipelago"], self.folder / "out.iso", "archipelago")
        self.assertEqual(sorted(path.name for path in self.folder.iterdir()), self.files)

    def test_damaged_patch(self):
        wrong = make_patch("x", "", {}, {LEVEL_FILES[1]: (b"SNR2abcd", b"SNR2xxxx")}, {})
        self.patch.deltas["files/00.bsdiff4"] = wrong.deltas["files/00.bsdiff4"]
        with self.assertRaisesRegex(ValueError, "damaged"):
            self.patch.apply(self.clean, self.folder / "out.iso", "archipelago")
        self.assertEqual(sorted(path.name for path in self.folder.iterdir()), self.files)
