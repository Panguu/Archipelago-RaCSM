from typing import ClassVar

from test.bases import WorldTestBase
from worlds.sac.world import SecretAgentClankWorld


class SACTestBase(WorldTestBase):
    game = "Secret Agent Clank"
    world: SecretAgentClankWorld
    options: ClassVar[dict] = {}
