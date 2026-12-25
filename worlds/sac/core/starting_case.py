from worlds.sac.constants import ALL_CASES


class StartingCase:
    def __init__(self):
        self.case_name = None

    def configure(self, slot_data):
        name = slot_data.get("starting_case")
        if name is not None:
            case = next((case for case in ALL_CASES if case.name == name), None)
            if case is None or not slot_data.get("operatives", {}).get(case.operative, 0):
                raise ValueError(f"Invalid or disabled starting case: {name!r}")
        self.case_name = name
