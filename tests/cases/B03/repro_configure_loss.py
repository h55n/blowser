#!/usr/bin/env python3
"""Minimal reproducer for the B03-1 rapid-resize failure (diagnostic, not an acceptance case).

Usage: python3 -I repro_configure_loss.py PROBE_BINARY OUT_DIR [RUNS]

In the same private headless sway as run_b03.py, RUNS times: resize the probe window to 700x450 and
wait until it is configured; then send 12 `resize set` commands with no wait between them, ending at
1083x681. Wait SETTLE_S for the compositor rect and a probe configure of exactly 1083x681; if the
configure is missing, keep watching up to LATE_S more to tell a late configure from a lost one.
Writes repro.json. Exit 0 always: this only records what happens.
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_b03 as R

LATE_S = 20.0

def main():
    binary, out = sys.argv[1], sys.argv[2]
    runs = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    os.makedirs(out, exist_ok=True)
    report = dict(runs=[], burst=[[500 + 53 * k, 340 + 31 * k] for k in range(12)])
    env = probe = None
    try:
        env = R.Env(out)
        env.vp = R.VirtualPointer(env.rt, env.env['WAYLAND_DISPLAY'])
        probe = R.Probe(env, binary, out)
        if not probe.wait_for(r'B03 OPEN ok', timeout=15):
            report['error'] = 'probe did not open'
            return
        time.sleep(1.0)
        for it in range(runs):
            start = R.resize_step(env, probe, 700, 450, 'repro-%d-start' % it)
            boundary = probe.mark()
            t0 = time.monotonic()
            for w, h in report['burst']:
                env.msg('[app_id="%s"] resize set %d %d, move position 50 40' % (R.APP_ID, w, h))
            rect, configured, cls = R.settle(env, probe, boundary, 1083, 681)
            late = None
            if cls == 'client_configure':
                want = R.resize_line(1083, 681)
                deadline = time.monotonic() + LATE_S
                while time.monotonic() < deadline and late is None:
                    if any(l.strip() == want for l in probe.lines()[boundary:]):
                        late = round(time.monotonic() - t0, 2)
                    time.sleep(0.1)
            configures = [l for l in probe.lines()[boundary:] if 'B03 RESIZE' in l]
            run = dict(run=it, start_class=start['failure_class'], compositor_rect=rect, failure_class=cls,
                       configures_after_burst=configures, final_configure_late_s=late)
            report['runs'].append(run)
            print(json.dumps(run), flush=True)
    finally:
        teardown = {}
        if probe:
            teardown['probe'] = probe.close()
        if env:
            teardown['sway'] = env.close()
        report['teardown'] = teardown
        classes = {}
        for r in report['runs']:
            classes[str(r['failure_class'])] = classes.get(str(r['failure_class']), 0) + 1
        report['classes'] = classes
        with open(os.path.join(out, 'repro.json'), 'w') as f:
            json.dump(report, f, indent=1, default=str)
        print(json.dumps(dict(classes=classes, teardown=teardown)))

if __name__ == '__main__':
    main()
