"""Full-episode transcript, fast pass (beam 1, 300 s chunks; ~8 min for 45 min of audio).
Usage: python3 asr_full.py AUDIO16K.wav OUT.txt ["initial prompt with names from the episode"]"""
import time, sys, numpy as np, wave
from faster_whisper import WhisperModel
import bdcenv

wav, outp = sys.argv[1], sys.argv[2]
prompt = sys.argv[3] if len(sys.argv) > 3 else "Better Dev Club, podcast po polsku, Kajetan i Piotrek."
w = wave.open(wav); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel(bdcenv.WHISPER, device="cpu", compute_type="int8", cpu_threads=bdcenv.THREADS)
dur = len(x) / 16000; out = open(outp, 'w'); t = time.time()
CH = 300
for a in np.arange(0, dur, CH):
    b = min(dur, a + CH + 2)
    segs, _ = m.transcribe(x[int(a * 16000):int(b * 16000)], language="pl", beam_size=1, vad_filter=True,
                           condition_on_previous_text=False, initial_prompt=prompt)
    for s in segs:
        if s.start + a >= a + CH: continue
        out.write(f"[{s.start + a:7.2f}-{s.end + a:7.2f}] {s.text.strip()}\n"); out.flush()
    print(f"chunk {a:.0f} done {time.time() - t:.0f}s", flush=True)
print("ALLDONE", flush=True)
