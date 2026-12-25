"""Read individual persistent titanium bolt flags, never the spendable total."""
from typing import ClassVar

from worlds.sac.constants import GlobalFlag
from worlds.sac.locations import TITANIUM_BOLT_FLAGS

from .base import GlobalFlagInventory

_SPENDABLE = 0x37


class TitaniumBoltInventory(GlobalFlagInventory):
    flags: ClassVar[dict[str, GlobalFlag]] = {
        name: GlobalFlag.module_nibble(0x28, module, bit) for name, (module, bit) in TITANIUM_BOLT_FLAGS.items()
    }

    @property
    def total(self):
        data = self.global_flags.read(_SPENDABLE) if self.valid else None
        return data[0] if data is not None else 0
