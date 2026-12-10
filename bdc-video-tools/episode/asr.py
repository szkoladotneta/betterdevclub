"""Whisper on one raw track with word timestamps -> asr_<name>.json.  Usage: python3 asr.py k16 5 [limit_s]
(beam 5; ~16 min per 50 min track with 2 threads; run k16 and p16 in parallel with nohup)."""
import sys, json, time, numpy as np
from faster_whisper import WhisperModel
import bdcenv
from epcfg import C

name = sys.argv[1]; beam = int(sys.argv[2]) if len(sys.argv) > 2 else 1
lim = float(sys.argv[3]) if len(sys.argv) > 3 else None
x = np.fromfile(name + '.f32', dtype=np.float32)
if lim: x = x[:int(lim * 16000)]
m = WhisperModel(bdcenv.WHISPER, device='cpu', compute_type='int8', cpu_threads=bdcenv.THREADS)
t0 = time.time()
segs, info = m.transcribe(x, language='pl', beam_size=beam, word_timestamps=True, vad_filter=True,
                          vad_parameters=dict(min_silence_duration_ms=500, speech_pad_ms=200), initial_prompt=C.ASR_PROMPT,
                          condition_on_previous_text=False)
out = []
for s in segs:
    out.append(dict(s=round(s.start, 3), e=round(s.end, 3), t=s.text.strip(),
                    w=[(round(w.start, 3), round(w.end, 3), w.word, round(w.probability, 3)) for w in (s.words or [])]))
    print(f"[{s.start:8.2f}] {s.text.strip()}", flush=True)
json.dump(out, open(f'asr_{name}.json', 'w'), ensure_ascii=False)
print('done', time.time() - t0, flush=True)
