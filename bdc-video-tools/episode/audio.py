"""Audio of the full episode: per-track cleanup on the full tracks, mutes/bleeps, sample-exact cuts from edl_audio.json,
SFX for sting/outro, 16 ms crossfades at every pause cut, mix and loudness (default -15 LUFS / <= -1 dBTP).
Input: k48.flac, p48.flac (mono 48 kHz of the raw tracks) in C.TRACKS_CLOUD.   Usage: python3 audio.py [max_output_seconds]"""
import json, re, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
from epcfg import C

SR = 48000
FPS = C.FPS
SPF = SR // FPS               # 2000 samples per frame
KSH = int(round(C.KOFF * SR))  # K raw is KOFF early
U = C.TRACKS_CLOUD
E = json.load(open('edl_audio.json'))
LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else None


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-2000:]); sys.exit(1)
    return r


def dec(path, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path]
    if af: cmd += ['-af', af]
    cmd += ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, dtype=np.float32).copy()


def fade(x, a, b, n_in=0, n_out=0):
    if n_in: x[a:a + n_in] *= np.linspace(0, 1, n_in, dtype=np.float32)
    if n_out: x[b - n_out:b] *= np.linspace(1, 0, n_out, dtype=np.float32)


def prep():
    # per-track chain on continuous audio (no artefacts at later cut points)
    chain = 'highpass=f=75,acompressor=threshold=-26dB:ratio=2.5:attack=8:release=160:makeup=1'
    k = dec(U + 'k48.flac', chain)
    p = dec(U + 'p48.flac', chain)
    k = np.concatenate([np.zeros(KSH, np.float32), k])
    n = max(len(k), len(p))
    k = np.pad(k, (0, n - len(k))); p = np.pad(p, (0, n - len(p)))
    tr = {'K': k, 'P': p}
    for who, lst in E['mutes'].items():
        x = tr[who]
        for a, b in lst:
            i0, i1 = int(a * SR), int(b * SR)
            f = int(0.01 * SR)
            x[i0 - f:i0] *= np.linspace(1, 0, f, dtype=np.float32)
            x[i0:i1] = 0
            x[i1:i1 + f] *= np.linspace(0, 1, f, dtype=np.float32)
    for who, a, b in E['bleeps']:
        x = tr[who]
        i0, i1 = int(a * SR), int(b * SR)
        rms = float(np.sqrt(np.mean(x[i0:i1] ** 2)))
        t = np.arange(i1 - i0) / SR
        tone = (np.sin(2 * np.pi * 1000 * t) * rms * np.sqrt(2) * 0.8).astype(np.float32)
        f = int(0.005 * SR)
        tone[:f] *= np.linspace(0, 1, f); tone[-f:] *= np.linspace(1, 0, f)
        x[i0:i1] = tone

    # level match: speech RMS (active frames) of each track to the same value
    def speech_rms(x):
        fr = x[:len(x) // 2400 * 2400].reshape(-1, 2400)
        r = np.sqrt((fr ** 2).mean(1)); r = r[r > np.percentile(r, 60)]
        return float(np.median(r))
    gk, gp = speech_rms(k), speech_rms(p)
    target = max(gk, gp)
    k *= target / gk; p *= target / gp
    print('track gain K %.1f dB, P %.1f dB' % (20 * np.log10(target / gk), 20 * np.log10(target / gp)))
    return k, p


def whoosh(dur=0.7, peak=0.35, lo=350, hi=3200, seed=1):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    noise = rng.standard_normal(n).astype(np.float32)
    out = np.zeros(n, np.float32)
    hop = 480
    for i in range(0, n, hop):
        c = i / n
        fc = lo + (hi - lo) * np.sin(np.pi * min(1, c / 0.8)) ** 1.2
        sos = butter(2, [fc * 0.6, min(fc * 1.6, SR / 2 - 100)], btype='band', fs=SR, output='sos')
        seg = noise[max(0, i - 2048):i + hop]
        y = sosfilt(sos, seg)[-min(hop, n - i):]
        out[i:i + len(y)] = y
    t = np.linspace(0, 1, n)
    env = np.where(t < peak / dur, (t / (peak / dur)) ** 2, np.exp(-(t - peak / dur) * 6))
    out *= env.astype(np.float32)
    return out / (np.abs(out).max() + 1e-9)


def thump(dur=0.5, f0=70):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 - 0.3 * t)) * np.exp(-t * 9)).astype(np.float32)


