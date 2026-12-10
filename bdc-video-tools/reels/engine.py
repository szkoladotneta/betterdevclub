"""Podcast-clip reel engine: EDL from transcript -> cut pieces -> timeline -> frames + audio.
A clip plan module provides SEGS (+ visual events, see clip*.py)."""
import json, re, difflib, subprocess, wave, os
import numpy as np

import bdcenv
BASE = str(bdcenv.EPDIR)      # per-episode dir: src/<win>_words.json, work/
UP = bdcenv.WDIR              # cut windows: <win>.mp4 / .flac / _K.flac / _P.flac
SR = 48000
FPS = 24


# ------------------------------------------------------------------ audio energy (per window, cached)
_EN = {}


def energy(win):
    """5 ms hop RMS dB of the 48k window audio (high-passed)."""
    if win not in _EN:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{UP}/{win}.flac', '-af', 'highpass=f=80', '-f', 's16le',
                              '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
        x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        hop = 240; n = len(x) // hop
        e = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
        _EN[win] = 20 * np.log10(e)
    return _EN[win]


SIL = -52.0      # dB, below = silence (Riverside audio is gated)
HOP = 0.005


def voiced_mask(win):
    return energy(win) > SIL


def silences(win, a, b, minlen=0.06):
    """list of (s, e) silent runs inside [a, b]"""
    v = voiced_mask(win)
    i0, i1 = max(int(a / HOP), 0), min(int(b / HOP), len(v))
    out, s = [], None
    for i in range(i0, i1):
        if not v[i] and s is None: s = i
        if v[i] and s is not None:
            if (i - s) * HOP >= minlen: out.append((s * HOP, i * HOP))
            s = None
    if s is not None and (i1 - s) * HOP >= minlen: out.append((s * HOP, i1 * HOP))
    return out


def snap_in(win, t, back=0.28, fwd=0.08):
    """cut-in point just before speech onset near t"""
    e = energy(win)
    i0, i1 = max(int((t - back) / HOP), 0), int((t + fwd) / HOP)
    seg = e[i0:i1]
    # last silent frame before the first loud frame after t-0.06
    k = int((t - 0.06) / HOP) - i0
    sil = np.where(seg[:max(k, 1)] < SIL)[0]
    if len(sil):
        return (i0 + sil[-1]) * HOP - 0.012
    return (i0 + int(np.argmin(seg[:max(k + 10, 1)]))) * HOP


def snap_out(win, t, fwd=0.32, back=0.10, limit=None):
    """cut-out point after speech offset near t"""
    e = energy(win)
    i0 = max(int((t - back) / HOP), 0)
    i1 = int((t + fwd) / HOP)
    if limit is not None: i1 = min(i1, int(limit / HOP))
    seg = e[i0:i1]
    run = 0
    for j, v in enumerate(seg):
        run = run + 1 if v < SIL - 8 else 0
        if run * HOP >= 0.06 and (i0 + j - run + 1) * HOP > t - 0.04:
            return min((i0 + j - run + 1) * HOP + 0.06, limit if limit is not None else 1e9)
    if len(seg) == 0: return t
    return (i0 + int(np.argmin(seg))) * HOP


# ------------------------------------------------------------------ transcript alignment
def norm(w):
    return re.sub(r"[^0-9a-ząćęłńóśźż%]", "", w.lower())


def load_words(win):
    return json.load(open(f'{BASE}/src/{win}_words.json'))


def fix_word_ends(win, words):
    """whisper DTW often stretches a word over a following pause: end the word at an inner silence."""
    out = []
    for w, s, e, p in words:
        for a, b in silences(win, s, e, minlen=0.18):
            if a > s + 0.12:
                e = a; break
            elif b < e - 0.1:       # silence at the beginning of the word -> start after it
                s = b
        out.append([w, s, e, p])
    return out


