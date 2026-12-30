#!/usr/bin/env python3
"""B03 native surface runtime cases against a real Wayland compositor (sway, headless backend).

Usage: python3 -I run_b03.py PROBE_BINARY OUT_DIR

Starts a private sway (WLR_BACKENDS=headless, pixman renderer), launches the probe built from
platform/surface/probe.blood, drives real xdg-shell resizes, output scale changes and pointer
presses through a persistent zwlr virtual pointer (vpointer.py), and reads the composited output back with grim. Writes results.json,
the probe log and frame captures to OUT_DIR. Exit 0 only when every case passes.

B03-1: after each resize the presented frame must fill the window rect exactly: the magenta frame
on all four edges, every cell centre the colour that the current size lays out there.
B03-2: after each output scale change, a press at a cell's logical point (centre and 3 pt inside
each edge) must hit that cell, and the composited pixel under that point must be that cell's colour.
"""
import json, os, re, shutil, signal, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vpointer import VirtualPointer

APP_ID = 'blowser-b03-surface-probe'
COLS, ROWS, FRAME = 4, 3, 4.0
MAGENTA = (255, 0, 255)
CELLS = [(230, 25, 75), (60, 180, 75), (255, 225, 25), (0, 130, 200), (245, 130, 48), (70, 240, 240),
         (128, 0, 0), (210, 245, 60), (0, 128, 128), (170, 110, 40), (0, 0, 128), (128, 128, 128)]
TOL = 8
RAPID_RUNS = 5

def near(a, b, tol=TOL):
    return all(abs(x - y) <= tol for x, y in zip(a, b))

class Env:
    def __init__(self, out):
        self.out = out
        self.rt = tempfile.mkdtemp(prefix='b03-xdg-')
        os.chmod(self.rt, 0o700)
        cfg = os.path.join(self.rt, 'sway.cfg')
        with open(cfg, 'w') as f:
            f.write('output HEADLESS-1 resolution 1600x1000 scale 1\ndefault_border none\n'
                    'focus_follows_mouse no\nfor_window [app_id="%s"] floating enable\n' % APP_ID)
        self.env = {k: v for k, v in os.environ.items() if k not in ('DISPLAY', 'WAYLAND_DISPLAY', 'SWAYSOCK')}
        self.env.update(XDG_RUNTIME_DIR=self.rt, WLR_BACKENDS='headless', WLR_LIBINPUT_NO_DEVICES='1',
                        WLR_RENDERER='pixman')
        self.sway_log = open(os.path.join(out, 'sway.log'), 'w')
        self.sway = subprocess.Popen(['sway', '-c', cfg], env=self.env, stdout=self.sway_log, stderr=subprocess.STDOUT)
        deadline = time.time() + 10
        while time.time() < deadline:
            socks = [p for p in os.listdir(self.rt) if p.startswith('sway-ipc.')]
            if socks and any(p.startswith('wayland-') and not p.endswith('.lock') for p in os.listdir(self.rt)):
                break
            time.sleep(0.1)
        else:
            raise SystemExit('sway did not start; see sway.log')
        self.env['SWAYSOCK'] = os.path.join(self.rt, socks[0])
        self.env['WAYLAND_DISPLAY'] = sorted(p for p in os.listdir(self.rt) if p.startswith('wayland-') and not p.endswith('.lock'))[0]

    def msg(self, *args):
        r = subprocess.run(['swaymsg', *args], env=self.env, capture_output=True, text=True, timeout=10)
        if r.returncode != 0:
            raise RuntimeError('swaymsg %s failed: %s %s' % (args, r.stdout, r.stderr))
        return r.stdout

    def tree_rect(self):
        def walk(n):
            if n.get('app_id') == APP_ID:
                return n
            for c in n.get('nodes', []) + n.get('floating_nodes', []):
                f = walk(c)
                if f:
                    return f
        n = walk(json.loads(self.msg('-t', 'get_tree')))
        return n and n['rect']

    def output(self):
        return [o for o in json.loads(self.msg('-t', 'get_outputs')) if o['name'] == 'HEADLESS-1'][0]

    def scale(self):
        return self.output()['scale']

    def grab(self, name):
        path = os.path.join(self.out, name + '.ppm')
        subprocess.run(['grim', '-t', 'ppm', path], env=self.env, check=True, timeout=10)
        return read_ppm(path)

    def close(self):
        self.sway.send_signal(signal.SIGTERM)
        try:
            self.sway.wait(5)
        except subprocess.TimeoutExpired:
            self.sway.kill()
        self.sway_log.close()
        shutil.rmtree(self.rt, ignore_errors=True)

def read_ppm(path):
    with open(path, 'rb') as f:
        data = f.read()
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', data)
    w, h = int(m.group(1)), int(m.group(2))
    return w, h, data[m.end():]

def px(img, x, y):
    w, h, d = img
    x, y = int(x), int(y)
    if not (0 <= x < w and 0 <= y < h):
        return None
    i = (y * w + x) * 3
    return tuple(d[i:i + 3])

