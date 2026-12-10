import sys, importlib, numpy as np, engine, bdcenv
from faster_whisper import WhisperModel
clip = importlib.import_module(sys.argv[1]); work = bdcenv.clip_work(sys.argv[1])
P, C, D = engine.build(clip.SEGS)
# raw concatenation (no processing) for checking
out = np.zeros(int(D * engine.SR) + 10, np.float32)
for p in P:
    x = engine.piece_audio(p)
    i = int(round(p['o'] * engine.SR)); out[i:i + len(x)] += x[:len(out) - i]
import scipy.signal as ss
x16 = ss.resample_poly(np.concatenate([np.zeros(24000, np.float32), out]), 1, 3).astype(np.float32)   # 0.5 s lead-in: no hallucinated first word
m = WhisperModel(bdcenv.WHISPER, device="cpu", compute_type="int8", cpu_threads=bdcenv.THREADS)
segs, _ = m.transcribe(x16, language="pl", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
heard = [(w.word.strip(), w.start - 0.5) for s in segs for w in s.words]
# print pieces with what was heard inside
for p in P:
    hw = [w for w, t in heard if p['o'] - 0.05 <= t < p['o'] + p['d'] - 0.05]
    cw = [w['text'] for w in C if p['o'] - 0.05 <= w['os'] < p['o'] + p['d'] - 0.05]
    flag = '' if [engine.norm(x) for x in hw] == [engine.norm(x) for x in cw] else '  <<<'
    print(f"{p['o']:6.2f} {p['spk']} HEARD: {' '.join(hw)}\n{'':8} CAPT : {' '.join(cw)}{flag}")
