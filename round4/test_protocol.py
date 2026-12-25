import unittest
from collections import Counter

from forecast import forecast, STEPS
from plan import assignments


class Protocol(unittest.TestCase):
    def test_matrix(self):
        rows = list(assignments())
        self.assertEqual(Counter(r[1] for r in rows), dict(P1=27, P2=18, P3=8))
        self.assertEqual(len(set(r[0] for r in rows)), 53)
        self.assertEqual(sum(r[-1] for r in rows), 1736704)
        self.assertEqual(sum(r[-2] for r in rows), 655360)
        self.assertEqual({r[2] for r in rows}, {"015", "027", "054", "029", "055"})

    def test_forecast(self):
        b = list(STEPS[:10])
        y = [3*(.2 + .8/(1+t/80)) for t in b]
        f = forecast(b, y, 32768)
        self.assertEqual(f['targets'], [1024, 2048, 4096, 8192, 16384, 32768])
        self.assertAlmostEqual(f['best']['reciprocal']['pred'][-1], .2+.8/(1+32768/80), delta=.002)
        self.assertEqual(f['current'], f['best'])
        y[-1] = 4
        f = forecast(b, y, 32768)
        self.assertGreater(f['current']['carry']['pred'][0], 1)
        self.assertLess(f['best']['carry']['pred'][0], 1)
        self.assertTrue(forecast(b, [1]*10, 32768)['best']['reciprocal']['boundary'])
        for steps in [b[1:], b+[400], b+[200]]:
            with self.assertRaises(ValueError):
                forecast(steps, [1]*len(steps), 32768)


if __name__ == '__main__':
    unittest.main()
