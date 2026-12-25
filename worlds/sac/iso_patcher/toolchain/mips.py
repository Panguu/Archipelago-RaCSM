from .asm import jump, packed, words

ZERO, AT, V0, V1, A0, A1, A2, A3 = range(8)
T0, T1, T2, T3, T4, T5, T6, T7 = range(8, 16)
S0, S1, S2, S3, S4, S5, S6, S7 = range(16, 24)
T8, T9, K0, K1, GP, SP, FP, RA = range(24, 32)

# FPU registers. The EE only has single-precision floats, so there's no ldc1/sdc1.
F0, F1, F2, F3, F4, F5, F6, F7 = range(8)
F8, F9, F10, F11, F12, F13, F14, F15 = range(8, 16)
F16, F17, F18, F19, F20, F21, F22, F23 = range(16, 24)
F24, F25, F26, F27, F28, F29, F30, F31 = range(24, 32)

NOP = 0

_OP_ORI = 0x0D
_OP_ADDIU = 0x09
_OP_SLTIU = 0x0B
_OP_LBU = 0x24
_OP_LW = 0x23
_OP_SB = 0x28
_OP_SW = 0x2B
_OP_LD = 0x37  # 64-bit, the EE's registers are 64-bit
_OP_SD = 0x3F
_OP_SWC1 = 0x39
_OP_BEQ = 0x04
_OP_BNE = 0x05
_OP_LUI = 0x0F
_OP_ANDI = 0x0C
_OP_XORI = 0x0E
_FUNCT_ADDU = 0x21
_FUNCT_SUBU = 0x23
_FUNCT_OR = 0x25
_FUNCT_AND = 0x24
_FUNCT_JR = 0x08
_FUNCT_SLL = 0x00
_FUNCT_SRL = 0x02
_FUNCT_SLTU = 0x2B
_FUNCT_DADDU = 0x2D


def _itype(opcode, rs, rt, imm):
    return (opcode << 26) | (rs << 21) | (rt << 16) | (imm & 0xFFFF)


def _rtype(rs, rt, rd, funct, shamt=0):
    return (rs << 21) | (rt << 16) | (rd << 11) | (shamt << 6) | funct


def lui(rt, imm16):
    return _itype(_OP_LUI, 0, rt, imm16)


def ori(rt, rs, imm16):
    return _itype(_OP_ORI, rs, rt, imm16)


def li32(rt, value):
    """lui+ori pair loading a full 32-bit constant into rt."""
    return [lui(rt, value >> 16), ori(rt, rt, value & 0xFFFF)]


def addiu(rt, rs, imm16):
    return _itype(_OP_ADDIU, rs, rt, imm16)


def addu(rd, rs, rt):
    return _rtype(rs, rt, rd, _FUNCT_ADDU)


def sltiu(rt, rs, imm16):
    return _itype(_OP_SLTIU, rs, rt, imm16)


def lbu(rt, offset, base):
    return _itype(_OP_LBU, base, rt, offset)


def sb(rt, offset, base):
    return _itype(_OP_SB, base, rt, offset)


def sw(rt, offset, base):
    return _itype(_OP_SW, base, rt, offset)


def beq(rs, rt, offset):
    return _itype(_OP_BEQ, rs, rt, offset)


def bne(rs, rt, offset):
    return _itype(_OP_BNE, rs, rt, offset)


def jr(rs):
    return _rtype(rs, 0, 0, _FUNCT_JR)


def lw(rt, offset, base):
    return _itype(_OP_LW, base, rt, offset)


def sub_(rd, rs, rt):
    return _rtype(rs, rt, rd, _FUNCT_SUBU)


def or_(rd, rs, rt):
    return _rtype(rs, rt, rd, _FUNCT_OR)


def and_(rd, rs, rt):
    return _rtype(rs, rt, rd, _FUNCT_AND)


def sll(rd, rt, shamt):
    return _rtype(0, rt, rd, _FUNCT_SLL, shamt)


def srl(rd, rt, shamt):
    return _rtype(0, rt, rd, _FUNCT_SRL, shamt)


