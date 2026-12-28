"""Developed by Anuz Yadav, https://www.instagram.com/anuzz_yadu"""

import hashlib
import io
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from mandala import Bits, fingerprint, main, mandala


def digest(text):
    return hashlib.sha256(text.encode()).digest()


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(args))
    return code, out.getvalue(), err.getvalue()


class MandalaTest(unittest.TestCase):
    def test_same_input_same_picture(self):
        self.assertEqual(mandala(digest("namaste")), mandala(digest("namaste")))

    def test_one_letter_changes_the_picture(self):
        pictures = {mandala(digest(f"file {n}")) for n in range(300)}
        self.assertEqual(len(pictures), 300)

    def test_every_picture_is_valid_and_inside_the_frame(self):
        for n in range(200):
            root = ET.fromstring(mandala(digest(str(n))))
            radii = [float(c.get("r")) for c in root.iter("{http://www.w3.org/2000/svg}circle")]
            self.assertAlmostEqual(max(radii), 470, places=0)
            self.assertGreater(min(radii), 0)

    def test_large_files_are_read_in_pieces(self):
        data = b"himal" * 700_000
        self.assertEqual(fingerprint(io.BytesIO(data)), hashlib.sha256(data).digest())

    def test_bits_come_out_in_order_and_never_run_dry(self):
        bits = Bits(bytes([0b10110001] + [0] * 31))
        self.assertEqual([bits.take(1), bits.take(3), bits.take(4)], [1, 3, 1])
        self.assertTrue(all(0 <= bits.take(7) < 128 for _ in range(500)))

    def test_command_line_saves_a_file(self):
        with tempfile.TemporaryDirectory() as folder:
            source, picture = Path(folder, "note.txt"), Path(folder, "note.svg")
            source.write_text("hello")
            code, out, _ = run(str(source), "-o", str(picture))
            self.assertEqual(code, 0)
            self.assertIn(hashlib.sha256(b"hello").hexdigest(), out)
            self.assertEqual(picture.read_text(), mandala(digest("hello")))

    def test_missing_file_is_explained(self):
        code, _, err = run("no-such-file")
        self.assertEqual(code, 1)
        self.assertIn("No such file", err)


if __name__ == "__main__":
    unittest.main()
