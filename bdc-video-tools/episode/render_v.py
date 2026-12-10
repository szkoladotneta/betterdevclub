#!/usr/bin/env python3
"""Runs ON THE MAC (device_bash, ffmpeg + python3 only). Renders the full episode chunk by chunk from edl_video.json.
  EDL=_bdcNN_work/edl_video.json python3 render_v.py 0 N [budget_s]    renders missing chunks (cache: WORK/cNNN.mp4.ok)
  EDL=... python3 render_v.py mux OUT.mp4 N_CHUNKS AUDIO.flac [dur]     concat -c copy + AAC 192k
EDL path is relative to ~/mnt/Movies (or absolute). Sources (raw tracks, gfx dir) come from the EDL's "src" block
(finalize_edl.py). device_bash kills background processes and stops at 180 s: call it repeatedly with budget ~118 s
until "done N/N" (~60-75 fps, veryfast crf 18; 47 min = ~9 calls)."""
import json, os, subprocess, sys, time

H = os.environ['HOME']
MOV = f'{H}/mnt/Movies'
EDLP = os.environ.get('EDL', 'edl_video.json')
E = json.load(open(EDLP if EDLP.startswith('/') else f'{MOV}/{EDLP}'))
K = f"{MOV}/{E['src']['kraw']}"
P = f"{MOV}/{E['src']['praw']}"
GFX = f"{MOV}/{E['src']['gfx_dir']}"
WORK = os.environ.get('WORK', f"{H}/work/{os.path.basename(E['src']['gfx_dir'])}")   # outside mnt: the Movies disk is ~96% full
os.makedirs(WORK, exist_ok=True)
FPS = E.get('fps', 24)
KOFF = E.get('koff', 2 / FPS)
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-g', '48', '-keyint_min', '24', '-sc_threshold', '0',
       '-profile:v', 'high', '-level', '4.1', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
       '-color_trc', 'bt709', '-color_range', 'tv', '-video_track_timescale', '24000', '-an']


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(' '.join(cmd)[:3000]); print(r.stderr[-3000:]); sys.exit(1)


