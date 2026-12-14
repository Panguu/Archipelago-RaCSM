import unittest
from unittest.mock import Mock, patch

from test.general import setup_solo_multiworld

from ..client.context import RACContext
from ..constants.options import Rac5Options
from ..world import RACSizeMatterWorld


class TestWorldVersionCheck(unittest.TestCase):
    def connect(self, slot_data):
        context = RACContext.__new__(RACContext)
        context._to_worker = Mock()
        context.disconnect = Mock()
        with patch.object(RACContext.__mro__[1], "on_package"), \
                patch("worlds.rac_size_matters.client.context.asyncio.create_task") as create_task:
            context.on_package("Connected", {"slot_data": slot_data})
        return context, create_task

    def test_mismatched_seed_disconnects_before_the_worker_starts(self):
        for slot_data in ({Rac5Options.WORLD_VERSION: "0.0.1"}, {}):
            with self.subTest(slot_data=slot_data):
                with self.assertLogs(level="ERROR") as logs:
                    context, create_task = self.connect(slot_data)
                create_task.assert_called_once()
                context.disconnect.assert_called_once()
                context._to_worker.assert_not_called()
                self.assertIn(RACSizeMatterWorld.world_version.as_simple_string(), logs.output[0])

    def test_slot_data_carries_the_world_version(self):
        world = setup_solo_multiworld(RACSizeMatterWorld).worlds[1]
        self.assertEqual(world.fill_slot_data()[Rac5Options.WORLD_VERSION],
                         RACSizeMatterWorld.world_version.as_simple_string())
