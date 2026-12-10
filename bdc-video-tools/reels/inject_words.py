"""Re-transcribe a region of a window with word timestamps and replace words in that range: inject_words.py w7 99.9 104.0 "prompt" """
import sys, json, numpy as np, engine, bdcenv, scipy.signal as ss
from faster_whisper import WhisperModel
win, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); prompt = sys.argv[4] if len(sys.argv) > 4 else None
x = engine.win_audio(win)[int(a * 48000):int(b * 48000)]
x16 = ss.resample_poly(x, 1, 3).astype(np.float32)
m = WhisperModel(bdcenv.WHISPER, device="cpu", compute_type="int8", cpu_threads=bdcenv.THREADS)
segs, _ = m.transcribe(x16, language="pl", beam_size=5, word_timestamps=True, condition_on_previous_text=False, initial_prompt=prompt)
new = [[w.word.strip(), round(w.start + a, 3), round(w.end + a, 3), round(w.probability, 3)] for s in segs for w in s.words]
p = f'{bdcenv.SRC}/{win}_words.json'
old = json.load(open(p))
out = [w for w in old if w[1] < a] + new + [w for w in old if w[1] >= b]
json.dump(out, open(p, 'w'), ensure_ascii=False)
print(new)
