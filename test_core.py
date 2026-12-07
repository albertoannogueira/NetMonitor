import unittest, tempfile, csv
from pathlib import Path
from core import demo, filtered, stats, export
class TestCore(unittest.TestCase):
    def test_demo(self):
        rows=[demo(i) for i in range(30)]; counts,total=stats(rows)
        self.assertEqual(dict(counts),{'TCP':10,'UDP':10,'ICMP':10}); self.assertEqual(total,2640)
    def test_filter(self): self.assertEqual(len(filtered([demo(i) for i in range(30)],'UDP')),10)
    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.csv'; export(p,[demo(0)])
            with p.open(encoding='utf-8-sig') as f: self.assertEqual(len(list(csv.reader(f,delimiter=';'))),2)
if __name__=='__main__': unittest.main()