class Probe:
    def __init__(self, env, binary, out):
        self.logpath = os.path.join(out, 'probe.log')
        self.log = open(self.logpath, 'w')
        self.p = subprocess.Popen([binary], env=env.env, stdout=self.log, stderr=subprocess.STDOUT)
        self.pos = 0

    def lines(self):
        self.log.flush()
        with open(self.logpath) as f:
            return f.read().splitlines()

    def wait_for(self, pattern, timeout=8.0, after=None):
        start = self.pos if after is None else after
        deadline = time.time() + timeout
        while time.time() < deadline:
            ls = self.lines()
            for i in range(start, len(ls)):
                m = re.search(pattern, ls[i])
                if m:
                    self.pos = i + 1
                    return m
            if self.p.poll() is not None:
                return None
            time.sleep(0.05)
        return None

    def mark(self):
        self.pos = len(self.lines())
        return self.pos

def last_resize(probe):
    rs = [l for l in probe.lines() if 'B03 RESIZE' in l]
    return rs[-1] if rs else None

def cell_rects(W, H):
    cw, ch = (W - 2 * FRAME) / COLS, (H - 2 * FRAME) / ROWS
    return [(FRAME + c * cw, FRAME + r * ch, cw, ch) for r in range(ROWS) for c in range(COLS)]

def settle(env, probe, want_w, want_h, timeout=8.0):
    """Wait until sway reports the rect and the probe has logged a matching resize."""
    deadline = time.time() + timeout
    rect = None
    while time.time() < deadline:
        rect = env.tree_rect()
        if rect and rect['width'] == want_w and rect['height'] == want_h:
            break
        time.sleep(0.05)
    m = None
    while time.time() < deadline:
        ls = probe.lines()
        rs = [l for l in ls if 'B03 RESIZE' in l]
        if rs and rs[-1].endswith('w16=%d h16=%d' % (want_w * 16, want_h * 16)):
            m = rs[-1]
            break
        time.sleep(0.05)
    time.sleep(0.4)  # one more present at the settled size
    return rect, m

def check_frame(img, rect, s, tag):
    """Edge and cell checks of one capture. rect is in logical points, img in physical pixels."""
    fails = []
    X, Y, W, H = rect['x'], rect['y'], rect['width'], rect['height']
    inset = 1.0 / s + 0.5 / s  # sample the first physical pixel row/column inside the window
    for frac in (0.02, 0.25, 0.5, 0.75, 0.98):
        for name, lx, ly in (('top', X + W * frac, Y + inset), ('bottom', X + W * frac, Y + H - inset),
                             ('left', X + inset, Y + H * frac), ('right', X + W - inset, Y + H * frac)):
            got = px(img, lx * s, ly * s)
            if got is None or not near(got, MAGENTA):
                fails.append('%s %s edge at %.1f,%.1f pt got %s' % (tag, name, lx, ly, got))
    for ix, (cx, cy, cw, ch) in enumerate(cell_rects(W, H)):
        got = px(img, (X + cx + cw / 2) * s, (Y + cy + ch / 2) * s)
        if got is None or not near(got, CELLS[ix]):
            fails.append('%s cell %d centre got %s want %s' % (tag, ix, got, CELLS[ix]))
    return fails

def case_b03_1(env, probe, results):
    sizes = [(700, 450), (1000, 700), (480, 320), (1200, 780), (481, 333), (777, 555)]
    steps, fails = [], []
    for n, (w, h) in enumerate(sizes):
        env.msg('[app_id="%s"] resize set %d %d, move position 50 40' % (APP_ID, w, h))
        rect, logged = settle(env, probe, w, h)
        img = env.grab('b03-1-%02d-%dx%d' % (n, w, h))
        f = [] if rect and logged else ['%dx%d did not settle: rect=%s log=%s' % (w, h, rect, logged)]
        if rect:
            f += check_frame(img, rect, env.scale(), '%dx%d' % (w, h))
        steps.append(dict(size=[w, h], rect=rect, probe_resize=logged, failures=f))
        fails += f
    # Rapid drag: from 700x450, 12 resizes with no wait, then check the settled final frame.
    # Repeated RAPID_RUNS times because one burst can pass by chance. No retries: every run counts.
    for it in range(RAPID_RUNS):
        env.msg('[app_id="%s"] resize set 700 450, move position 50 40' % APP_ID)
        settle(env, probe, 700, 450)
        for k in range(12):
            env.msg('[app_id="%s"] resize set %d %d, move position 50 40' % (APP_ID, 500 + 53 * k, 340 + 31 * k))
        w, h = 500 + 53 * 11, 340 + 31 * 11
        rect, logged = settle(env, probe, w, h)
        img = env.grab('b03-1-rapid-%d' % it)
        f = [] if rect and logged else ['rapid %d did not settle at %dx%d: compositor rect %s, last probe resize %s'
                                        % (it, w, h, rect, last_resize(probe))]
        if rect:
            f += check_frame(img, rect, env.scale(), 'rapid %d' % it)
        steps.append(dict(size=[w, h], rapid=it, rect=rect, probe_resize=logged, last_probe_resize=last_resize(probe), failures=f))
        fails += f
    results['B03-1'] = dict(result='pass' if not fails else 'fail', steps=steps, failures=fails)

