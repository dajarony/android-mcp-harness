"""The README title is drawn by a generator, so the published file must match it."""

import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.titulo_readme import FILAS, LETRAS, SALIDA, dibujar


README = Path(__file__).resolve().parents[1] / "README.md"


class ReadmeTitleTests(unittest.TestCase):
    def test_the_published_svg_matches_its_generator(self) -> None:
        self.assertEqual(
            SALIDA.read_text(encoding="utf-8"),
            dibujar(),
            "docs/media/titulo.svg is stale: run python scripts/titulo_readme.py",
        )

    def test_every_letter_of_the_title_is_drawn(self) -> None:
        for fila in FILAS:
            for palabra, _ in fila:
                for letra in palabra:
                    self.assertIn(letra, LETRAS)

    def test_it_is_well_formed_names_the_project_and_runs_no_script(self) -> None:
        root = ET.fromstring(dibujar())
        tags = {element.tag.rsplit("}", 1)[-1] for element in root.iter()}
        self.assertNotIn("script", tags)
        self.assertIn("ANDROID MCP HARNESS", dibujar())

    def test_the_readme_opens_with_it(self) -> None:
        self.assertIn('src="docs/media/titulo.svg"', README.read_text(encoding="utf-8")[:400])


if __name__ == "__main__":
    unittest.main()
