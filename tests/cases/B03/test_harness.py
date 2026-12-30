"""Deterministic regression tests for the B03 harness logic (no compositor, no probe binary).

Run: python3 -I tests/cases/B03/test_harness.py
Fakes stand in for sway, grim, the virtual pointer and the probe log, so these test only how
run_b03.py judges evidence: stale configure lines and stale rects must not count, compositor and
client failures must be told apart, and a compositor scale other than the requested one must fail.
"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_b03 as R

R.SETTLE_S = 0.6           # fakes answer at once; keep the timeouts short

# Compatibility with the harness at PR #48's first head (fae9157), so the same tests can be run
# against it to show they fail there: it had settle(env, probe, w, h, timeout) and no resize_line.
def line(w, h):
    return 'B03 RESIZE w16=%d h16=%d' % (w * 16, h * 16)

def settle(env, probe, boundary, w, h):
    """(configured_line, failure_class) from either harness version."""
    import inspect
    if 'boundary' in inspect.signature(R.settle).parameters:
        rect, configured, cls = R.settle(env, probe, boundary, w, h)
        return configured, cls
    rect, m = R.settle(env, probe, w, h, timeout=R.SETTLE_S if hasattr(R, 'SETTLE_S') else 0.6)
    return m, (None if m and rect and rect['width'] == w and rect['height'] == h else 'unsettled')

class FakeProc:
    def poll(self):
        return None

class FakeProbe(R.Probe):
    def __init__(self, lines=None):
        self.buf = list(lines or [])
        self.pos = 0
        self.p = FakeProc()

    def lines(self):
        return list(self.buf)

class FakeVP:
    def __init__(self, env):
        self.env, self.at = env, None

    def move_to(self, x, y, ew, eh):
        self.at = (x, y)

    def click(self):
        r = self.env.rect
        x, y = self.at[0] - r['x'], self.at[1] - r['y']
        for ix, (cx, cy, cw, ch) in enumerate(R.cell_rects(r['width'], r['height'])):
            if cx <= x < cx + cw and cy <= y < cy + ch:
                self.env.probe.buf.append('B03 HIT ix=%d n=1' % ix)

class FakeEnv:
    """A compositor whose behaviour each test sets: apply_resize (compositor transaction),
    client_configures (client logs and draws the new size), scale_honoured."""
    def __init__(self, probe, rect=(50, 40, 640, 400), apply_resize=True, client_configures=True, scale_honoured=True):
        self.probe = probe
        self.rect = dict(x=rect[0], y=rect[1], width=rect[2], height=rect[3])
        self.drawn = dict(self.rect)
        self.apply_resize, self.client_configures, self.scale_honoured = apply_resize, client_configures, scale_honoured
        self.observed_scale = 1.0
        self.vp = FakeVP(self)
        self.drift_after = None   # set to n: after n rect reads, sway reports a narrower rect
        self.reads = 0

    def msg(self, *args):
        cmd = ' '.join(args)
        if 'resize set' in cmd and self.apply_resize:
            parts = cmd.split('resize set ')[1].split(',')[0].split()
            self.rect.update(width=int(parts[0]), height=int(parts[1]))
            if 'move position' in cmd:
                x, y = cmd.split('move position ')[1].split()[:2]
                self.rect.update(x=int(x), y=int(y))
            if self.client_configures:
                self.probe.buf.append(line(self.rect['width'], self.rect['height']))
                self.drawn = dict(self.rect)
        if cmd.startswith('output HEADLESS-1 scale') and self.scale_honoured:
            self.observed_scale = float(cmd.split()[-1])
        return ''

    def tree_rect(self):
        if self.drift_after is not None:
            self.reads += 1
            if self.reads > self.drift_after:
                return dict(self.rect, width=self.rect['width'] - 37)
        return dict(self.rect)

    def output(self):
        s = self.observed_scale
        return dict(scale=s, rect=dict(x=0, y=0, width=int(1600 / s), height=int(1000 / s)))

    def scale(self):
        return self.observed_scale

    def grab(self, name):
        """Synthetic composited frame: grey desktop, the client's last drawn size at the observed scale."""
        s, W, H = self.observed_scale, 1600, 1000
        img = bytearray(b'\x3f' * (W * H * 3))
        def fill(x0, y0, x1, y1, rgb):
            x0, y0, x1, y1 = (max(0, int(round(v * s))) for v in (x0, y0, x1, y1))
            row = bytes(rgb) * (min(x1, W) - x0)
            for y in range(y0, min(y1, H)):
                img[(y * W + x0) * 3:(y * W + x0) * 3 + len(row)] = row
        d = self.drawn
        fill(d['x'], d['y'], d['x'] + d['width'], d['y'] + d['height'], R.MAGENTA)
        for ix, (cx, cy, cw, ch) in enumerate(R.cell_rects(d['width'], d['height'])):
            fill(d['x'] + cx, d['y'] + cy, d['x'] + cx + cw, d['y'] + cy + ch, R.CELLS[ix])
        return W, H, bytes(img)

