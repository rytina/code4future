"""Tests mit kleinen, künstlich erzeugten Bedrock-Dateien."""

import json
from itertools import combinations
from pathlib import Path
import struct
import shutil
import subprocess
import sys
import tempfile
import unittest

from mcstructure6 import PARTS, render, water_phase


def integer(value):
    return struct.pack("<i", value)


def string(value):
    data = value.encode("utf-8")
    return struct.pack("<H", len(data)) + data


def tag(kind, key, data):
    return bytes([kind]) + string(key) + data


def integers(values):
    return b"\x03" + integer(len(values)) + b"".join(map(integer, values))


def structure(x, second=-1, material="minecraft:glass", y=12, z=-20, states=None):
    """Vier Positionen mit zwei gleichen Blöcken, einer Lücke und Luft."""
    def state_tag(key, value):
        if isinstance(value, bool):
            return tag(1, key, bytes([value]))
        if isinstance(value, int):
            return tag(3, key, integer(value))
        return tag(8, key, string(value))

    palette = b"".join(
        tag(8, "name", string(name)) + tag(10, "states", encoded_states + b"\0") + b"\0"
        for name, encoded_states in (
            (material, b"".join(state_tag(k, v) for k, v in (states or {}).items())),
            ("minecraft:air", b""),
        )
    )
    blocks = tag(9, "block_palette", b"\x0a" + integer(2) + palette)
    layers = b"\x09" + integer(2) + integers([0, 0, -1, 1]) + integers([second] * 4)
    body = tag(9, "block_indices", layers)
    body += tag(10, "palette", tag(10, "default", blocks + b"\0") + b"\0")
    root = tag(9, "size", integers([1, 1, 4]))
    root += tag(9, "structure_world_origin", integers([x, y, z]))
    return tag(10, "", root + tag(10, "structure", body + b"\0") + b"\0")


class ConverterTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        for x, part in enumerate(("LO", "LU", "MU", "OM", "OR", "UR")):
            (self.folder / f"mein_haus_{part}.mcstructure").write_bytes(structure(x))
        self.ur = self.folder / "mein_haus_UR.mcstructure"
        self.output = self.folder / "haus.ts"

    def convert(self, *args):
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(Path(__file__).with_name("mcstructure6.py").resolve()),
             ".", "mein_haus", "-o", "haus.ts", *args],
            cwd=self.folder, capture_output=True, encoding="utf-8"
        )

    def test_positions_and_commands(self):
        result = self.convert("--start", "100", "30", "-40")
        self.assertEqual(result.returncode, 0, result.stderr)
        code = self.output.read_text(encoding="utf-8")
        self.assertIn("let startZ = -40", code)
        self.assertIn("minecraft:glass", code)
        self.assertIn("gesendet % 5 == 0", code)
        self.assertIn('player.onChat("bauen_alle"', code)
        for x, part in enumerate(("lo", "lu", "mu", "mo", "ro", "ru"), -1):
            self.assertIn(f'player.onChat("bauen_{part}"', code)
            section = code.split(f"const DATEN_{part.upper()}: number[][] = ")[1]
            rows = json.loads(section.split("\n\n")[0])
            self.assertEqual([r[:7] for r in rows],
                             [[x, 0, 3, x, 0, 3, 3], [x, 0, 0, x, 0, 1, 25]])

    def test_block_state_separators(self):
        self.keep_parts("LU")
        (self.folder / "mein_haus_LU.mcstructure").write_bytes(
            structure(1, material="minecraft:stone_brick_wall", states={
                "wall_connection_type_north": "tall", "wall_post_bit": True,
            }))
        for args, expected in (
            ((), 'minecraft:stone_brick_wall ["wall_connection_type_north":"tall","wall_post_bit":true]'),
            (("--block-state-separator", "equals"),
             'minecraft:stone_brick_wall ["wall_connection_type_north"="tall","wall_post_bit"=true]'),
        ):
            with self.subTest(args=args):
                result = self.convert("--force", *args)
                self.assertEqual(result.returncode, 0, result.stderr)
                code = self.output.read_text(encoding="utf-8")
                palette = json.loads(code.split("const extra: string[] = ", 1)[1].split("\n\n", 1)[0])
                self.assertEqual(palette, [expected])

    def test_adjacent_barriers_in_build_and_repair(self):
        (self.folder / "mein_haus_MU.mcstructure").write_bytes(structure(2, material="minecraft:barrier"))
        self.ur.write_bytes(structure(5, material="minecraft:barrier"))
        result = self.convert()
        self.assertEqual(result.returncode, 0, result.stderr)
        code = self.output.read_text(encoding="utf-8")
        section = code.split("const DATEN_RU: number[][] = ")[1]
        rows = json.loads(section.split("\n\n")[0])
        barriers = [r[:6] for r in rows if r[6] == 16]
        self.assertEqual(barriers, [[4, 0, 0, 4, 0, 0], [4, 0, 1, 4, 0, 1]])
        repair = code.split('player.onChat("mein_haus_barriere"')[1]
        self.assertIn("for (let r of DATEN_RU)", repair)
        self.assertIn("if (r[6] == 16) fuelleZeile(r)", repair)
        self.assertLess(repair.index("if (aktiv) return"), repair.index("aktiv = true"))
        self.assertLess(repair.index("aktiv = true"), repair.index("for ("))
        self.assertGreater(repair.index("aktiv = false"), repair.rindex("fuelleZeile(r)"))
        self.assertEqual(repair.count("aktiv = false"), 1)
        self.assertEqual(repair.count("fuelleZeile(r)"), 2)

    def test_water_phases_across_cells(self):
        index = {}
        rows = [
            [0, 0, 0, 8, 8, 8, 4],
            [8, 8, 8, 9, 9, 9, 4],   # gleicher Zustand
            [10, 8, 8, 12, 9, 9, 5],  # gleiche Zelle, kein Schnitt
            [8, 8, 8, 12, 9, 9, 5],   # gemeinsame Ecke
            [0, 0, 0, 12, 9, 9, 6],   # späteste Abhängigkeit zählt
            [24, 0, 0, 24, 0, 0, 6],
        ]
        self.assertEqual([water_phase(r, 3, index) for r in rows], [3, 3, 3, 4, 5, 3])

    def keep_parts(self, *parts):
        for path in self.folder.glob("*.mcstructure"):
            if path.stem.rsplit("_", 1)[-1] not in parts:
                path.unlink()

    def test_partial_bridge(self):
        self.keep_parts("LU", "MU", "UR")
        result = self.convert("--start", "100", "30", "-40")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Übersprungene Lagen: LO, MO, RO", result.stdout)
        code = self.output.read_text(encoding="utf-8")
        self.assertIn("let startX = 100", code)
        self.assertIn("let startY = 30", code)
        self.assertIn("let startZ = -40", code)
        self.assertIn("Gesamtprojekt fertig: 3/3", code)
        master = code.split("function baue_alle() {", 1)[1].split('player.onChat("bauen_alle"', 1)[0]
        self.assertLess(master.index("baue_lu()"), master.index("baue_mu()"))
        self.assertLess(master.index("baue_mu()"), master.index("baue_ru()"))
        for part, x in (("lu", 0), ("mu", 1), ("ru", 4)):
            self.assertIn(f'player.onChat("bauen_{part}"', code)
            section = code.split(f"const DATEN_{part.upper()}: number[][] = ")[1]
            rows = json.loads(section.split("\n\n")[0])
            self.assertEqual([r[:7] for r in rows],
                             [[x, 0, 3, x, 0, 3, 3], [x, 0, 0, x, 0, 1, 25]])
        for part in ("lo", "mo", "ro"):
            self.assertNotIn(f"DATEN_{part.upper()}", code)
            self.assertNotIn(f'player.onChat("bauen_{part}"', code)
            self.assertNotIn(f"baue_{part}()", code)

    def test_without_lu_uses_first_present_origin(self):
        self.keep_parts("OM", "UR")
        self.ur.write_bytes(structure(5, material="minecraft:barrier"))
        result = self.convert("--start", "20", "40", "60")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("LU fehlt; Bezugspunkt ist MO bei (3, 12, -20)", result.stdout)
        code = self.output.read_text(encoding="utf-8")
        self.assertIn("Ursprung von mein_haus_mo (3, 12, -20)", code)
        self.assertIn("let startX = 20", code)
        self.assertIn("let startY = 40", code)
        self.assertIn("let startZ = 60", code)
        self.assertIn("Gesamtprojekt fertig: 2/2", code)
        for part, x in (("MO", 0), ("RU", 2)):
            rows = json.loads(code.split(f"const DATEN_{part}: number[][] = ")[1].split("\n\n")[0])
            self.assertTrue(all(row[0] == x and row[3] == x for row in rows))
        repair = code.split('player.onChat("mein_haus_barriere"')[1]
        self.assertIn("for (let r of DATEN_RU)", repair)
        self.assertNotIn("DATEN_MO", repair)
        self.assertNotIn("DATEN_LU", code)

    def test_single_part_auto_discovery(self):
        self.keep_parts("OR")
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(Path(__file__).with_name("mcstructure6.py").resolve()),
             ".", "-o", "haus.ts"], cwd=self.folder, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        code = self.output.read_text(encoding="utf-8")
        self.assertIn("let startX = 4", code)
        self.assertIn("let startY = 12", code)
        self.assertIn("let startZ = -20", code)
        self.assertIn("Starte Gesamtprojekt (1 Abschnitt)", code)
        self.assertIn("Gesamtprojekt fertig: 1/1", code)
        self.assertIn('player.onChat("bauen_ro"', code)
        self.assertEqual(code.count("const DATEN_"), 1)

    def test_all_nonempty_subsets_generate_only_present_commands(self):
        for size in range(1, len(PARTS) + 1):
            for subset in combinations(PARTS, size):
                with self.subTest(subset=subset):
                    # Jede Teilmenge auch mit Barrieren prüfen.
                    parts = {k: [[0, 0, 0, 0, 0, 0, 16, 0]] for k in subset}
                    code = render("bridge", parts, (1, 2, 3), (4, 5, 6), 5, {}).decode("utf-8")
                    for k in PARTS:
                        self.assertEqual(f"DATEN_{k.upper()}" in code, k in subset)
                        self.assertEqual(f"baue_{k}()" in code, k in subset)
                        self.assertEqual(f'player.onChat("bauen_{k}"' in code, k in subset)
                    self.assertIn(f"Gesamtprojekt fertig: {size}/{size}", code)
                    self.assertNotIn("@PART", code)
                    self.assertNotIn("@CALLS@", code)

    def test_no_parts(self):
        self.keep_parts()
        result = self.convert()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Genau einen Strukturnamen", result.stderr)
        self.assertFalse(self.output.exists())

    def test_duplicate_alias(self):
        self.keep_parts("OM")
        (self.folder / "mein_haus_MO.mcstructure").write_bytes(structure(3))
        self.assertIn("Doppelte Lage", self.convert().stderr)
        self.assertFalse(self.output.exists())

    def test_corrupt_present_file_is_not_skipped(self):
        self.keep_parts("LU", "MU")
        (self.folder / "mein_haus_MU.mcstructure").write_bytes(b"broken")
        self.assertIn("mein_haus_MU.mcstructure", self.convert().stderr)
        self.assertFalse(self.output.exists())

    def test_overlap(self):
        self.ur.write_bytes(structure(0))
        self.assertIn("überlappen", self.convert().stderr)
        self.assertFalse(self.output.exists())

    def test_second_layer(self):
        self.ur.write_bytes(structure(5, second=0))
        self.assertIn("zweite Blockschicht", self.convert().stderr)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.convert("--nur-hauptschicht").returncode, 0)

    def test_existing_output(self):
        self.output.write_bytes(b"original")
        self.assertNotEqual(self.convert().returncode, 0)
        self.assertEqual(self.output.read_bytes(), b"original")


