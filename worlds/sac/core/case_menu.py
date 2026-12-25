import struct
from dataclasses import dataclass

from worlds.sac.constants import CASE_LABELS, CaseMenuNode, MissionList, MissionTask, PauseScreen, ee_pointer
from worlds.sac.iso_patcher.layouts import NativeLayout


@dataclass(frozen=True)
class CaseMenuEntry:
    index: int
    node: int
    mission: int
    selectable: int
    visible: int
    module_id: int
    operative_mask: int
    operative_label: int
    case_label: int


class CaseMenu:
    def __init__(self, pine):
        self.pine = pine
        self.screen_address = None
        self.parent_header = None
        self.child_header = None
        self.mission_table = None

    def bind(self, native: NativeLayout | None) -> None:
        self.screen_address = None if native is None else native.pause_screen
        self.child_header = None if native is None else native.case_menu_child
        self.parent_header = None if native is None else native.case_menu_parent
        self.mission_table = None if native is None else native.mission_list

    def unlock_owned_missions(self, owned_cases: set[str]) -> set[str]:
        """Expose the first story mission for each received case by menu label."""
        if self.mission_table is None or not owned_cases:
            return set()
        table = self.pine.read_bytes(self.mission_table, MissionList.SLOTS * MissionList.SLOT_SIZE)
        lists = [(pointer, count) for pointer, count in struct.iter_unpack("<2I", table)
                 if 0 < count <= 16 and ee_pointer(pointer, count * MissionTask.STRIDE)]
        first = {}
        tables = self.pine.read_blocks([(pointer, count * MissionTask.STRIDE) for pointer, count in lists])
        for (pointer, count), tasks in zip(lists, tables, strict=True):
            for index in range(count):
                task = index * MissionTask.STRIDE
                kind = struct.unpack_from("<I", tasks, task + MissionTask.KIND)[0]
                label = struct.unpack_from("<I", tasks, task + MissionTask.LABEL)[0]
                name = CASE_LABELS.get(label)
                if kind == 1 and name in owned_cases and name not in first:
                    first[name] = (pointer + task + MissionTask.STATE,
                                   struct.unpack_from("<I", tasks, task + MissionTask.STATE)[0])
        if self.pine.read_bytes(self.mission_table, MissionList.SLOTS * MissionList.SLOT_SIZE) != table:
            return set()
        candidates = {name: address for name, (address, state) in first.items() if state in (0, 1)}
        current = self.pine.batch_read_int32(list(candidates.values()))
        changed = {name: address for (name, address), state in zip(candidates.items(), current, strict=True)
                   if state in (0, 1)}
        writes = [(address, 2) for address in changed.values()]
        if writes:
            self.pine.batch_write_int32(writes)
        return set(changed)

    def _header(self, address):
        if address is None:
            return None
        pointer, count, selected = struct.unpack("<3I", self.pine.read_bytes(address, 12))
        if not 0 < count <= 64 or selected >= count or not ee_pointer(pointer, count * 4):
            return None
        return pointer, count, selected

    def read_entries(self) -> list[CaseMenuEntry]:
        if self.screen_address is None or self.pine.read_int32(self.screen_address) != PauseScreen.CASE_FILES:
            return []
        parent = self._header(self.parent_header)
        child = self._header(self.child_header)
        if parent is None or child is None:
            return []
        parent_node = self.pine.read_int32(parent[0] + parent[2] * 4)
        if not ee_pointer(parent_node, CaseMenuNode.MISSION + 4):
            return []
        operative = self.pine.read_int32(parent_node + CaseMenuNode.MISSION)
        if operative not in range(5601, 5606):
            return []
        nodes = self.pine.batch_read_int32([child[0] + i * 4 for i in range(child[1])])
        if not all(ee_pointer(node, CaseMenuNode.MISSION + 4) for node in nodes):
            return []
        states = []
        for flags in self.pine.read_blocks([(node + CaseMenuNode.SELECTABLE, 8) for node in nodes]):
            selectable, visible = flags[:2]
            mission = struct.unpack_from("<I", flags, 4)[0]
            if selectable not in (0, 1) or visible not in (0, 1) or not ee_pointer(mission, MissionTask.STRIDE):
                return []
            states.append((mission, selectable, visible))
        entries = []
        headers = self.pine.read_blocks([(mission + MissionTask.MODULE, 16) for mission, _, _ in states])
        for index, (node, (mission, selectable, visible), header) in enumerate(zip(nodes, states, headers,
                                                                                   strict=True)):
            module, mask, parent_label, label = struct.unpack("<4I", header)
            if not 1 <= module <= 31 or mask not in (1, 2, 4, 8, 16) or parent_label != operative:
                return []
            entries.append(CaseMenuEntry(index, node, mission, selectable, visible, module, mask, parent_label, label))
        if self._header(self.parent_header) != parent or self._header(self.child_header) != child:
            return []
        return entries

    def apply_access(self, owned_cases: set[str]) -> None:
        """Show and enable only AP-owned cases, preserving mission completion."""
        entries = self.read_entries()
        header = self._header(self.child_header) if entries else None
        for entry in entries:
            name = CASE_LABELS.get(entry.case_label)
            if name is None:
                continue
            desired = int(name in owned_cases)
            if entry.selectable == desired and entry.visible == desired:
                continue
            if self.pine.batch_read_int32([self.screen_address, entry.node + CaseMenuNode.MISSION,
                                          entry.mission + MissionTask.LABEL]) != [
                    PauseScreen.CASE_FILES, entry.mission, entry.case_label]:
                return
            self.pine.batch_write_int8([(entry.node + CaseMenuNode.SELECTABLE, desired),
                                        (entry.node + CaseMenuNode.VISIBLE, desired)])

        if header is not None and self._header(self.child_header) == header:
            allowed = [entry.index for entry in entries
                       if CASE_LABELS.get(entry.case_label) in owned_cases]
            if allowed and header[2] not in allowed:
                if self.pine.read_int32(self.screen_address) == PauseScreen.CASE_FILES:
                    self.pine.batch_write_int32([(self.child_header + 8, allowed[0])])
