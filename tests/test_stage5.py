"""Replay the four verified statutes through the Stage 5 command."""

from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class Stage5CorpusRegression(unittest.TestCase):
    def test_stage5_reproduces_frozen_configuration_c(self) -> None:
        root = Path(__file__).resolve().parents[1]
        corpus = Path(os.environ.get("PKLR_CORPUS_ROOT", r"D:\Uplaw-Data"))
        frozen = root / "data/processed/prototype-c-v1"
        inventory = root / "data/processed/candidate-inventory-v1/checksums.jsonl"
        if not corpus.is_dir() or not frozen.is_dir() or not inventory.is_file():
            self.skipTest("Requires the local PDF corpus, frozen Configuration C export, and inventory")

        settings = json.loads((frozen / "processing_config.json").read_text(encoding="utf-8"))
        sources = [record for record in settings["sample"] if "development_document" in record]
        self.assertEqual({record["development_document"] for record in sources}, {581, 585, 586, 1487})
        document_ids = {record["document_id"] for record in sources}
        frozen_bytes = (frozen / "chunks.jsonl").read_bytes()
        self.assertEqual(
            sha256(frozen_bytes).hexdigest(),
            "e5cbaa3bd1d8db0d38f136c9322e883a5aecd9963f926243daaf6bdff93bdbab",
        )
        expected = [
            record for line in frozen_bytes.decode("utf-8").splitlines()
            if (record := json.loads(line))["document_id"] in document_ids
        ]
        self.assertEqual(len(expected), 168)

        with TemporaryDirectory(prefix="stage5-regression-") as temporary:
            stage = Path(temporary)
            sample = stage / "development-statutes.json"
            sample.write_text(json.dumps(sources), encoding="utf-8")
            output = stage / "stage5-regression"
            result = subprocess.run(
                [sys.executable, "-m", "src.legal_retrieval.stage5", "--corpus", str(corpus),
                 "--sample", str(sample), "--inventory", str(inventory), "--output", str(output)],
                cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            actual_settings = json.loads((output / "processing_config.json").read_text(encoding="utf-8"))
            self.assertEqual(actual_settings["settings"]["chunk_size"], 2000)
            self.assertEqual(actual_settings["settings"]["chunk_overlap"], 200)
            self.assertEqual(actual_settings["method_id"], settings["method_id"])
            actual = [
                json.loads(line)
                for line in (output / "chunks.jsonl").read_text(encoding="utf-8").splitlines()
            ]
            self.assertEqual(len(actual), len(expected))
            for generated, reference in zip(actual, expected, strict=True):
                with self.subTest(chunk_id=reference["chunk_id"]):
                    self.assertEqual(generated, reference)


if __name__ == "__main__":
    unittest.main()
