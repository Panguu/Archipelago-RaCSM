"""CURRENT_CASE stays stale on the title screen."""
from worlds.sac.constants import GameState, ResidentLoader


def is_main_menu(pine):
    addresses = (ResidentLoader.TARGET, ResidentLoader.STATE, ResidentLoader.STATUS,
                 GameState.REQUESTED_MODULE, GameState.STATE)
    expected = [0, 5, 1, 0xFFFFFFFF, 3]
    return (pine.batch_read_int32(addresses) == expected
            and pine.batch_read_int32(addresses) == expected)


class MainMenuNotice:
    def __init__(self, pine, log):
        self.pine, self.log = pine, log
        self.shown = False

    def poll(self):
        at_menu = is_main_menu(self.pine)
        if at_menu and not self.shown:
            self.log("[SAC] Start a new game")
        self.shown = at_menu
        return at_menu
