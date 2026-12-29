"""Tests mit kleinen, künstlich erzeugten Bedrock-Dateien."""

import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

from mcstructure6 import water_phase


def integer(value):
    return struct.pack("<i", value)


def string(value):
    data = value.encode("utf-8")
    return struct.pack("<H", len(data)) + data


def tag(kind, key, data):
    return bytes([kind]) + string(key) + data


def integers(values):
    return b"\x03" + integer(len(values)) + b"".join(map(integer, values))


def structure(x, second=-1, material="minecraft:glass"):
    """Vier Positionen mit zwei gleichen Blöcken, einer Lücke und Luft."""
    palette = b"".join(
        tag(8, "name", string(name)) + tag(10, "states", b"\0") + b"\0"
        for name in (material, "minecraft:air")
    )
    blocks = tag(9, "block_palette", b"\x0a" + integer(2) + palette)
    layers = b"\x09" + integer(2) + integers([0, 0, -1, 1]) + integers([second] * 4)
    body = tag(9, "block_indices", layers)
    body += tag(10, "palette", tag(10, "default", blocks + b"\0") + b"\0")
    root = tag(9, "size", integers([1, 1, 4]))
    root += tag(9, "structure_world_origin", integers([x, 12, -20]))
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

    def test_missing_part(self):
        self.ur.unlink()
        self.assertIn("Fehlende Lagen", self.convert().stderr)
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
