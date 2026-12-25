import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from worlds.sac.iso_patcher import SACPatch, add_release_patch, load_runtime_build
from worlds.sac.iso_patcher.filenames import EXECUTABLE, IMAGE_ARCHIVE, MODULE_FILES
from worlds.sac.world import ISO_PATCH_ABI, SecretAgentClankWorld


class ReleaseTests(unittest.TestCase):
    def test_shipped_build_is_complete(self):
        runtime = load_runtime_build()
        patch = SACPatch()
        add_release_patch(patch)
        self.assertEqual(patch.build["build_id"], runtime.build_id)
        self.assertEqual((patch.build["abi"], runtime.abi), (ISO_PATCH_ABI, ISO_PATCH_ABI))
        self.assertEqual({file["path"] for file in patch.build["files"]},
                         {EXECUTABLE, IMAGE_ARCHIVE, *MODULE_FILES.values()})
        self.assertEqual(set(runtime.levels), set(MODULE_FILES) - {0})
        self.assertTrue(all(patch.deltas.values()))
        branded = {file.get("branding") for file in patch.build["files"]} - {None}
        self.assertEqual(branded, set(patch.brandings))

    def test_each_slot_gets_its_own_file_with_the_same_patch(self):
        with tempfile.TemporaryDirectory() as directory:
            for player in (1, 2):
                world = SecretAgentClankWorld.__new__(SecretAgentClankWorld)
                world.player = player
                world.multiworld = SimpleNamespace(get_out_file_name_base=lambda p: f"seed-P{p}",
                                                   get_player_name=lambda p: f"Agent{p}")
                world.generate_output(directory)
            first, second = (SACPatch(str(Path(directory, f"seed-P{player}.apsac"))) for player in (1, 2))
            first.read()
            second.read()
        self.assertEqual((first.player_name, second.player_name), ("Agent1", "Agent2"))
        self.assertEqual((first.build, first.deltas), (second.build, second.deltas))