def build(k, p):
    segs = E['segs']
    total = E['total']
    if LIMIT:
        total = min(total, int(LIMIT * FPS))
    out = np.zeros(total * SPF, np.float32)
    sfx = np.zeros_like(out)
    prev_end = None
    joins = []
    ref = 0.05  # SFX level relative to full scale before loudnorm
    for i, s in enumerate(segs):
        o = s['o'] * SPF
        if o >= len(out):
            break
        n = s['nf'] * SPF
        if 'gfx' in s:
            if s['gfx'] == 'sting':
                w = whoosh(0.75) * ref * 2.2
                th = thump() * ref * 1.8
                L = min(len(w), len(out) - o); sfx[o:o + L] += w[:L]
                j = o + int(0.30 * SR); L = min(len(th), len(out) - j)
                if L > 0: sfx[j:j + L] += th[:L]
            elif s['gfx'] == 'outro':
                w = whoosh(0.9, peak=0.45, lo=250, hi=2200, seed=7) * ref * 1.8
                L = min(len(w), len(out) - o); sfx[o:o + L] += w[:L]
            prev_end = None
            continue
        a = int(round(s['T0'] * SR))
        tm_ = s.get('tmute', [])
        piece = ((k[a:a + n] if 'K' not in tm_ else 0) + (p[a:a + n] if 'P' not in tm_ else 0)).astype(np.float32).copy()
        contiguous = prev_end is not None and prev_end == a
        nprev = segs[i - 1] if i > 0 else None
        last_of_part = i + 1 >= len(segs) or segs[i + 1].get('part') != s['part']
        nxt = segs[i + 1] if i + 1 < len(segs) else None
        nxt_contig = nxt is not None and 'T0' in nxt and int(round(nxt['T0'] * SR)) == a + n
        same_part_next = nxt is not None and nxt.get('part') == s['part'] and 'T0' in nxt
        same_part_prev = nprev is not None and nprev.get('part') == s['part'] and 'T0' in nprev
        # joins inside a part are crossfaded later with handles; part edges get fades
        fin = 0 if (contiguous or same_part_prev) else int(0.02 * SR)
        fout = 0 if (nxt_contig or same_part_next) else int(0.02 * SR)
        if s['part'] == 'MAIN' and last_of_part:
            fout = int(0.4 * SR)
        fade(piece, 0, len(piece), fin, fout)
        if 'hm' in s:
            tm, fd = s['hm']
            z = int(round((tm - s['T0']) * SR)); fdn = int(fd * SR)
            piece[:z] = 0
            piece[z:z + fdn] *= np.linspace(0, 1, fdn, dtype=np.float32)
        if same_part_prev and not contiguous:
            joins.append((o, int(round(nprev['T0'] * SR)) + nprev['nf'] * SPF, a))
        L = min(n, len(out) - o)
        out[o:o + L] = piece[:L]
        prev_end = a + n
    # 16 ms equal-power crossfades at every pause cut, using handles from the removed audio (length unchanged)
    h = int(0.008 * SR)
    t = np.linspace(0, np.pi / 2, 2 * h, dtype=np.float32)
    fo, fi = np.cos(t), np.sin(t)
    src = k + p
    for o, a_end, b_start in joins:
        if o - h < 0 or o + h > len(out): continue
        A_ = src[a_end - h:a_end + h]; B_ = src[b_start - h:b_start + h]
        out[o - h:o + h] = A_ * fo + B_ * fi
    print('crossfaded joins', len(joins))
    return out + sfx


TARGET = C.TARGET_LUFS        # -14 needed too much limiting on this material
COMP = 'acompressor=threshold=-32dB:ratio=2.5:attack=10:release=200:knee=6:detection=rms:makeup=1'


def loudnorm(x, path):
    raw = path + '.pre.f32'
    x.astype(np.float32).tofile(raw)
    base = ['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', raw]

    def meas(chain):
        r = subprocess.run(base + ['-af', chain + ',ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
        summ = r.stderr[r.stderr.rfind('Summary'):]
        return (float(re.search(r'I:\s+(-?[\d.]+) LUFS', summ).group(1)),
                float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', summ).group(1)))
    Ic, _ = meas(COMP)
    g = TARGET - Ic + 0.6
    for it in range(4):
        chain = f'{COMP},volume={g:.2f}dB,alimiter=limit=0.79:attack=5:release=120:level=false'
        I1, P1 = meas(chain)
        if abs(I1 - TARGET) < 0.15: break
        g += TARGET - I1
    run(base + ['-af', chain, '-ar', str(SR), '-c:a', 'flac', '-sample_fmt', 's16', '-y', path])
    print(f'compressed {Ic:.1f} LUFS -> gain {g:+.1f} dB -> {I1:.1f} LUFS, true peak {P1:.1f} dBTP')


if __name__ == '__main__':
    k, p = prep()
    mix = build(k, p)
    loudnorm(mix, 'final_audio.flac')
    print('written final_audio.flac', len(mix) / SR, 's')
