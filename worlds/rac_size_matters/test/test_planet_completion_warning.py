import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from ..constants import Rac5Gadgets
from ..core.core import Core
from ..core.patches.item_toast import format_text


class TestPlanetCompletionWarning(unittest.TestCase):
    def core(self, planet, gadgets=(), ready=True):
        core = Core.__new__(Core)
        core.planet = SimpleNamespace(planet_id=planet, weapons=SimpleNamespace())
        core._ap_inventory_ready = ready
        core._completion_warning_pending = True
        core._ap_owned_gadgets = dict.fromkeys(gadgets, True)
        core.notify = Mock()
        return core

    def test_missing_each_required_gadget_warns_once(self):
        for planet, required in ((6, (Rac5Gadgets.SHRINK_RAY,)),
                                 (9, (Rac5Gadgets.HYPERSHOT, Rac5Gadgets.POLARIZER,
                                      Rac5Gadgets.SHRINK_RAY))):
            for missing in required:
                with self.subTest(planet=planet, missing=missing):
                    core = self.core(planet, set(required) - {missing})
                    core._warn_missing_planet_requirements()
                    core._warn_missing_planet_requirements()
                    self.assertEqual(core.notify.call_count, 2)
                    pages = [call.args[0] for call in core.notify.call_args_list]
                    self.assertEqual(" ".join(pages),
                        "you currently dont have the completion requirements for this planet, "
                        "press R1 + R2 + L1 + L2 and Select to open planet select menu")
                    for page in pages:
                        self.assertEqual(format_text(page).rstrip(b"\0").replace(b"\n", b" "),
                                         page.encode("ascii"))

    def test_complete_inventory_and_other_planets_are_silent(self):
        for planet, gadgets in ((6, (Rac5Gadgets.SHRINK_RAY,)),
                                (9, (Rac5Gadgets.HYPERSHOT, Rac5Gadgets.POLARIZER,
                                     Rac5Gadgets.SHRINK_RAY)), (23, ()), (1, ())):
            core = self.core(planet, gadgets)
            core._warn_missing_planet_requirements()
            core.notify.assert_not_called()

    def test_waits_for_inventory_and_warns_again_on_reentry(self):
        core = self.core(9, ready=False)
        core._warn_missing_planet_requirements()
        core.notify.assert_not_called()
        self.assertTrue(core._completion_warning_pending)
        core._ap_inventory_ready = True
        core._warn_missing_planet_requirements()
        core._completion_warning_pending = True
        core._warn_missing_planet_requirements()
        self.assertEqual(core.notify.call_count, 4)