class Settle(unittest.TestCase):
    def test_stale_configure_line_is_not_evidence(self):
        # The probe already logged 777x555 before the command; the client ignores the new request.
        probe = FakeProbe([line(777, 555)])
        env = FakeEnv(probe, client_configures=False)
        boundary = probe.mark()
        env.msg('[app_id="x"] resize set 777 555, move position 50 40')
        configured, cls = settle(env, probe, boundary, 777, 555)
        self.assertIsNone(configured)
        self.assertEqual(cls, 'client_configure')

    def test_stale_rect_is_not_evidence(self):
        # Compositor ignores the request; its old rect must not be taken for the requested one.
        probe = FakeProbe()
        env = FakeEnv(probe, rect=(50, 40, 700, 450), apply_resize=False)
        boundary = probe.mark()
        env.msg('[app_id="x"] resize set 1083 681, move position 50 40')
        configured, cls = settle(env, probe, boundary, 1083, 681)
        self.assertIsNone(configured)
        self.assertEqual(cls, 'compositor_transaction')

    def test_fresh_configure_settles(self):
        probe = FakeProbe([line(700, 450)])
        env = FakeEnv(probe)
        boundary = probe.mark()
        env.msg('[app_id="x"] resize set 1000 700, move position 50 40')
        configured, cls = settle(env, probe, boundary, 1000, 700)
        self.assertIsNone(cls)
        self.assertEqual(configured.strip() if configured else configured, line(1000, 700))

    def test_rect_drift_after_configure_is_not_success(self):
        # sway reports the requested rect and the client configures, then the rect drifts.
        probe = FakeProbe()
        env = FakeEnv(probe)
        boundary = probe.mark()
        env.msg('[app_id="x"] resize set 1000 700, move position 50 40')
        env.drift_after, env.reads = 1, 0
        configured, cls = settle(env, probe, boundary, 1000, 700)
        self.assertEqual(cls, 'rect_drift')

class ResizeClasses(unittest.TestCase):
    def test_drift_before_capture_fails_the_step(self):
        probe = FakeProbe()
        env = FakeEnv(probe)
        env.drift_after, env.reads = 2, 0
        step = R.resize_step(env, probe, 1000, 700, 'drift')
        self.assertEqual(step['failure_class'], 'rect_drift')
        self.assertTrue(step['failures'])

    def test_present_failure_is_its_own_class(self):
        # Client logs the configure but keeps drawing the old size.
        probe = FakeProbe()
        env = FakeEnv(probe)
        env.drawn = dict(x=50, y=40, width=700, height=450)
        orig = env.msg
        def msg_no_draw(*args):
            drawn = dict(env.drawn)
            out = orig(*args)
            env.drawn = drawn
            return out
        env.msg = msg_no_draw
        step = R.resize_step(env, probe, 1000, 700, 'present-fail')
        self.assertEqual(step['failure_class'], 'client_present')
        self.assertTrue(step['failures'])

    def test_good_resize_passes(self):
        probe = FakeProbe()
        env = FakeEnv(probe)
        step = R.resize_step(env, probe, 1000, 700, 'good')
        self.assertIsNone(step['failure_class'])
        self.assertEqual(step['failures'], [])

class Scale(unittest.TestCase):
    def test_scale_mismatch_fails_b03_2(self):
        # Compositor keeps scale 1 whatever is requested; everything drawn and hit is consistent at 1.
        probe = FakeProbe()
        env = FakeEnv(probe, rect=(120, 90, 640, 400), scale_honoured=False)
        results = {}
        R.case_b03_2(env, probe, results)
        self.assertEqual(results['B03-2']['result'], 'fail')
        self.assertTrue(any('requested 2' in f for f in results['B03-2']['failures']))

    def test_honoured_scales_pass_b03_2(self):
        probe = FakeProbe()
        env = FakeEnv(probe, rect=(120, 90, 640, 400))
        results = {}
        R.case_b03_2(env, probe, results)
        self.assertEqual(results['B03-2']['result'], 'pass', results['B03-2']['failures'][:3])

class Memory(unittest.TestCase):
    def test_unreadable_pid_is_reported_incomplete(self):
        m = R.pss_tree(2 ** 22 + 12345)   # beyond pid_max default: never readable
        self.assertIsInstance(m, dict, 'pss_tree must report status, not a bare total')
        self.assertEqual(m['status'], 'incomplete')
        self.assertTrue(m['problems'])
        self.assertIsNone(m['pss_kib'], 'an incomplete sample must not report a total')

    def test_own_process_reads_complete(self):
        m = R.pss_tree(os.getpid())
        self.assertIsInstance(m, dict, 'pss_tree must report status, not a bare total')
        self.assertEqual(m['status'], 'complete', m['problems'])
        self.assertGreater(m['pss_kib'], 0)
        self.assertEqual(list(m['start_ticks']), [os.getpid()])

if __name__ == '__main__':
    unittest.main(verbosity=2)
