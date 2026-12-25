import unittest
from collections import Counter

from forecast import forecast, STEPS
from plan import assignments


class Protocol(unittest.TestCase):
    def test_matrix(self):
        rows = list(assignments())
        self.assertEqual(Counter(r[1] for r in rows), dict(P1=27, P2=18, P3=8, P4=27, P5=81, P6=9))
        self.assertEqual(len(set(r[0] for r in rows)), 170)
        self.assertEqual(sum(r[-1] for r in rows), 5570560)
        self.assertEqual(sum(r[-2] for r in rows), 1613824)
        self.assertEqual(len({r[2] for r in rows}), 14)
        self.assertEqual({r[2] for r in rows[:53]}, {"015", "027", "054", "029", "055"})

    def test_stop(self):
        from stop import decide
        runs = list(assignments())
        normal = runs[0][0]
        sentinel = next(r[0] for r in runs if r[-2] == 32768)
        def check(t, uid=normal, rise=False):
            y = [1.]*(STEPS.index(t)+1)
            if rise:
                y[-5:] = [1.1]*5
            train = [2.-i/t for i in range(t)] if rise else [1.]*t
            return decide(uid, y, train)["reason"]
        self.assertEqual(check(8192), "continue")
        self.assertEqual(check(12288), "plateau")
        self.assertEqual(check(12288, rise=True), "rebound")
        self.assertEqual(check(12288, sentinel), "continue")
        self.assertEqual(check(32768, sentinel), "plateau")
        self.assertEqual(sum(r[-2]==32768 for r in runs), 9)

    def test_scores(self):
        import csv
        import hashlib
        from score import scores
        steps = list(STEPS[:7])
        raw = ("stream_id,step,loss\n" + "".join(f"a,{b},1\n" for b in steps)).encode()
        f = forecast(steps, [1]*len(steps), 32768)
        f.update(stream_id="a", prefix_sha256=hashlib.sha256(raw).hexdigest())
        rows = list(csv.DictReader(raw.decode().splitlines()+["a,100,0.8", "a,150,0.7", "a,200,0.9"]))
        out = list(scores(f, raw, rows))
        self.assertEqual(out[1]["status"], "observed_log_undefined")
        self.assertAlmostEqual(out[1]["absolute_pp"], 10)
        self.assertAlmostEqual(out[6]["absolute_pp"], 30)
        self.assertEqual(out[-1]["status"], "unreached")
        with self.assertRaises(ValueError):
            list(scores(f, raw, rows[:-2]+rows[-1:]))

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
