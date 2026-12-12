#!/usr/bin/env python3
"""Live per-stage progress bars for a build_ipa_from_nsp.py log (lines mode).

usage: python3 rer-progress.py [LOG]   (default: RER-survey-mac.log beside this file)
Reads the log every second and redraws one bar per stage. Ctrl-C to quit.
"""
import os, re, sys, time

LOG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'RER-survey-mac.log')
TS = r'\[(\d\d:\d\d:\d\d)\] '
DONE = re.compile(TS + r'✓ \[(\d+)/(\d+)\] (.+?) \((\d+:\d\d(?::\d\d)?)\)(?::\s*(.*))?$')
RUN = re.compile(TS + r'\[(\d+)/(\d+)\] (.+?)(?: · (.*?))?(?: …)?$')
PCT = re.compile(r'(\d+)%')
CNT = re.compile(r'([\d,]+)/([\d,]+)\s*([A-Za-z ]*)')
W = 34

def parse(lines):
    stages, order, other, phase = {}, [], [], 0
    for ln in lines:
        ln = ln.rstrip('\r\n')
        m = DONE.match(ln)
        if m:
            k = (phase, m[4])
            if k not in stages: order.append(k); stages[k] = {}
            stages[k].update(state='done', kn=f'{m[2]}/{m[3]}', time=m[5], note=(m[6] or '')[:60], pct=100)
            continue
        m = RUN.match(ln)
        if m:
            name, step = m[4], m[5] or ''
            if m[2] == '1' and not any(s.get('state') == 'run' for s in stages.values()) and order and \
               stages[order[-1]].get('state') == 'done' and order[-1][1] != name and \
               any(k[1] == name for k in order):
                phase += 1   # a new phase restarted the numbering with a stage name seen before
            k = (phase, name)
            if k not in stages: order.append(k); stages[k] = {'state': 'run', 'pct': None}
            s = stages[k]
            if s.get('state') == 'done': continue
            s.update(kn=f'{m[2]}/{m[3]}', start=s.get('start', m[1]))
            step_name, _, tail = step.partition(': ')
            s['step'] = step_name.strip(' …')
            p = PCT.search(tail); c = CNT.search(tail)
            if p: s['pct'] = int(p[1])
            elif c and int(c[2].replace(',', '')): s['pct'] = 100 * int(c[1].replace(',', '')) // int(c[2].replace(',', ''))
            s['detail'] = tail
            continue
        if '[RED]' in ln or 'Traceback' in ln or 'Error' in ln or ln.startswith('exit='):
            other.append(ln[-110:])
    return stages, order, other[-6:]

def bar(p):
    if p is None: return '[' + '·' * W + ']   ?%'
    f = W * p // 100
    return '[' + '█' * f + '░' * (W - f) + f'] {p:3d}%'

def draw():
    try: lines = open(LOG, encoding='utf-8', errors='replace').read().replace('\r', '\n').splitlines()
    except OSError: lines = []
    stages, order, other = parse(lines)
    out = ['\x1b[H\x1b[2J', f'RER build progress  ·  {os.path.basename(LOG)}  ·  {time.strftime("%H:%M:%S")}', '']
    spin = '|/-\\'[int(time.time()) % 4]
    for k in order:
        s = stages[k]
        if s['state'] == 'done':
            out.append(f'\x1b[32m✓ {s["kn"]:>5} {k[1][:34]:<34} {bar(100)}  {s["time"]}\x1b[0m')
            if s.get('note'): out.append(f'        {s["note"]}')
        else:
            out.append(f'\x1b[33m{spin} {s["kn"]:>5} {k[1][:34]:<34} {bar(s["pct"])}\x1b[0m')
            d = (s.get('step') or '') + ('  ' + s['detail'] if s.get('detail') else '')
            if d: out.append(f'        {d[:100]}')
    if not order: out.append('waiting for the log …')
    if other:
        out += ['', 'errors / end:'] + [f'  \x1b[31m{o}\x1b[0m' for o in other]
    out.append('\n(updates every second · log lines come every ~30 s · Ctrl-C to quit)')
    sys.stdout.write('\n'.join(out) + '\n'); sys.stdout.flush()

try:
    while True:
        draw(); time.sleep(1)
except KeyboardInterrupt:
    pass