def align_text(asr, text):
    """map corrected caption tokens onto ASR word timings"""
    toks = text.split()
    a = [norm(w[0]) for w in asr]; b = [norm(t) for t in toks]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    tm = [None] * len(toks)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1): tm[j1 + k] = (asr[i1 + k][1], asr[i1 + k][2])
        elif tag == 'replace':
            s0, e0 = asr[i1][1], asr[i2 - 1][2]
            L = np.array([max(len(t), 2) for t in toks[j1:j2]], float); c = np.concatenate([[0], np.cumsum(L)]) / L.sum()
            for k in range(j2 - j1): tm[j1 + k] = (s0 + (e0 - s0) * c[k], s0 + (e0 - s0) * c[k + 1])
    # fill inserts by interpolation
    for j in range(len(toks)):
        if tm[j] is None:
            pe = next((tm[k][1] for k in range(j - 1, -1, -1) if tm[k]), asr[0][1])
            ns = next((tm[k][0] for k in range(j + 1, len(toks)) if tm[k]), asr[-1][2])
            tm[j] = (pe, max(pe + 0.05, ns))
    return [[t, s, e] for t, (s, e) in zip(toks, tm)]


# ------------------------------------------------------------------ EDL
def build(SEGS, gap_keep=0.16, split_pause=0.30):
    """SEGS: list of dict(win, t0, t1, spk, text). Returns pieces and caption words (with output times)."""
    pieces, capw = [], []
    for si, sg in enumerate(SEGS):
        win = sg['win']
        allw = fix_word_ends(win, load_words(win))
        asr = [w for w in allw if sg['t0'] - 0.06 <= w[1] <= sg['t1'] + 0.02]
        nxt = [w for w in allw if w[1] > asr[-1][1]]
        words = align_text(asr, sg['text'])
        a = snap_in(win, words[0][1])
        lim = nxt[0][1] - 0.01 if nxt else None
        b = snap_out(win, words[-1][2], limit=lim)
        if sg.get('a') is not None: a = sg['a']
        if sg.get('b') is not None: b = sg['b']
        # split on internal pauses
        cuts = [a]
        for s, e in ([] if sg.get('nosplit') else silences(win, a + 0.15, b - 0.15, minlen=split_pause)):
            cuts += [s + 0.09, e - 0.07]
        cuts.append(b)
        for k in range(0, len(cuts), 2):
            pieces.append(dict(win=win, a=cuts[k], b=cuts[k + 1], spk=sg['spk'], seg=si, trk=sg.get('trk'), bleep=sg.get('bleep')))
        for w in words:
            capw.append(dict(text=w[0], win=win, s=w[1], e=w[2], spk=sg['spk'], seg=si))
    acc = 0.0
    for p in pieces:
        p['o'] = acc; p['d'] = p['b'] - p['a']; acc += p['d']
    dur = acc
    # map caption words to output time
    for w in capw:
        w['os'] = src2out(pieces, w['seg'], w['s'], 'start')
        w['oe'] = src2out(pieces, w['seg'], w['e'], 'end')
        if w['oe'] <= w['os']: w['oe'] = w['os'] + 0.08
    return pieces, capw, dur


def src2out(pieces, seg, t, mode='start'):
    ps = [p for p in pieces if p['seg'] == seg]
    for i, p in enumerate(ps):
        if p['a'] - 0.02 <= t <= p['b'] + 0.02:
            return p['o'] + min(max(t - p['a'], 0), p['d'])
        if t < p['a']:
            if mode == 'start': return p['o']
            return ps[i - 1]['o'] + ps[i - 1]['d'] if i > 0 else p['o']
    return ps[-1]['o'] + ps[-1]['d']


# ------------------------------------------------------------------ caption chunks
FUNC = {'NIE', 'I', 'W', 'Z', 'NA', 'DO', 'TE', 'TĘ', 'TEJ', 'NIŻ', 'OD', 'PO', 'A', 'ŻE', 'CO', 'SAM', 'TEN', 'SIĘ',
        'TO', 'JAK', 'CZY', 'BO', 'ZE', 'U', 'O', 'ALE', 'TAK', 'JEST', 'MI', 'MNIE', 'TYM', 'TA', 'ŻEBY'}


