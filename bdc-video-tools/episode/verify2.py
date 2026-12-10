"""Check 1/2 for the full episode: ASR of each track AFTER the montage vs ASR of the source (difflib).
Differences far from a cut are ASR variance; a 'delete' right at a cut (cut < 0.3 s) means a lost word.
Usage: python3 verify2.py [seconds_of_output, default 400]"""
import json, re, sys, difflib, numpy as np
LIM = float(sys.argv[1]) if len(sys.argv) > 1 else 400
sys.argv = [sys.argv[0]]          # audio.py reads argv[1] as an output limit
import bdcenv
import audio as AU
from speech import load_words
from faster_whisper import WhisperModel
from epcfg import C

FPS = C.FPS; SR = 48000
A = json.load(open('edl_audio.json')); segs = A['segs']
mut = [(w, a, b) for w, l in A['mutes'].items() for a, b in l]
k, p = AU.prep()


def norm(w): return re.sub(r"[^\wąćęłńóśźż0-9]", "", w.lower())


m = WhisperModel(bdcenv.WHISPER, device='cpu', compute_type='int8', cpu_threads=bdcenv.THREADS)
bounds = [s['o'] / FPS for s in segs]
for who, tr in [('K', k), ('P', p)]:
    tot = min(A['total'], int(LIM * FPS)); out = np.zeros(tot * 2000, np.float32)
    for s in segs:
        if 'T0' not in s or s['o'] >= tot: continue
        a = int(round(s['T0'] * SR)); n = min(s['nf'] * 2000, len(out) - s['o'] * 2000)
        out[s['o'] * 2000:s['o'] * 2000 + n] = tr[a:a + n]
    x = np.concatenate([np.zeros(24000, np.float32), out])[::3].copy()   # 16k, 0.5 s lead-in: no hallucinated first word
    sg, _ = m.transcribe(x, language='pl', beam_size=5, word_timestamps=True, vad_filter=True,
                         vad_parameters=dict(min_silence_duration_ms=500, speech_pad_ms=200), condition_on_previous_text=False,
                         initial_prompt=C.ASR_PROMPT)
    O = [(w.start - 0.5, norm(w.word)) for s_ in sg for w in s_.words if norm(w.word)]
    ref = []
    for (a, b, w, pr) in load_words(who):
        mid = (a + b) / 2
        if any(x_ == who and s0 <= mid <= e0 for x_, s0, e0 in mut): continue
        for s in segs:
            if 'T0' in s and s['T0'] <= mid < s['T0'] + s['nf'] / FPS:
                t = s['o'] / FPS + (mid - s['T0'])
                if t < LIM - 1 and norm(w): ref.append((t, norm(w), mid))
    ref.sort()
    R = [r[1] for r in ref]; OO = [o[1] for o in O]
    sm = difflib.SequenceMatcher(None, R, OO, autojunk=False)
    print(f'== {who}: ref {len(R)} out {len(OO)} ratio {sm.ratio():.3f}')
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ('delete', 'replace'):
            t = ref[i1][0]; near = min(abs(t - b_) for b_ in bounds)
            print(f"  {tag:7s} out~{t:7.2f} src {ref[i1][2]:8.2f} REF {' '.join(R[i1:i2])!r:34s} OUT {' '.join(OO[j1:j2])!r:28s} cut {near:.2f}")
