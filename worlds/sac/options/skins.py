"""
Skin/Cosmetic options for the game.
"""

from worlds.sac.constants.options import ClankSkinOptions, QwarkSkinOptions, RatchetSkinOptions
from Options import Choice

class ClankSkin(Choice):
    """
    Options for Clank's skin in game.
    All skins are unlocked by default in game and can be selected from the in game skin menu.
    """
    display_name = "Clank Skin"
    option_default = ClankSkinOptions.IN_GAME
    option_suit = ClankSkinOptions.SUIT
    option_cowboy = ClankSkinOptions.COWBOY
    option_klunk = ClankSkinOptions.KLUNK
    option_70s = ClankSkinOptions.CLANK_70S
    option_cop = ClankSkinOptions.COP_CLANK
    option_blender = ClankSkinOptions.BLENDER
    option_zoni = ClankSkinOptions.ZONI
    default = ClankSkinOptions.DEFAULT

class RatchetSkin(Choice):
    """
    Options for Ratchet's skin in game.
    All skins are unlocked by default in game and can be selected from the in game skin menu.
    """
    display_name = "Ratchet Skin"
    option_default = RatchetSkinOptions.IN_GAME
    option_prison_scrubs = RatchetSkinOptions.PRISON_SCRUBS
    option_towel = RatchetSkinOptions.TOWEL
    option_super_incognito = RatchetSkinOptions.SUPER_INCOGNITO
    option_tropical_vacation = RatchetSkinOptions.TROPICAL_VACATION
    option_plundering_pirate_captain = RatchetSkinOptions.PLUNDERING_PIRATE_CAPTAIN
    option_ratchetzilla = RatchetSkinOptions.RATCHETZILLA
    option_kung_fu_ratchet = RatchetSkinOptions.KUNG_FU_RATCHET
    option_zombie_ratchet = RatchetSkinOptions.ZOMBIE_RATCHET
    option_dan = RatchetSkinOptions.DAN
    option_robo_ratchet = RatchetSkinOptions.ROBO_RATCHET
    default = RatchetSkinOptions.DEFAULT


class QwarkSkin(Choice):
    """
    Options for Qwark's skin in game.
    All skins are unlocked by default in game and can be selected from the in game skin menu.
    """
    display_name = "Qwark Skin"
    option_in_game = QwarkSkinOptions.IN_GAME
    option_regular = QwarkSkinOptions.REGULAR
    option_cowboy = QwarkSkinOptions.COWBOY
    option_maid_qwark = QwarkSkinOptions.MAID_QWARK
    option_lucha_libre_qwark = QwarkSkinOptions.LUCHA_LIBRE_QWARK
    default = QwarkSkinOptions.DEFAULT