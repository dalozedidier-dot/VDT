from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from sky import spatial


class SpatialTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name)/'sample.csv'
        self.rows = ['targetid,mean_fiber_ra,mean_fiber_dec,z'] + [
            f'{10**18+i},{10+i/100},1,{0.1+i/100}' for i in range(80)]

    def run_rows(self, rows):
        self.file.write_text('\n'.join(rows))
        return spatial('desi',self.file,B=99)

    def test_duplicates(self):
        data = self.run_rows(self.rows+self.rows[1:3])
        self.assertEqual(data['n'],80)
        self.assertEqual(data['rows'],82)
        self.assertEqual(data['global']['p'],.01)
        self.assertEqual(data['global']['bonferroni'],.08)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            self.run_rows(self.rows+['5,16,1,nan'])

    def test_order(self):
        a = self.run_rows(self.rows)
        b = self.run_rows(self.rows[:1]+self.rows[:0:-1])
        self.assertEqual(a['local'],b['local'])

    def test_axial(self):
        self.file.write_text('object_id,right_ascension,declination,position_angle,ellipticity\n'+
                             '\n'.join(f'{i},{i},2,{180*(i%2)},0.5' for i in range(40)))
        r = spatial('eu',self.file,B=19)
        self.assertAlmostEqual(r['observed'],1)
        self.assertEqual(r['global']['p'],1)
