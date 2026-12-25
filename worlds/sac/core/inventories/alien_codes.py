from typing import ClassVar

from worlds.sac.constants import GlobalFlag
from worlds.sac.locations import ALIEN_CODE_FLAGS

from .base import GlobalFlagInventory


class AlienCodeInventory(GlobalFlagInventory):
    flags: ClassVar[dict[str, GlobalFlag]] = {
        name: GlobalFlag.module_nibble(0x38, module, bit) for name, (module, bit) in ALIEN_CODE_FLAGS.items()
    }

    @property
    def all_found(self):
        return self.valid and len(self.found) == len(self.flags)
