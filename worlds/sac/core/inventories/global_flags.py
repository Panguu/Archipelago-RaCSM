from worlds.sac.constants import EE_END, EE_START, Save


class GlobalFlags:
    """The save's global flag array, read through the pointer GLOBAL_GetFlag uses."""

    def __init__(self, pine):
        self.pine = pine
        self.pointer_address = None

    def read(self, index, count=1):
        if self.pointer_address is None:
            return None
        base = self.pine.read_int32(self.pointer_address)
        if not EE_START <= base <= EE_END - Save.GLOBAL_FLAGS - index - count:
            return None
        result = self.pine.read_bytes(base + Save.GLOBAL_FLAGS + index, count)
        if self.pine.read_int32(self.pointer_address) != base:
            return None
        return result
