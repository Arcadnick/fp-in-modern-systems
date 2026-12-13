"""Сравнение версий на одном сеансе с записью в изолированную папку."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1]
BEFORE = HERE.parent / "02-seminar-stratified-design"
SESSION = """1
data/films.txt
3
4
5
2
6
1
2
7
8
9
1
Comedy
9
2
Serial
10
11
Анна
Adventure, Comedy
17
12
Анна
2
13
Анна
2
9
14
Анна
3
15
Анна
16
Анна
17
18
17
2
result.txt
0
"""


def run_session(folder):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "data").symlink_to(folder / "data", target_is_directory=True)
        result = subprocess.run(
            [sys.executable, "-c", f"import sys; sys.path.insert(0, {str(folder)!r}); "
             "from filmoteka.main import main; main()"],
            cwd=root, input=SESSION.encode(), capture_output=True, check=True, timeout=10,
        )
        if (root / "error_log.txt").exists():
            raise AssertionError((root / "error_log.txt").read_text())
        return result.stdout, (root / "result.txt").read_bytes()


class MenuTests(unittest.TestCase):
    def test_all_commands(self):
        actual = run_session(HERE)
        self.assertIn("Всего просмотров: 1".encode(), actual[0])
        self.assertIn("Рекомендации для Анна".encode(), actual[0])
        self.assertEqual(actual, run_session(BEFORE))
