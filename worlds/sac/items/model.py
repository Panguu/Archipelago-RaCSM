from dataclasses import dataclass

from BaseClasses import ItemClassification
from worlds.sac.constants import BASE_ID


@dataclass(frozen=True, slots=True)
class SACItemData:
    name: str
    index: int
    classification: ItemClassification

    @property
    def code(self) -> int:
        return BASE_ID + self.index
