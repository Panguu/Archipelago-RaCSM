"""Checks the shipped patch against a real disc: SAC_TEST_ISO=path/to/clean.iso.

The disc is only read; the patched copy goes in a temporary folder.
"""
import hashlib
import os
import tempfile
import unittest
from pathlib import Path

import bsdiff4

from worlds.sac.constants import VENDOR_MODULES
from worlds.sac.iso_patcher import SACPatch, add_release_patch, load_runtime_build
from worlds.sac.iso_patcher.filenames import EXECUTABLE, IMAGE_ARCHIVE, MODULE_FILES
from worlds.sac.iso_patcher.iso import ISOImage, sha256_file
from worlds.sac.iso_patcher.patches.frontend_build import compile_frontend
from worlds.sac.iso_patcher.patches.identity import executable_crc, stamp_executable
from worlds.sac.iso_patcher.patches.iso_startup_barrier import patch_resident_loader
from worlds.sac.iso_patcher.patches.level_build import compile_level
from worlds.sac.iso_patcher.patches.menu_branding import patch_menu_archive
from worlds.sac.iso_patcher.toolchain.snr2 import resident_exports

ISO = os.environ.get("SAC_TEST_ISO")


@unittest.skipUnless(ISO, "Set SAC_TEST_ISO to a clean Secret Agent Clank ISO")
class DiscTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = Path(ISO)
        cls.patch = SACPatch()
        add_release_patch(cls.patch)
        cls.runtime = load_runtime_build()
        if sha256_file(cls.source) != cls.patch.build["source_sha256"]:
            raise unittest.SkipTest(f"{cls.source} isn't a clean USA disc")
        with cls.source.open("rb") as stream:
            iso = ISOImage(stream)
            cls.originals = {file["path"]: iso.read_file(file["path"]) for file in cls.patch.build["files"]}

    def shipped(self, path, branding=None):
        file = next(file for file in self.patch.build["files"]
                    if file["path"] == path and file.get("branding") == branding)
        return bsdiff4.patch(self.originals[path], self.patch.deltas[file["payload"]])

    def test_source_reproduces_shipped_patch(self):
        """Fails when patch code changed without rebuilding data/."""
        build_id, abi = self.patch.build["build_id"], self.patch.build["abi"]
        executable = self.originals[EXECUTABLE]
        imports = resident_exports(executable)
        with_loader, _ = patch_resident_loader(executable)
        self.assertEqual(stamp_executable(with_loader, build_id=build_id, abi=abi), self.shipped(EXECUTABLE))
        for module, filename in MODULE_FILES.items():
            with self.subTest(module=module, file=filename):
                identity = b"SACISO1\0" + hashlib.sha256(f"{build_id}:{module}".encode()).digest()
                data = self.originals[filename]
                if module == 0:
                    compiled, _ = compile_frontend(data, imports, identity=identity, with_layout=True)
                else:
                    compiled, _ = compile_level(data, imports, module, module in VENDOR_MODULES,
                                                identity=identity, with_layout=True)
                self.assertEqual(compiled, self.shipped(filename))
        for branding in self.patch.brandings:
            with self.subTest(branding=branding):
                self.assertEqual(patch_menu_archive(self.originals[IMAGE_ARCHIVE], branding),
                                 self.shipped(IMAGE_ARCHIVE, branding))

    def test_apply_builds_the_verified_iso(self):
        before = self.source.stat()
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder, "patched.iso")
            # apply() checks the result against the build's patched-disc hash itself.
            self.patch.apply(self.source, target, "archipelago")
            with target.open("rb") as stream:
                self.assertEqual(executable_crc(ISOImage(stream).read_file(EXECUTABLE)), self.runtime.elf_crc)
        after = self.source.stat()
        self.assertEqual((after.st_size, after.st_mtime_ns), (before.st_size, before.st_mtime_ns))