def chunk(capw, dur, maxw=3, maxc=14):
    words = [dict(w, disp=w['text'].upper()) for w in capw]
    chunks, cur = [], []
    for i, wd in enumerate(words):
        cur.append(wd)
        chars = sum(len(x['disp']) for x in cur) + len(cur) - 1
        nx = words[i + 1] if i + 1 < len(words) else None
        brk = (wd['disp'][-1] in '.,!?:;' or len(cur) >= maxw or chars >= maxc - 1 or nx is None
               or nx['spk'] != wd['spk'] or nx['os'] - wd['oe'] > 0.3 or chars + len(nx['disp']) + 1 > maxc)
        if brk and len(cur) == 1 and len(wd['disp']) <= 2 and nx and nx['spk'] == wd['spk'] and wd['disp'][-1] not in '.,!?:;': continue
        if brk and len(cur) > 1 and wd['disp'].strip('.,!?') in FUNC and nx and wd['disp'][-1] not in '.,!?:;' \
                and nx['spk'] == wd['spk']:
            cur.pop(); chunks.append(cur); cur = [wd]; continue
        if brk: chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    out = []
    for i, c in enumerate(chunks):
        s = c[0]['os'] - 0.04; e = c[-1]['oe']
        nx = chunks[i + 1][0]['os'] - 0.04 if i + 1 < len(chunks) else dur
        e = nx if nx - e < 0.45 else e + 0.18
        out.append(dict(words=[x['disp'] for x in c], starts=[x['os'] for x in c], s=max(s, 0), e=min(e, dur),
                        spk=c[0]['spk']))
    return out


# ------------------------------------------------------------------ audio render
def read_wav(p):
    with wave.open(p) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2: x = x.reshape(-1, 2).mean(1)
    return x


def write_wav(p, x):
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


_AW = {}


def win_audio(win):
    if win not in _AW:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{UP}/{win}.flac', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                             capture_output=True).stdout
        _AW[win] = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    return _AW[win]


def piece_audio(p):
    """#50: SEGS may carry trk='K'|'P' -> solo track of that speaker (mutes the other one's overlap)"""
    w = p['win'] + ('_' + p['trk'] if p.get('trk') else '')
    x = win_audio(w)[int(p['a'] * SR):int(p['b'] * SR)].copy()
    for b0, b1 in (p.get('bleep') or []):          # source-time ranges -> 1 kHz tone at speech level
        i0, i1 = max(0, int((b0 - p['a']) * SR)), min(len(x), int((b1 - p['a']) * SR))
        if i1 <= i0: continue
        rms = float(np.sqrt(np.mean(x[i0:i1] ** 2)) + 1e-6)
        tt = np.arange(i1 - i0) / SR
        tone = (np.sin(2 * np.pi * 1000 * tt) * rms * 1.2).astype(np.float32)
        f = min(int(0.006 * SR), (i1 - i0) // 2); tone[:f] *= np.linspace(0, 1, f); tone[-f:] *= np.linspace(1, 0, f)
        x[i0:i1] = tone
    return x


def build_voice(pieces, dur, work):
    out = np.zeros(int(dur * SR) + SR, np.float32)
    fade = int(0.008 * SR)
    for p in pieces:
        x = piece_audio(p).copy()
        r = np.linspace(0, 1, fade)
        x[:fade] *= r; x[-fade:] *= r[::-1]
        i = int(round(p['o'] * SR))
        out[i:i + len(x)] += x
    out = out[:int(dur * SR)]
    write_wav(f'{work}/voice_raw.wav', out)
    chain = 'highpass=f=75,equalizer=f=180:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.5:g=2,' \
            'acompressor=threshold=-24dB:ratio=3:attack=6:release=110:makeup=3'
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{work}/voice_raw.wav', '-af',
                        chain + ',loudnorm=I=-14.5:TP=-1.5:LRA=8:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    js = json.JSONDecoder().raw_decode(r.stderr[r.stderr.rfind('{'):])[0]
    ln = (f"loudnorm=I=-14.5:TP=-1.5:LRA=8:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{work}/voice_raw.wav', '-af', f'{chain},{ln}', '-ar', str(SR),
                    f'{work}/voice.wav'], check=True)
    return read_wav(f'{work}/voice.wav')


def mix_audio(voice, sfx_events, dur, work):
    mix = np.zeros(int((dur + 1.5) * SR), np.float32); mix[:len(voice)] += voice
    cache = {}
    for name, t, db in sfx_events:
        if name not in cache: cache[name] = read_wav(f'{bdcenv.WORK}/sfx/{name}.wav')
        x = cache[name] * 10 ** (db / 20); i = int(max(t, 0) * SR)
        x = x[:len(mix) - i]; mix[i:i + len(x)] += x
    mix = mix[:int(dur * SR)]
    mix *= 10 ** (-1.0 / 20)
    mix = np.tanh(mix * 1.1) / np.tanh(1.1) * 0.9
    write_wav(f'{work}/final_audio.wav', mix)
