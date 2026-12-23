"""Automated tests for the Star Citizen Info Pack builder."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parents[1]
if str(PACK_ROOT) not in sys.path:
    sys.path.insert(0, str(PACK_ROOT))

from starlens.builder import build_pack
from starlens.ini import UTF8_BOM, extract_mission_tokens, parse_ini_file
from starlens.modules.journal import format_where_to_mine


FIXTURE = PACK_ROOT / "fixtures" / "global.sample.ini"
RULES = PACK_ROOT / "rules"


class PackBuilderTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.out = Path(self._tmp.name)
        self.result = build_pack(
            base_path=FIXTURE,
            rules_dir=RULES,
            out_dir=self.out,
            version="0.1.0",
            sc_build="sample",
        )
        self.built = parse_ini_file(self.result["ini"])
        self.base = parse_ini_file(FIXTURE)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_preserves_bom_and_crlf(self) -> None:
        data = self.result["ini"].read_bytes()
        self.assertTrue(data.startswith(UTF8_BOM))
        self.assertIn(b"\r\n", data)
        self.assertNotIn(b"\n", data.replace(b"\r\n", b""))

    def test_preserves_key_order_comments_and_untouched_values(self) -> None:
        self.assertEqual(self.base.keys(), self.built.keys())
        self.assertEqual(self.base.lines[0].kind, "comment")
        self.assertEqual(self.built.lines[0].raw, self.base.lines[0].raw)
        self.assertEqual(self.built.get("Frontend_MainMenu"), "Play")
        self.assertEqual(self.built.get("KeepTrailingSpace"), "value with trailing space ")
        self.assertEqual(self.built.get("EqualsInValue"), "Use this = that")
        self.assertEqual(self.built.get("ItemGathering_Short,P"), self.base.get("ItemGathering_Short,P"))

    def test_ship_names_stay_vanilla(self) -> None:
        for key in (
            "vehicle_NameAEGS_Avenger_Titan",
            "vehicle_NameDRAK_Cutlass_Black",
            "vehicle_NameORIG_300i",
        ):
            self.assertEqual(self.built.get(key), self.base.get(key))

    def test_contracts_blueprints_reputation_hauling_threats_warnings(self) -> None:
        hrt = self.built.get("BHG_Bounty_HRT_title") or ""
        self.assertEqual(
            hrt,
            "<EM4>HRT Bounty: ~mission(TargetName)</EM4> <EM4>[500 Rep + BP]</EM4>",
        )
        self.assertIn("~mission(TargetName)", hrt)
        desc = self.built.get("BHG_Bounty_HRT_desc") or ""
        self.assertIn("<EM4>BLUEPRINTS</EM4>", desc)
        self.assertIn("• FR-66 Shield", desc)
        self.assertIn("Rank: Tracker License", desc)
        self.assertIn("<EM4>+500 REP · Bounty Hunters Guild</EM4>", desc)
        self.assertIn("<EM4>THREAT</EM4>  4 ships · Ace 15%", desc)
        self.assertIn("<EM4>COOLDOWN</EM4>  10 min", desc)
        self.assertIn("~mission(Location|Address)", desc)

        haul_title = self.built.get("Covalex_HaulCargo_AtoB_title") or ""
        self.assertEqual(
            haul_title,
            "<EM3>Direct</EM3>  <EM4>~mission(Location) → ~mission(Destination)</EM4> <EM4>[150 Rep + BP*]</EM4>",
        )
        self.assertIn("<EM3>Direct</EM3>", haul_title)
        self.assertIn("~mission(Location) → ~mission(Destination)", haul_title)

        vlrt = self.built.get("BHG_Bounty_VLRT_title") or ""
        self.assertEqual(
            vlrt,
            "<EM4>VLRT Bounty: ~mission(TargetName)</EM4> <EM4>[50 Rep]</EM4>",
        )
        patrol = self.built.get("Foxwell_Patrol_title") or ""
        self.assertEqual(patrol, "<EM4>Patrol the Shipping Lane</EM4> <EM4>[BP]</EM4>")
        ambush_title = self.built.get("Pyro_Ambush_title") or ""
        self.assertTrue(ambush_title.startswith("<EM2>[Pyro]</EM2> <EM2>[CS Risk]</EM2> "))
        self.assertTrue(
            ambush_title.endswith(
                "<EM4>Ambush the Convoy</EM4> <EM4>[200 Rep + BP]</EM4>"
            )
        )
        self.assertNotIn("[200 Rep + BP +", ambush_title)
        haul_desc = self.built.get("Covalex_HaulCargo_AtoB_desc") or ""
        self.assertIn("Shared contract text", haul_desc)
        self.assertIn("<EM4>+150 REP · Covalex Shipping</EM4>", haul_desc)
        self.assertIn("~mission(MissionMaxSCUSize)", haul_desc)

        collect = self.built.get("Covalex_HaulCargo_MultiToSingle_title") or ""
        self.assertIn("<EM4>Collect  ~mission(Location) → ~mission(Destination)</EM4>", collect)
        self.assertIn("~mission(Location) → ~mission(Destination)", collect)

        pyro = self.built.get("Pyro_RecoverCargo_title") or ""
        self.assertEqual(
            pyro,
            "<EM2>[Pyro]</EM2> <EM2>[Unmonitored]</EM2> <EM4>Recover Stolen Cargo</EM4>",
        )
        self.assertIn("<EM2>[Pyro]</EM2>", pyro)
        self.assertIn("<EM2>[Unmonitored]</EM2>", pyro)
        crime = self.built.get("Illegal_MonitorHack_title") or ""
        self.assertEqual(
            crime,
            "<EM2>[CS Risk]</EM2> <EM2>Disable the Comms Array</EM2>",
        )
        self.assertIn("<EM2>[CS Risk]</EM2>", crime)
        vaughn = self.built.get("Vaughn_Hit_title") or ""
        self.assertEqual(
            vaughn,
            "<EM2>Remove the Witness</EM2> [Chain 2/5] <EM2>[300 Rep]</EM2>",
        )
        self.assertIn("~mission(TargetName)", self.built.get("Vaughn_Hit_desc") or "")
        briefing = self.built.get("CFP_Briefing_title") or ""
        self.assertEqual(briefing, "<EM4>Meet the CFP Contact</EM4> [Chain #2]")
        eckhart = self.built.get("Eckhart_Outpost_title") or ""
        self.assertEqual(
            eckhart,
            "<EM4>Secure the Outpost</EM4> [Chain 2/5] <EM4>[500 Rep + BP]</EM4>",
        )
        ambush = self.built.get("Pyro_Ambush_desc") or ""
        self.assertIn("<EM2>[Pyro]</EM2>", ambush)
        self.assertIn("<EM2>[CS Risk]</EM2>", ambush)
        self.assertNotIn("<font", self.built.get("Illegal_MonitorHack_title") or "")
        self.assertNotIn("font color", "".join(line.value or "" for line in self.built.entries()))
        self.assertIn("~mission(Location)", ambush)

    def test_component_tags_and_stat_strips(self) -> None:
        self.assertEqual(
            self.built.get("item_NameSHLD_GODI_S01_FR66"),
            "FR-66  S1 · Mil-A · FR-66",
        )
        self.assertEqual(
            self.built.get("item_NamePOWR_JUST_S01_Fortitude"),
            "Fortitude  S1 · Mil-A · FR-66",
        )
        self.assertEqual(
            self.built.get("item_NameQDRV_TARS_S01_Expedition"),
            "Expedition  S1 · Civ-B",
        )
        shield = self.built.get("item_DescSHLD_GODI_S01_FR66") or ""
        self.assertIn("<EM4>HP 4,200 · Regen 420/s</EM4>", shield)
        power = self.built.get("item_DescPOWR_JUST_S01_Fortitude") or ""
        self.assertIn("<EM4>Output 18 pwr</EM4>", power)
        cooler = self.built.get("item_DescCOOL_JSPN_S01_UltraFlow") or ""
        self.assertIn("<EM4>Cooling 22/s</EM4>", cooler)
        qd_fast = self.built.get("item_DescQDRV_WETK_S02_XL1") or ""
        self.assertIn("<EM4>Speed 283,000 km/s · Fast</EM4>", qd_fast)
        qd_range = self.built.get("item_DescQDRV_TARS_S01_Expedition") or ""
        self.assertIn("<EM4>Speed 168,000 km/s · Long-Range</EM4>", qd_range)

    def test_weapons_missiles_and_dps_lines(self) -> None:
        self.assertEqual(
            self.built.get("item_NameBEHR_LaserCannon_S4"),
            "Omnisky XII Cannon  S4 · Laser",
        )
        self.assertEqual(
            self.built.get("item_NameKLWE_MassDriver_S3"),
            "Sledge III Mass Driver  S3 · Ballistic",
        )
        cannon = self.built.get("item_DescBEHR_LaserCannon_S4") or ""
        self.assertIn("<EM4>DPS 612 · Laser · 1480 m/s</EM4>", cannon)
        self.assertEqual(self.built.get("item_NameMISL_S02_Arrow_EM"), "Arrow II  [EM]")
        self.assertEqual(self.built.get("item_NameMISL_S01_Pioneer_IR"), "Pioneer I  [IR]")
        self.assertEqual(self.built.get("item_NameMISL_S03_Tempest_CS"), "Tempest III  [CS]")

    def test_fps_mining_consumables(self) -> None:
        self.assertTrue((self.built.get("item_Namebehr_rifle_ballistic_01_mag") or "").endswith("[P4-AR]"))
        self.assertTrue((self.built.get("item_Nameksar_rifle_energy_01_mag") or "").endswith("[FS-9]"))
        self.assertTrue((self.built.get("item_Namecds_armor_heavy_core_01") or "").endswith("[H · 180k]"))
        self.assertTrue((self.built.get("item_Namecds_backpack_light_01") or "").endswith("[L · 80k]"))
        self.assertEqual(self.built.get("items_commodities_slam"), "[!] SLAM")
        self.assertEqual(self.built.get("item_Namegrin_multitool_tractor"), "Tractorbeam")
        self.assertEqual(self.built.get("item_Namegrin_multitool_mining"), "Mining")
        self.assertEqual(self.built.get("item_Namegrin_multitool_salvage"), "Salvage")
        self.assertEqual(self.built.get("item_Namegrin_multitool_medical"), "Medical")
        self.assertEqual(self.built.get("items_commodities_hephaestanite"), "Heph (Raw)")
        self.assertEqual(self.built.get("items_commodities_quantanium"), "Quant (Raw)")
        self.assertEqual(self.built.get("MineMode_ScanResults_Header"), "SCAN")
        helix = self.built.get("item_DescMiningLaser_S1_Helix") or ""
        self.assertIn("<EM4>Power +12% · Instability -4% · Resistance -6%</EM4>", helix)
        gadget = self.built.get("item_DescMiningGadget_Sabir") or ""
        self.assertIn("<EM4>Power +5% · Instability -20% · Resistance -12%</EM4>", gadget)
        food = self.built.get("item_Desc_food_cruz_01") or ""
        self.assertIn("<EM4>Hunger +18% · Hydration +4%</EM4>", food)
        drink = self.built.get("item_Desc_drink_water_01") or ""
        self.assertIn("<EM4>Hunger +0% · Hydration +25%</EM4>", drink)
        med = self.built.get("item_Desc_medpen_hemozal") or ""
        self.assertIn("<EM4>Treats T1 injuries</EM4>", med)

    def test_journal_where_to_mine_is_alphabetical(self) -> None:
        body = self.built.get("InfoPack_Journal_Ore_Body") or ""
        self.assertIn("<EM4>WHERE TO MINE</EM4>", body)
        self.assertIn("<EM4>Bexalite</EM4> [Rare] — Aaron Halo, Lyria, Wala", body)
        self.assertIn("<EM4>MINING QUICK GUIDE</EM4>", body)
        names = []
        for line in body.split("\\n"):
            if line.startswith("<EM4>") and "</EM4> [" in line:
                names.append(line.split("</EM4>")[0].removeprefix("<EM4>"))
        self.assertEqual(names, sorted(names, key=str.lower))
        self.assertEqual(self.built.get("InfoPack_Journal_Ore_Title"), "Ore Rarity & Mining Quick Guide")
        components = self.built.get("InfoPack_Journal_Components_Body") or ""
        self.assertIn("<EM4>CLASS</EM4>", components)
        blueprints = self.built.get("InfoPack_Journal_Blueprints_Body") or ""
        self.assertIn("<EM4>HOW TO READ CONTRACTS</EM4>", blueprints)
        tips = self.built.get("InfoPack_Journal_RefuelSalvage_Body") or ""
        self.assertIn("<EM4>REFUELING</EM4>", tips)

    def test_mission_tokens_preserved_on_changed_keys(self) -> None:
        before = {line.key: line.value or "" for line in self.base.entries()}
        for line in self.built.entries():
            original = before.get(line.key, "")
            if original == (line.value or ""):
                continue
            for token in extract_mission_tokens(original):
                self.assertIn(token, line.value or "", msg=line.key)

    def test_idempotent_rebuild_from_same_base(self) -> None:
        second_dir = Path(self._tmp.name) / "again"
        second = build_pack(
            base_path=FIXTURE,
            rules_dir=RULES,
            out_dir=second_dir,
            version="0.1.0",
            sc_build="sample",
        )
        self.assertEqual(self.result["ini"].read_bytes(), second["ini"].read_bytes())

    def test_rebuild_from_already_patched_titles(self) -> None:
        patched_dir = Path(self._tmp.name) / "patched"
        patched = build_pack(
            base_path=self.result["ini"],
            rules_dir=RULES,
            out_dir=patched_dir,
            version="0.1.0",
            sc_build="sample",
        )
        rebuilt = parse_ini_file(patched["ini"])
        self.assertEqual(
            rebuilt.get("BHG_Bounty_HRT_title"),
            "<EM4>HRT Bounty: ~mission(TargetName)</EM4> <EM4>[500 Rep + BP]</EM4>",
        )
        self.assertEqual(
            rebuilt.get("Vaughn_Hit_title"),
            "<EM2>Remove the Witness</EM2> [Chain 2/5] <EM2>[300 Rep]</EM2>",
        )
        self.assertEqual(
            rebuilt.get("Illegal_MonitorHack_title"),
            "<EM2>[CS Risk]</EM2> <EM2>Disable the Comms Array</EM2>",
        )
        self.assertEqual(
            rebuilt.get("Eckhart_Outpost_title"),
            "<EM4>Secure the Outpost</EM4> [Chain 2/5] <EM4>[500 Rep + BP]</EM4>",
        )
        self.assertEqual(
            rebuilt.get("Covalex_HaulCargo_AtoB_title"),
            "<EM3>Direct</EM3>  <EM4>~mission(Location) → ~mission(Destination)</EM4> <EM4>[150 Rep + BP*]</EM4>",
        )

    def test_manifest_zip_diff_and_whats_new(self) -> None:
        manifest = json.loads(self.result["manifest"].read_text(encoding="utf-8"))
        self.assertEqual(manifest["pack"], "Star Citizen Info Pack")
        self.assertEqual(manifest["version"], "0.1.0")
        self.assertEqual(manifest["scBuild"], "sample")
        for category in (
            "contracts",
            "components",
            "weapons",
            "missiles",
            "fps",
            "mining",
            "consumables",
            "journal",
        ):
            self.assertGreater(manifest["modified"][category], 0, category)
        self.assertIn("global.ini", manifest["sha256"])
        self.assertIn("StarCitizenInfoPack-0.1.0.zip", manifest["sha256"])
        self.assertIn("whatsNew", manifest)
        self.assertTrue(manifest["whatsNew"]["lines"])
        self.assertGreater(manifest["whatsNew"]["contractsChanged"], 0)
        self.assertTrue(self.result["diff"].exists())
        self.assertTrue(self.result["notes"].exists())
        self.assertEqual(
            (self.out / "user.cfg").read_text(encoding="utf-8").strip(),
            "g_language = english",
        )
        with zipfile.ZipFile(self.result["zip"]) as archive:
            names = set(archive.namelist())
        self.assertIn("data/Localization/english/global.ini", names)
        self.assertIn("user.cfg", names)
        self.assertIn("manifest.json", names)
        self.assertEqual(self.result["zip"].name, "StarCitizenInfoPack-0.1.0.zip")

    def test_where_to_mine_helper_sorts_a_to_z(self) -> None:
        lines = format_where_to_mine(
            [
                {"name": "Quantanium", "rarity": "Legendary", "locations": ["Lyria"]},
                {"name": "Agricium", "rarity": "Uncommon", "locations": ["Daymar"]},
            ]
        )
        self.assertEqual(lines[0], "<EM4>WHERE TO MINE</EM4>")
        self.assertTrue(lines[1].startswith("<EM4>Agricium</EM4>"))
        self.assertTrue(lines[2].startswith("<EM4>Quantanium</EM4>"))


if __name__ == "__main__":
    unittest.main()