def andi(rt, rs, imm16):
    return _itype(_OP_ANDI, rs, rt, imm16)


def xori(rt, rs, imm16):
    return _itype(_OP_XORI, rs, rt, imm16)


def move(rd, rs):
    """Pseudo-op: OR rd, rs, ZERO."""
    return or_(rd, rs, ZERO)


def sltu(rd, rs, rt):
    return _rtype(rs, rt, rd, _FUNCT_SLTU)


def ld(rt, offset, base):
    return _itype(_OP_LD, base, rt, offset)


def sd(rt, offset, base):
    return _itype(_OP_SD, base, rt, offset)


def swc1(ft, offset, base):
    return _itype(_OP_SWC1, base, ft, offset)


def daddu(rd, rs, rt):
    return _rtype(rs, rt, rd, _FUNCT_DADDU)


def dmove(rd, rs):
    """DADDU rd, rs, ZERO: a 64-bit register move."""
    return daddu(rd, rs, ZERO)


# REGIMM, BEQ, BNE, BLEZ, BGTZ and their branch-likely forms.
BRANCH_OPCODES = frozenset((1, 4, 5, 6, 7, 20, 21, 22, 23))
_OP_J, _OP_JAL, _OP_COP1, _COP1_BC = 2, 3, 0x11, 8


def hi(address):
    """The LUI half of an address whose low half a load, store or ADDIU sign-extends."""
    return (address + 0x8000) >> 16


def lo(address):
    return address & 0xFFFF


def signed_address(upper, lower):
    """The address a LUI and a load, store or ADDIU build, with the lower half sign-extended."""
    low = lower & 0xFFFF
    return ((upper & 0xFFFF) << 16) + (low - 0x10000 if low & 0x8000 else low)


def is_branch(word):
    opcode = word >> 26
    return opcode in BRANCH_OPCODES or (opcode == _OP_COP1 and word >> 21 & 31 == _COP1_BC)


def is_jump(word):
    return word >> 26 in (_OP_J, _OP_JAL)


def branch_target(word, pc):
    offset = word & 0xFFFF
    return pc + 4 + (offset - 0x10000 if offset & 0x8000 else offset) * 4


def jump_target(word, pc):
    return ((pc + 4) & 0xF0000000) | ((word & 0x3FFFFFF) << 2)


def retarget(word, pc, target):
    """`word`, a branch at `pc`, sent to `target` instead."""
    delta = (target - pc - 4) // 4
    if not -0x8000 <= delta < 0x8000:
        raise ValueError(f"Branch at {pc:#x} can't reach {target:#x}")
    return word & 0xFFFF0000 | delta & 0xFFFF


def relocate(code, source, destination, locate):
    """`code` from `source`, moved to run at `destination`.

    Each branch, and each J or JAL into the moved code, goes to locate(original target).
    Other jumps keep their targets.
    """
    result = words(code)
    end = source + len(code)
    for index, word in enumerate(result):
        pc, moved = source + index * 4, destination + index * 4
        if is_branch(word):
            result[index] = retarget(word, moved, locate(branch_target(word, pc)))
        elif is_jump(word) and source <= jump_target(word, pc) < end:
            result[index] = jump(locate(jump_target(word, pc)), word >> 26 == _OP_JAL)
    return packed(result)


class Assembler:
    """Instruction words with branches to named labels, resolved when the code is packed."""

    def __init__(self, *instructions):
        self.words, self.labels, self.branches = list(instructions), {}, []

    def __len__(self):
        return len(self.words)

    def emit(self, *instructions):
        self.words.extend(instructions)

    def label(self, name):
        if name in self.labels:
            raise ValueError(f"Label {name} defined twice")
        self.labels[name] = len(self.words)

    def branch(self, instruction, label, delay=NOP):
        """`instruction`, whose offset is filled in, followed by its delay slot."""
        self.branches.append((len(self.words), label))
        self.words += [instruction, delay]

    def resolve(self):
        result = list(self.words)
        for at, label in self.branches:
            result[at] = retarget(result[at], at * 4, self.labels[label] * 4)
        return result

    def code(self):
        return packed(self.resolve())
