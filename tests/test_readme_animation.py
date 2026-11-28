"""The README animation is generated, so the published file must match its generator.

A hand-edited SVG drifts from the scene it claims to show; a regenerated one
that nobody committed shows the old scene. Either way the front page would
describe a system that is not this one.
"""

import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.animacion_readme import SALIDA, dibujar


README = Path(__file__).resolve().parents[1] / "README.md"


class ReadmeAnimationTests(unittest.TestCase):
    def test_the_published_svg_matches_its_generator(self) -> None:
        self.assertEqual(
            SALIDA.read_text(encoding="utf-8"),
            dibujar(),
            "docs/media/arnes-en-accion.svg is stale: run python scripts/animacion_readme.py",
        )

    def test_the_svg_is_well_formed_and_runs_no_script(self) -> None:
        root = ET.fromstring(dibujar())
        tags = {element.tag.rsplit("}", 1)[-1] for element in root.iter()}
        self.assertNotIn("script", tags)
        self.assertNotIn("foreignObject", tags)

    def test_the_readme_shows_it(self) -> None:
        self.assertIn('src="docs/media/arnes-en-accion.svg"', README.read_text(encoding="utf-8"))

    def test_the_scene_names_only_published_tools_and_codes(self) -> None:
        from contratos.mcp import McpErrorCode

        svg = dibujar()
        for code in ("EMULATOR_BUSY", "INVALID_SELECTOR"):
            self.assertIn(code, {c.value for c in McpErrorCode})
            self.assertIn(code, svg)
        for tool in ("ui.get_tree", "ui.tap"):
            self.assertIn(tool, svg)


if __name__ == "__main__":
    unittest.main()
