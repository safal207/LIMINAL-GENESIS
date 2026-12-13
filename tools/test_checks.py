"""Small regression checks for the contributor commands, using only the stdlib."""

import hashlib
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import tempfile
import unittest

import check

spec = spec_from_file_location(
    "lg_r001", check.ROOT / "research" / "LG-R001" / "reproduce.py"
)
note = module_from_spec(spec)
spec.loader.exec_module(note)


class CheckTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.manifest = self.root / "SHA256SUMS"
        self.csv = self.root / "runs.csv"
        self.csv.write_bytes(b"seed,value\r\n1,2\r\n")
        summary = self.root / "summary.json"
        summary.write_bytes(b"{}\n")
        self.manifest.write_text(
            "".join(
                f"{hashlib.sha256(p.read_bytes()).hexdigest()}  reproduced/{p.name}\n"
                for p in (self.csv, summary)
            )
        )
        self.reference = self.root / "reference.csv"
        self.reference.write_bytes(self.csv.read_bytes())

    def test_hash_mismatch(self):
        check.verify(self.root, self.manifest)
        self.csv.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "runs.csv"):
            check.verify(self.root, self.manifest)

    def test_incomplete_or_duplicate_manifest(self):
        lines = self.manifest.read_text().splitlines(keepends=True)
        for data in ("", lines[0], "".join(lines + lines)):
            with self.subTest(data=data):
                self.manifest.write_text(data)
                with self.assertRaises(ValueError):
                    check.verify(self.root, self.manifest)

    def test_rounding_tolerance(self):
        self.csv.write_bytes(b"seed,value\n1,2.00000000001\n")
        note.compare(self.csv, self.reference)

    def test_corrupt_table(self):
        for data in (
            "",
            "value,seed\n1,2",
            "seed,value\n1",
            "seed,value\n1,2\n1,2",
            "seed,value\n1,2.01",
            "seed,value\n1,nan",
            "seed,value\n1,bad",
        ):
            with self.subTest(data=data):
                self.csv.write_text(data)
                with self.assertRaises(ValueError):
                    note.compare(self.csv, self.reference)


if __name__ == "__main__":
    unittest.main()
