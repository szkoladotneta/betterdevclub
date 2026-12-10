"""Precise pass: beam 5 + word timestamps on a window wav (48k flac -> 16k)."""
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
import bdcenv
name = sys.argv[1]; prompt = sys.argv[2] if len(sys.argv) > 2 else ""
raw = subprocess.run(['ffmpeg','-v','error','-i',f'{bdcenv.WDIR}/{name}.flac','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32)/32768
m = WhisperModel(bdcenv.WHISPER, device="cpu", compute_type="int8", cpu_threads=bdcenv.THREADS)
segs,_ = m.transcribe(x, language="pl", beam_size=5, word_timestamps=True, vad_filter=False, condition_on_previous_text=True,
                      initial_prompt=prompt or None)
out=[]
bdcenv.ensure_dirs()
for s in segs:
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text.strip()}", flush=True)
    for w in s.words: out.append([w.word.strip(), round(w.start,3), round(w.end,3), round(w.probability,3)])
json.dump(out, open(f'{bdcenv.SRC}/{name}_words.json','w'), ensure_ascii=False)