def chunk_cmd(i, c, out):
    total = sum(p['nf'] for p in c)
    if 'gfx' in c[0]:
        return ['ffmpeg', '-v', 'error', '-y', '-i', f"{GFX}/{c[0]['gfx']}.mp4", '-frames:v', str(total), '-vf', 'format=yuv420p', *ENC, out]
    A = c[0]['T0']
    need_k = any(E['shots'][p['shot']].get('k') is not None for p in c)
    need_p = any(E['shots'][p['shot']].get('p') is not None for p in c)
    reel = [p for p in c if p['shot'] == 'PB']
    gpcs = [p for p in c if p['shot'] in ('GK', 'GP')]
    gfiles = []
    for p in gpcs:
        if p['gfile'] not in gfiles: gfiles.append(p['gfile'])
    inputs, fc = [], []
    idx = 0
    if need_k:
        inputs += ['-ss', f'{A - KOFF:.6f}', '-i', K]; ki = idx; idx += 1
    if need_p:
        inputs += ['-ss', f'{A:.6f}', '-i', P]; pi = idx; idx += 1
    if reel:
        r0 = reel[0]['rt']
        inputs += ['-ss', f'{r0:.4f}', '-i', f"{MOV}/{reel[0]['reel']}"]; ri = idx; idx += 1
    gin = {}
    for gf in gfiles:
        g0 = min(p['gt'] for p in gpcs if p['gfile'] == gf)
        inputs += ['-ss', f'{g0:.4f}', '-i', f'{GFX}/{gf}']; gin[gf] = (idx, g0); idx += 1
    nk = sum(1 for p in c if E['shots'][p['shot']].get('k') is not None)
    np_ = sum(1 for p in c if E['shots'][p['shot']].get('p') is not None)
    if need_k: fc.append(f"[{ki}:v]{E['grade']['K']},split={nk}" + ''.join(f'[k{j}]' for j in range(nk)))
    if need_p: fc.append(f"[{pi}:v]{E['grade']['P']},split={np_}" + ''.join(f'[p{j}]' for j in range(np_)))
    if reel:
        fc.append(f"[{ri}:v]split={len(reel)}" + ''.join(f'[r{j}]' for j in range(len(reel))))
    for gf in gfiles:
        n_ = sum(1 for p in gpcs if p['gfile'] == gf)
        fc.append(f"[{gin[gf][0]}:v]format=yuv420p,split={n_}" + ''.join(f'[g{gfiles.index(gf)}_{j}]' for j in range(n_)))
    gcount = {gf: 0 for gf in gfiles}
    jk = jp = jr = 0
    labels = []
    for n, p in enumerate(c):
        sh = E['shots'][p['shot']]
        f0 = int(round((p['T0'] - A) * FPS)); f1 = f0 + p['nf']
        tr = f'trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS'
        parts = {}
        if 'k' in sh:
            flt = tr + (',' + sh['k'] if sh['k'] else '')
            fc.append(f'[k{jk}]{flt}[vk{n}]'); jk += 1; parts['k'] = f'[vk{n}]'
        if 'p' in sh:
            flt = tr + (',' + sh['p'] if sh['p'] else '')
            fc.append(f'[p{jp}]{flt}[vp{n}]'); jp += 1; parts['p'] = f'[vp{n}]'
        if p['shot'] in ('GK', 'GP'):
            gf = p['gfile']; gi = gfiles.index(gf); j_ = gcount[gf]; gcount[gf] += 1
            gf0 = int(round((p['gt'] - gin[gf][1]) * FPS))
            fc.append(f"[g{gi}_{j_}]trim=start_frame={gf0}:end_frame={gf0 + p['nf']},setpts=PTS-STARTPTS[gb{n}]")
            fc.append(f"[gb{n}]{list(parts.values())[0]}overlay={sh['xy']}:eof_action=pass[v{n}]")
        elif 'k' in parts and 'p' in parts:
            fc.append(f"{parts['p']}{parts['k']}hstack[v{n}]")
        elif p['shot'] == 'PB':
            rf0 = int(round((p['rt'] - reel[0]['rt']) * FPS))
            fc.append(f"[r{jr}]trim=start_frame={rf0}:end_frame={rf0 + p['nf']},setpts=PTS-STARTPTS,{sh['reel']}[ri{n}]"); jr += 1
            fc.append(f"{parts['p']}[ri{n}]overlay={sh['xy']}:eof_action=pass[v{n}]")
        else:
            fc.append(f"{list(parts.values())[0]}null[v{n}]")
        labels.append(f'[v{n}]')
    post = 'colormatrix=bt601:bt709,format=yuv420p'          # raw tracks are tagged bt470bg
    if E.get('fade_chunk') == i:
        post += f',fade=t=out:st={(total / FPS) - 0.4:.3f}:d=0.4'
    fc.append(''.join(labels) + f'concat=n={len(labels)}:v=1:a=0,{post}[out]')
    return ['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', '[out]',
            '-frames:v', str(total), *ENC, out]


def render(a, b, budget=160):
    t0 = time.time()
    for i in range(a, b + 1):
        out = f'{WORK}/c{i:03d}.mp4'
        if os.path.exists(out + '.ok'):
            continue
        if time.time() - t0 > budget:
            print('budget'); break
        c = E['chunks'][i]
        ts = time.time(); run(chunk_cmd(i, c, out))
        got = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets',
                              '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip()
        if int(got or 0) != sum(p['nf'] for p in c):
            print(f'c{i:03d} FRAME COUNT {got} != {sum(p["nf"] for p in c)} (graphic clip too short? render inserts from the same inserts.json)')
            sys.exit(1)
        open(out + '.ok', 'w').write('ok')
        nf = sum(p['nf'] for p in c)
        print(f'c{i:03d} {nf / FPS:6.1f}s in {time.time() - ts:5.1f}s ({nf / (time.time() - ts):.0f} fps)', flush=True)
    done = sum(os.path.exists(f'{WORK}/c{i:03d}.mp4.ok') for i in range(a, b + 1))
    print(f'done {done}/{b - a + 1}')


def mux(out, n, audio, dur=None):
    lst = f'{WORK}/list_{n}.txt'
    with open(lst, 'w') as fh:
        for i in range(n):
            fh.write(f"file 'c{i:03d}.mp4'\n")
    nf = sum(p['nf'] for c in E['chunks'][:n] for p in c)
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', audio, '-map', '0:v', '-map', '1:a',
         '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{min(nf / FPS, dur or 1e9):.4f}', '-movflags', '+faststart', out])
    print('written', out, nf / FPS)


if __name__ == '__main__':
    if sys.argv[1] == 'mux':
        mux(sys.argv[2], int(sys.argv[3]), sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else None)
    else:
        render(int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 160)