def case_b03_2(env, probe, results):
    env.msg('[app_id="%s"] resize set 640 400, move position 120 90' % APP_ID)
    settle(env, probe, 640, 400)
    steps, fails = [], []
    for s in (1, 2, 1.5, 1.25, 1):
        env.msg('output HEADLESS-1 scale %s' % s)
        time.sleep(0.8)
        rect = env.tree_rect()
        out_rect = env.output()['rect']
        actual = env.scale()
        img = env.grab('b03-2-scale-%s' % str(s).replace('.', '_'))
        f = check_frame(img, rect, actual, 'scale %s' % s)
        X, Y, W, H = rect['x'], rect['y'], rect['width'], rect['height']
        presses = []
        for ix, (cx, cy, cw, ch) in enumerate(cell_rects(W, H)):
            for label, lx, ly in (('centre', cx + cw / 2, cy + ch / 2), ('left', cx + 3, cy + ch / 2),
                                  ('right', cx + cw - 3, cy + ch / 2), ('top', cx + cw / 2, cy + 3),
                                  ('bottom', cx + cw / 2, cy + ch - 3)):
                gx, gy = round(X + lx), round(Y + ly)
                drawn = px(img, (gx + 0.5) * actual, (gy + 0.5) * actual)
                probe.mark()
                env.vp.move_to(gx, gy, out_rect['width'], out_rect['height'])
                env.vp.click()
                m = probe.wait_for(r'B03 HIT ix=(\d+)', timeout=2.0)
                hit = int(m.group(1)) if m else None
                ok = hit == ix and drawn is not None and near(drawn, CELLS[ix])
                presses.append(dict(cell=ix, at=label, global_pt=[gx, gy], hit=hit, drawn=drawn, ok=ok))
                if not ok:
                    f.append('scale %s cell %d %s at %d,%d pt: hit %s drawn %s' % (s, ix, label, gx, gy, hit, drawn))
        steps.append(dict(requested_scale=s, output_scale=actual, output_logical=out_rect, rect=rect, presses=presses, failures=f))
        fails += f
    results['B03-2'] = dict(result='pass' if not fails else 'fail', steps=steps, failures=fails)

def pss_tree(pid):
    kids, total = [pid], 0
    try:
        out = subprocess.run(['ps', '-o', 'pid=', '--ppid', str(pid)], capture_output=True, text=True).stdout
        kids += [int(x) for x in out.split()]
    except Exception:
        pass
    for p in kids:
        try:
            with open('/proc/%d/smaps_rollup' % p) as f:
                for l in f:
                    if l.startswith('Pss:'):
                        total += int(l.split()[1])
        except OSError:
            pass
    return kids, total

def main():
    binary, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    results = dict(device='cloud container, Ubuntu 24.04 x86_64, sway 1.9 headless (pixman), Vulkan llvmpipe')
    env = Env(out)
    probe = None
    try:
        env.vp = VirtualPointer(env.rt, env.env['WAYLAND_DISPLAY'])
        probe = Probe(env, binary, out)
        if not probe.wait_for(r'B03 OPEN ok', timeout=15):
            results['open'] = dict(result='fail', log=probe.lines())
            return finish(out, results, 1)
        time.sleep(1.0)
        rect = env.tree_rect()
        results['open'] = dict(result='pass' if rect and rect['width'] > 0 else 'fail', rect=rect,
                               note='real xdg_shell toplevel mapped by sway')
        t_open = time.time()
        case_b03_1(env, probe, results)
        save(out, results)
        case_b03_2(env, probe, results)
        save(out, results)
        while time.time() - t_open < 60:
            time.sleep(1)
        kids, kb = pss_tree(probe.p.pid)
        results['memory'] = dict(pids=kids, pss_kib=kb, seconds_after_open=round(time.time() - t_open, 1),
                                 note='Linux PSS of the probe process tree after the resize and scale cases')
        probe.mark()
        env.msg('[app_id="%s"] kill' % APP_ID)
        closed = probe.wait_for(r'B03 CLOSED', timeout=10)
        try:
            rc = probe.p.wait(10)
        except subprocess.TimeoutExpired:
            rc = None
        results['close'] = dict(result='pass' if closed and rc == 0 else 'fail', exit=rc, log=closed and closed.group(0))
        ok = all(results[k]['result'] == 'pass' for k in ('open', 'B03-1', 'B03-2', 'close'))
        return finish(out, results, 0 if ok else 1)
    finally:
        if getattr(env, 'vp', None):
            env.vp.close()
        if probe and probe.p.poll() is None:
            probe.p.kill()
        env.close()

def save(out, results):
    with open(os.path.join(out, 'results.json'), 'w') as f:
        json.dump(results, f, indent=1, default=str)

def finish(out, results, code):
    save(out, results)
    summary = {k: v.get('result') for k, v in results.items() if isinstance(v, dict) and 'result' in v}
    print(json.dumps(dict(summary=summary, memory=results.get('memory')), indent=1))
    return code

if __name__ == '__main__':
    sys.exit(main())
