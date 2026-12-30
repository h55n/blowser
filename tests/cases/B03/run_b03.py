#!/usr/bin/env python3
"""B03 native surface runtime cases against a private Wayland compositor (sway, headless backend).

Usage: python3 -I run_b03.py PROBE_BINARY OUT_DIR

Starts a private sway (WLR_BACKENDS=headless, pixman renderer) in its own runtime directory, with
DISPLAY, WAYLAND_DISPLAY and SWAYSOCK of any host session removed; launches the probe built from
platform/surface/probe.blood; drives real xdg-shell resizes, output scale changes and pointer
presses through a persistent zwlr virtual pointer (vpointer.py); reads the composited output back
with grim. Writes results.json, the probe log and frame captures to OUT_DIR. Exit 0 only when every
case passes. Compositor, probe and pointer are closed and reaped on every exit path.

B03-1: each resize is judged only on evidence observed after the command was sent. Failure classes:
  compositor_transaction: sway never reports the requested rect;
  client_configure: sway reports it, but the probe logs no configure of that size after the command;
  client_present: configured, but the composited frame does not fill the rect with the layout for
  that size (magenta frame on all four edges, every cell centre its colour).
B03-2: after each output scale change the compositor must report exactly the requested scale, the
probe must log fresh input after the transition, and a press at a cell's logical point (centre and
3 pt inside each edge) must hit that cell while the composited pixel under it is that cell's colour.
The client's reported backing scale is recorded per step and is not an acceptance criterion.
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
SETTLE_S = 8.0
SCALE_EPS = 1e-6

def near(a, b, tol=TOL):
    return all(abs(x - y) <= tol for x, y in zip(a, b))

class Env:
    def __init__(self, out):
        self.out = out
        self.sway = None
        self.sway_log = None
        self.vp = None
        self.rt = tempfile.mkdtemp(prefix='b03-xdg-')
        try:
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
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                names = os.listdir(self.rt)
                socks = [p for p in names if p.startswith('sway-ipc.')]
                displays = sorted(p for p in names if p.startswith('wayland-') and not p.endswith('.lock'))
                if socks and displays:
                    break
                if self.sway.poll() is not None:
                    raise RuntimeError('sway exited with %s; see sway.log' % self.sway.returncode)
                time.sleep(0.1)
            else:
                raise RuntimeError('sway did not start within 10 s; see sway.log')
            self.env['SWAYSOCK'] = os.path.join(self.rt, socks[0])
            self.env['WAYLAND_DISPLAY'] = displays[0]
        except BaseException:
            self.close()
            raise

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
        """Close pointer, stop and wait for sway. Returns 'exited', 'terminated', 'killed' or 'not_reaped'."""
        state = 'exited'
        if self.vp:
            self.vp.close()
            self.vp = None
        if self.sway and self.sway.poll() is None:
            self.sway.send_signal(signal.SIGTERM)
            state = 'terminated'
            try:
                self.sway.wait(5)
            except subprocess.TimeoutExpired:
                self.sway.kill()
                state = 'killed'
                try:
                    self.sway.wait(5)
                except subprocess.TimeoutExpired:
                    state = 'not_reaped'
        if self.sway_log:
            self.sway_log.close()
            self.sway_log = None
        shutil.rmtree(self.rt, ignore_errors=True)
        return state

def read_ppm(path):
    with open(path, 'rb') as f:
        data = f.read()
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', data)
    if not m:
        raise RuntimeError('not a PPM: %s' % path)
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
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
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

    def close(self):
        """Kill if still running and wait. Returns 'exited', 'killed' or 'not_reaped'."""
        state = 'exited'
        if self.p.poll() is None:
            self.p.kill()
            state = 'killed'
        try:
            self.p.wait(5)
        except subprocess.TimeoutExpired:
            state = 'not_reaped'
        self.log.close()
        return state

def cell_rects(W, H):
    cw, ch = (W - 2 * FRAME) / COLS, (H - 2 * FRAME) / ROWS
    return [(FRAME + c * cw, FRAME + r * ch, cw, ch) for r in range(ROWS) for c in range(COLS)]

def same_size(rect, w, h):
    return bool(rect) and rect['width'] == w and rect['height'] == h

def resize_line(w, h):
    return 'B03 RESIZE w16=%d h16=%d' % (w * 16, h * 16)

def settle(env, probe, boundary, want_w, want_h, timeout=SETTLE_S):
    """Judge one resize from evidence after `boundary` (probe log length taken before the command).
    Returns (rect, configure_line_or_None, cls): cls is None, 'compositor_transaction',
    'client_configure' or 'rect_drift' (the rect left the requested size after the configure). Only a rect read after the command and equal to the requested size counts,
    and only a configure line logged after the boundary for exactly that size."""
    deadline = time.monotonic() + timeout
    rect = None
    while time.monotonic() < deadline:
        r = env.tree_rect()
        if r and r['width'] == want_w and r['height'] == want_h:
            rect = r
            break
        time.sleep(0.05)
    if rect is None:
        return env.tree_rect(), None, 'compositor_transaction'
    want = resize_line(want_w, want_h)
    while time.monotonic() < deadline:
        fresh = probe.lines()[boundary:]
        hit = [l for l in fresh if l.strip() == want]
        if hit:
            time.sleep(0.4)  # let one present at the configured size reach the compositor
            again = env.tree_rect()
            if not same_size(again, want_w, want_h):
                return again, hit[-1], 'rect_drift'
            return again, hit[-1], None
        time.sleep(0.05)
    return rect, None, 'client_configure'

def check_frame(img, rect, s, tag):
    """Edge and cell checks of one capture. rect is in logical points, img in physical pixels."""
    fails = []
    X, Y, W, H = rect['x'], rect['y'], rect['width'], rect['height']
    inset = 1.5 / s  # the first physical pixel row/column inside the window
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

def resize_step(env, probe, w, h, name, burst=None):
    """Send one resize (or a burst ending at w x h), then judge it. Returns a step record."""
    boundary = probe.mark()
    for bw, bh in (burst or []) + [(w, h)]:
        env.msg('[app_id="%s"] resize set %d %d, move position 50 40' % (APP_ID, bw, bh))
    rect, configured, cls = settle(env, probe, boundary, w, h)
    img = env.grab(name)
    if not cls:
        at_capture = env.tree_rect()
        if not same_size(at_capture, w, h) or at_capture != rect:
            cls, rect = 'rect_drift', at_capture
    f = []
    if cls:
        f.append('%s: %s at %dx%d (compositor rect %s, last configure %s)' % (name, cls, w, h, rect, last_resize(probe)))
    else:
        fr = check_frame(img, rect, env.scale(), name)
        if fr:
            cls = 'client_present'
            f += fr
    return dict(size=[w, h], burst=len(burst or []), rect=rect, configure=configured,
                last_configure=last_resize(probe), failure_class=cls, failures=f)

def last_resize(probe):
    rs = [l for l in probe.lines() if 'B03 RESIZE' in l]
    return rs[-1] if rs else None

def case_b03_1(env, probe, results):
    steps = []
    for n, (w, h) in enumerate([(700, 450), (1000, 700), (480, 320), (1200, 780), (481, 333), (777, 555)]):
        steps.append(resize_step(env, probe, w, h, 'b03-1-%02d-%dx%d' % (n, w, h)))
    # Rapid drag: from 700x450, 12 resizes with no wait, then judge the final size.
    # Repeated RAPID_RUNS times because one burst can pass by chance. No retries: every run counts.
    burst = [(500 + 53 * k, 340 + 31 * k) for k in range(11)]
    for it in range(RAPID_RUNS):
        steps.append(resize_step(env, probe, 700, 450, 'b03-1-rapid-%d-start' % it))
        s = resize_step(env, probe, 500 + 53 * 11, 340 + 31 * 11, 'b03-1-rapid-%d' % it, burst=burst)
        s['rapid'] = it
        steps.append(s)
    fails = [f for s in steps for f in s['failures']]
    classes = {}
    for s in steps:
        if s['failure_class']:
            classes[s['failure_class']] = classes.get(s['failure_class'], 0) + 1
    results['B03-1'] = dict(result='pass' if not fails else 'fail', failure_classes=classes, steps=steps, failures=fails)

def scale_mismatch(requested, observed):
    """None when the compositor reports exactly the requested output scale, else a message."""
    if observed is None or abs(float(observed) - float(requested)) > SCALE_EPS:
        return 'compositor scale %s, requested %s' % (observed, requested)
    return None

def case_b03_2(env, probe, results):
    steps = []
    b = probe.mark()
    env.msg('[app_id="%s"] resize set 640 400, move position 120 90' % APP_ID)
    rect0, configured0, cls0 = settle(env, probe, b, 640, 400)
    if cls0:
        results['B03-2'] = dict(result='fail', steps=[], setup=dict(rect=rect0, failure_class=cls0),
                                failures=['B03-2 setup: 640x400 did not settle (%s, rect %s)' % (cls0, rect0)])
        return
    for s in (1, 2, 1.5, 1.25, 1):
        boundary = probe.mark()
        env.msg('output HEADLESS-1 scale %s' % s)
        time.sleep(0.8)
        observed = env.scale()
        f = []
        mm = scale_mismatch(s, observed)
        if mm:
            f.append('scale %s: %s' % (s, mm))
        rect = env.tree_rect()
        out_rect = env.output()['rect']
        img = env.grab('b03-2-scale-%s' % str(s).replace('.', '_'))
        if env.tree_rect() != rect or not same_size(rect, 640, 400):
            f.append('scale %s: window rect %s changed or is not 640x400 at capture' % (s, rect))
        presses = []
        if not mm:
            f += check_frame(img, rect, observed, 'scale %s' % s)
            X, Y, W, H = rect['x'], rect['y'], rect['width'], rect['height']
            for ix, (cx, cy, cw, ch) in enumerate(cell_rects(W, H)):
                for label, lx, ly in (('centre', cx + cw / 2, cy + ch / 2), ('left', cx + 3, cy + ch / 2),
                                      ('right', cx + cw - 3, cy + ch / 2), ('top', cx + cw / 2, cy + 3),
                                      ('bottom', cx + cw / 2, cy + ch - 3)):
                    gx, gy = round(X + lx), round(Y + ly)
                    drawn = px(img, (gx + 0.5) * observed, (gy + 0.5) * observed)
                    probe.mark()
                    env.vp.move_to(gx, gy, out_rect['width'], out_rect['height'])
                    env.vp.click()
                    m = probe.wait_for(r'B03 HIT ix=(\d+)', timeout=2.0)
                    hit = int(m.group(1)) if m else None
                    ok = hit == ix and drawn is not None and near(drawn, CELLS[ix])
                    presses.append(dict(cell=ix, at=label, global_pt=[gx, gy], hit=hit, drawn=drawn, ok=ok))
                    if not ok:
                        f.append('scale %s cell %d %s at %d,%d pt: hit %s drawn %s' % (s, ix, label, gx, gy, hit, drawn))
        after = probe.lines()[boundary:]
        fresh_input = any('B03 HIT' in l for l in after)
        if not mm and not fresh_input:
            f.append('scale %s: no input logged after the transition' % s)
        client_scale = [l for l in after if l.startswith('B03 SCALE')]
        steps.append(dict(requested_scale=s, output_scale=observed, output_logical=out_rect, rect=rect,
                          client_scale_lines=client_scale, fresh_input=fresh_input, presses=presses, failures=f))
    fails = [x for st in steps for x in st['failures']]
    results['B03-2'] = dict(result='pass' if not fails else 'fail', steps=steps, failures=fails)

MAX_PIDS = 64

def proc_start(pid):
    """Start time (clock ticks since boot) of pid, from /proc/PID/stat; identifies one process."""
    with open('/proc/%d/stat' % pid) as f:
        data = f.read()
    return int(data[data.rindex(')') + 2:].split()[19])

def descendants(pid):
    """pid and its descendants via /proc/PID/task/*/children only (no system-wide enumeration),
    at most MAX_PIDS, each visited once. Returns ([(pid, start_ticks)], problems)."""
    out, pending, seen, problems = [], [pid], set(), []
    while pending:
        p = pending.pop()
        if p in seen:
            continue
        if len(seen) >= MAX_PIDS:
            problems.append('more than %d processes; stopped walking' % MAX_PIDS)
            break
        seen.add(p)
        try:
            out.append((p, proc_start(p)))
            tasks = os.listdir('/proc/%d/task' % p)
        except (OSError, ValueError, IndexError) as e:
            problems.append('pid %d: %s' % (p, e))
            continue
        for t in tasks:
            try:
                with open('/proc/%d/task/%s/children' % (p, t)) as f:
                    pending += [int(x) for x in f.read().split()]
            except OSError as e:
                problems.append('pid %d task %s children: %s' % (p, t, e))
    return out, problems

def pss_tree(pid):
    """Provisional Linux PSS of the probe tree. pss_kib is None unless every process was read and
    is still the same process (same start time) after its sample. B05 owns real measurement."""
    procs, problems = descendants(pid)
    total, samples = 0, {}
    for p, start in procs:
        try:
            with open('/proc/%d/smaps_rollup' % p) as f:
                kb = [int(l.split()[1]) for l in f if l.startswith('Pss:')]
            if len(kb) != 1:
                raise OSError('no single Pss line')
            if proc_start(p) != start:
                raise OSError('pid reused during sampling')
            samples[p] = kb[0]
            total += kb[0]
        except (OSError, ValueError, IndexError) as e:
            problems.append('pid %d smaps_rollup: %s' % (p, e))
    complete = not problems and bool(procs)
    return dict(status='complete' if complete else 'incomplete', pids=[p for p, _ in procs],
                start_ticks={p: t for p, t in procs}, pss_kib=total if complete else None,
                partial_kib=None if complete else total, per_pid_kib=samples, problems=problems,
                note='provisional; B05 owns the measurement contract; with llvmpipe, GPU memory is process memory')

def main():
    binary, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    results = dict(device='cloud container, Ubuntu 24.04 x86_64, sway 1.9 headless (pixman), Vulkan llvmpipe')
    env = probe = None
    code = 1
    try:
        env = Env(out)
        env.vp = VirtualPointer(env.rt, env.env['WAYLAND_DISPLAY'])
        probe = Probe(env, binary, out)
        if not probe.wait_for(r'B03 OPEN ok', timeout=15):
            results['open'] = dict(result='fail', log=probe.lines())
            return 1
        time.sleep(1.0)
        rect = env.tree_rect()
        results['open'] = dict(result='pass' if rect and rect['width'] > 0 else 'fail', rect=rect,
                               note='real xdg_shell toplevel mapped by the private sway')
        t_open = time.monotonic()
        case_b03_1(env, probe, results)
        save(out, results)
        case_b03_2(env, probe, results)
        save(out, results)
        while time.monotonic() - t_open < 60:
            time.sleep(1)
        results['memory'] = dict(pss_tree(probe.p.pid), seconds_after_open=round(time.monotonic() - t_open, 1))
        probe.mark()
        env.msg('[app_id="%s"] kill' % APP_ID)
        closed = probe.wait_for(r'B03 CLOSED', timeout=10)
        try:
            rc = probe.p.wait(10)
        except subprocess.TimeoutExpired:
            rc = None
        results['close'] = dict(result='pass' if closed and rc == 0 else 'fail', exit=rc,
                                reaped=rc is not None, log=closed and closed.group(0))
        ok = all(results[k]['result'] == 'pass' for k in ('open', 'B03-1', 'B03-2', 'close'))
        code = 0 if ok else 1
        return code
    except Exception as e:
        results['error'] = '%s: %s' % (type(e).__name__, e)
        return 1
    finally:
        reaped = {}
        if probe:
            reaped['probe'] = probe.close()
        if env:
            reaped['sway'] = env.close()
        results['teardown'] = reaped
        if 'not_reaped' in reaped.values():
            results['teardown_error'] = 'a child process was not reaped'
            code = 1
        finish(out, results)
        if code:
            sys.exit(code)

def save(out, results):
    with open(os.path.join(out, 'results.json'), 'w') as f:
        json.dump(results, f, indent=1, default=str)

def finish(out, results):
    save(out, results)
    summary = {k: v.get('result') for k, v in results.items() if isinstance(v, dict) and 'result' in v}
    print(json.dumps(dict(summary=summary, error=results.get('error'),
                          failure_classes=results.get('B03-1', {}).get('failure_classes'),
                          memory={k: results.get('memory', {}).get(k) for k in ('status', 'pss_kib', 'problems')}), indent=1))

if __name__ == '__main__':
    sys.exit(main())
