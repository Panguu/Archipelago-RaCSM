from .bases import (
    ALL_PLANETS,
    ANY_PROJECTILE,
    CHALLAX_ITEMS,
    KALIDON_ITEMS,
    METALIS_ITEMS,
    RYLLUS_ITEMS,
    RACSizeMatterTestBase,
)

_OTTO = "Quodrona: Defeat Otto Destruct"


class TestPlanetAccess(RACSizeMatterTestBase):
    run_default_tests = False
    options = {"starting_weapons": 0, "starting_gadgets": 0}

    def test_each_planet_opens_with_its_items(self) -> None:
        self.assertTrue(self.can_reach_region("Pokitaru"))
        for planet in ("Ryllus", "Kalidon", "Metalis", "Dreamtime", "Outpost Omega",
                       "Challax", "Dayni Moon", "Inside Clank", "Quodrona"):
            self.assertFalse(self.can_reach_region(planet), planet)
        self.assertBeatable(False)
        for planet, items in (
            ("Ryllus", RYLLUS_ITEMS),
            ("Kalidon", KALIDON_ITEMS),
            ("Metalis", METALIS_ITEMS),
            ("Challax", CHALLAX_ITEMS),
            ("Quodrona", ALL_PLANETS),
        ):
            self.assertFalse(self.can_reach_region(planet), planet)
            self.collect_by_name(items)
            self.assertTrue(self.can_reach_region(planet), planet)
        self.assertTrue(self.can_reach_location("Quodrona Completed"))
        self.assertBeatable(True)

    def test_pokitaru_and_ryllus_infobots_are_independent(self) -> None:
        infobot = self.world.create_item("Infobot: Pokitaru")
        self.remove([infobot])
        self.assertFalse(self.can_reach_region("Pokitaru"))
        self.collect([infobot])
        self.assertTrue(self.can_reach_region("Pokitaru"))
        self.assertFalse(self.can_reach_region("Ryllus"))
        self.collect_by_name(["Infobot: Ryllus"])
        self.remove([infobot])
        self.assertFalse(self.can_reach_region("Pokitaru"))
        self.assertTrue(self.can_reach_region("Ryllus"))


class TestLocationRules(RACSizeMatterTestBase):
    run_default_tests = False
    options = {"starting_weapons": 0, "starting_gadgets": 0, "skill_points": 1}

    def assert_needs(self, location: str, before: list[str], needed: list[str]) -> None:
        self.collect_by_name(before)
        self.assertFalse(self.can_reach_location(location), location)
        self.collect_by_name(needed)
        self.assertTrue(self.can_reach_location(location), location)

    def test_pokitaru_train_faster_needs_projectile(self) -> None:
        self.assert_needs("Pokitaru: Skill Point: Train Faster", [], [ANY_PROJECTILE])

    def test_ryllus_after_the_wall_needs_sprout(self) -> None:
        self.assert_needs("Ryllus: T-Bolt: After the Wall",
                          [ANY_PROJECTILE, "Hypershot", "Infobot: Ryllus"], ["Sprout-O-Matic"])

    def test_kalidon(self) -> None:
        self.collect_by_name(KALIDON_ITEMS)
        self.assertTrue(self.can_reach_location("Kalidon: T-Bolt: Behind Ship"))
        self.assert_needs("Kalidon: T-Bolt: Grav-Ramps", [], ["Shrink Ray"])

    def test_metalis_polarized_door_needs_polarizer(self) -> None:
        self.assert_needs("Metalis: T-Bolt: Behind the Polarized Door", METALIS_ITEMS, ["Polarizer"])

    def test_challax(self) -> None:
        self.assert_needs("Challax: T-Bolt: Mimic Plant Lob", [
            ANY_PROJECTILE, "Hypershot", "Infobot: Kalidon",
            "Shrink Ray", "Infobot: Metalis", "Polarizer", "Infobot: Challax",
        ], ["Sprout-O-Matic"])
        self.assertTrue(self.can_reach_location("Challax: T-Bolt: Hidden Room"))

    def test_dayni_moon_barnyard_needs_sprout(self) -> None:
        self.assert_needs("Dayni Moon: T-Bolt: Planting at the Barnyard", [
            ANY_PROJECTILE, "Hypershot", "Infobot: Kalidon", "Shrink Ray", "Infobot: Metalis",
            "Polarizer", "Infobot: Challax", "Infobot: Dayni Moon",
        ], ["Sprout-O-Matic"])


class TestOttoIsOnlyAnEventForDefeatOtto(RACSizeMatterTestBase):
    run_default_tests = False

    def test_otto_holds_no_item(self) -> None:
        names = {location.name for location in self.multiworld.get_locations(self.player)}
        self.assertNotIn(_OTTO, names)
        self.assertIn("Quodrona Completed", names)


class TestOttoIsALocationForOtherGoals(RACSizeMatterTestBase):
    options = {"goal": "pick_and_mix", "pick_and_mix_goals": ["Defeat Otto", "Skill Points"],
               "skill_points": "easy"}

    def test_otto_holds_an_item(self) -> None:
        self.assertIn(_OTTO, {location.name for location in self.multiworld.get_locations(self.player)})
