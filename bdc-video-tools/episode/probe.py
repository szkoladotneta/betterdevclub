"""Listen (ASR beam 5) to one track in an export-time range.  Usage: python3 probe.py K 1488.7 1497.2"""
import sys, numpy as np
from faster_whisper import WhisperModel
import bdcenv
from epcfg import C

KOFF = C.KOFF
_m = None


def model():
    global _m
    if _m is None: _m = WhisperModel(bdcenv.WHISPER, device='cpu', compute_type='int8', cpu_threads=bdcenv.THREADS)
    return _m


_x = {}


def audio(who):
    if who not in _x: _x[who] = np.fromfile(('k16' if who == 'K' else 'p16') + '.f32', dtype=np.float32)
    return _x[who]


def probe(who, a, b, prompt=None, quiet=False):
    off = KOFF if who == 'K' else 0.0
    x = audio(who); s = int((a - off) * 16000); e = int((b - off) * 16000)
    segs, _ = model().transcribe(x[s:e], language='pl', beam_size=5, word_timestamps=True, vad_filter=False,
                                 initial_prompt=prompt or C.ASR_PROMPT, condition_on_previous_text=False)
    out = []
    for sg in segs:
        for w in sg.words: out.append((round(w.start + a, 3), round(w.end + a, 3), w.word.strip(), round(w.probability, 2)))
    if not quiet: print(who, a, b, ' '.join(f"{w[2]}[{w[0]:.2f}-{w[1]:.2f}]" for w in out))
    return out


if __name__ == '__main__':
    probe(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
