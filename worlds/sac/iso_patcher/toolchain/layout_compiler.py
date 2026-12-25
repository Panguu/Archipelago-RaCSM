import struct

from worlds.sac.iso_patcher.layouts import Address, Code, Fixup, map_layout

from .snr2 import SNR2Module, word

# Local relocation kinds in the module file, as the loader's own relocation types.
LOCAL_KINDS = {0: 6, 1: 5, 2: 4}


class LayoutCompiler:
    """Finishes the layouts a builder made for a module relocated at `base`, once the module is compiled.

    Addresses become offsets from the module base, and each Code span gets the compiled code with its relocations.
    """

    def __init__(self, compiled: bytes, imports: dict[str, int], base: int):
        self.module = SNR2Module(compiled)
        self.base = base
        self.relocations: dict[int, tuple[int, bool, int]] = {}
        low = None
        for relocation in reversed(self.module.local_relocations):
            offset, kind = relocation.offset, relocation.kind
            original = word(compiled, offset)
            if kind == 0:
                low = offset
                value = original & 65535
            elif kind == 1:
                if low is None:
                    raise ValueError("Missing local low half")
                value = ((original & 65535) << 16) + struct.unpack_from("<h", compiled, low)[0]
            elif kind == 2:
                value = (original & 0x3FFFFFF) << 2
            else:
                value = original
            self.relocations[offset] = (LOCAL_KINDS.get(kind, 2), True, value)
        for relocation in self.module.import_relocations:
            symbol = self.module.symbols[relocation.symbol]
            relative = symbol.kind in (0, 2, 3)
            value = imports[symbol.name] if symbol.kind == 1 else symbol.value
            self.relocations[relocation.offset] = (relocation.kind, relative, value + relocation.addend)

    def offset(self, address: int) -> Address:
        offset = address - self.base
        if not 0 <= offset < len(self.module.data):
            raise ValueError(f"Layout address {address:#x} is outside the module")
        return Address(offset)

    def code(self, code: Code) -> Code:
        offset, size = self.offset(code.address), len(code.data)
        if offset % 4 or size % 4 or offset < 128 or offset + size > len(self.module.data):
            raise ValueError("Code layout outside module")
        fixups = tuple(Fixup(site - offset, *recipe) for site, recipe in self.relocations.items()
                       if offset <= site < offset + size)
        return Code(offset, self.module.data[offset:offset + size], fixups)

    def finish(self, layout):
        return map_layout(layout, address=self.offset, code=self.code)