class MakeCodeRuntimeTest(unittest.TestCase):
    """Generierten Code in einem deterministischen MakeCode-Modell ausführen."""

    @classmethod
    def setUpClass(cls):
        cls.node = shutil.which("node")
        if not cls.node or subprocess.run(
            [cls.node, "-e", "if (typeof require('node:module').stripTypeScriptTypes !== 'function') process.exit(1)"],
            capture_output=True
        ).returncode != 0:
            raise unittest.SkipTest("MakeCode-Modell benötigt Node.js mit stripTypeScriptTypes (z.B. Node.js 24)")

    def execute_fixture(self, exports, target, expected, states_by_part=None):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for part, ((x, y, z), material) in exports.items():
                (folder / f"bridge_{part}.mcstructure").write_bytes(
                    structure(x, material=material, y=y, z=z,
                              states=(states_by_part or {}).get(part)))
            args = [sys.executable, "-X", "utf8",
                    str(Path(__file__).with_name("mcstructure6.py").resolve()),
                    ".", "bridge"]
            if target:
                args.extend(["--start", *map(str, target)])
            conversion = subprocess.run(args, cwd=folder, capture_output=True,
                                        encoding="utf-8", timeout=10)
            self.assertEqual(conversion.returncode, 0, conversion.stderr)
            # Erwartete absolute Koordinaten unabhängig von den generierten Daten festlegen.
            scenario = {"name": "bridge", "parts": {
                part: {"origin": origin, "material": material}
                for part, (origin, material) in expected.items()
            }}
            config = folder / "scenario.json"
            config.write_text(json.dumps(scenario), encoding="utf-8")
            execution = subprocess.run(
                [self.node, str(Path(__file__).with_name("makecode_test_runtime.cjs").resolve()),
                 str(folder / "bridge-CodeBuilder.ts"), str(config)],
                cwd=folder, capture_output=True, encoding="utf-8", timeout=30
            )
            self.assertEqual(execution.returncode, 0, execution.stdout + execution.stderr)
            self.assertIn("MakeCode-Modell geprüft:", execution.stdout)

    def test_bridge_with_missing_upper_row_and_shifted_origin(self):
        self.execute_fixture(
            {"lu": ((10, 12, 20), "minecraft:stone"),
             "mu": ((10, 12, 26), "minecraft:glass"),
             "ru": ((10, 12, 32), "minecraft:barrier")},
            (100, 30, -40),
            {"lu": ((100, 30, -40), "minecraft:stone"),
             "mu": ((100, 30, -34), "minecraft:glass"),
             "ru": ((100, 30, -28), "minecraft:barrier")},
        )

    def test_missing_lu_and_shift_on_all_axes(self):
        self.execute_fixture(
            {"om": ((5, 12, -20), "minecraft:stone"),
             "ur": ((3, 14, -15), "minecraft:barrier")},
            (-10, 70, 40),
            {"mo": ((-10, 70, 40), "minecraft:stone"),
             "ru": ((-12, 72, 45), "minecraft:barrier")},
        )

    def test_single_file_at_original_coordinates(self):
        self.execute_fixture(
            {"lo": ((8, 15, -20), "minecraft:glass")},
            None,
            {"lo": ((8, 15, -20), "minecraft:glass")},
        )

    def test_bridge_wall_and_stair_states_in_legacy_commands(self):
        self.execute_fixture(
            {"lu": ((10, 12, 20), "minecraft:stone_brick_wall"),
             "mu": ((10, 12, 26), "minecraft:oak_stairs")},
            (100, 30, -40),
            {"lu": ((100, 30, -40),
                    'minecraft:stone_brick_wall ["wall_connection_type_north":"tall","wall_post_bit":false]'),
             "mu": ((100, 30, -34),
                    'minecraft:oak_stairs ["upside_down_bit":true,"weirdo_direction":2]')},
            states_by_part={
                "lu": {"wall_connection_type_north": "tall", "wall_post_bit": False},
                "mu": {"upside_down_bit": True, "weirdo_direction": 2},
            },
        )
