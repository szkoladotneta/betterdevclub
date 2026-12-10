import sys, numpy as np, engine, bdcenv, scipy.signal as ss
from faster_whisper import WhisperModel
m = WhisperModel(bdcenv.WHISPER, device="cpu", compute_type="int8", cpu_threads=bdcenv.THREADS)
def hear(win, a, b):
    x = engine.win_audio(win)[int(a*48000):int(b*48000)].copy()
    f = int(0.008*48000); r = np.linspace(0,1,f); x[:f]*=r; x[-f:]*=r[::-1]
    x = np.concatenate([np.zeros(14400,np.float32), x, np.zeros(14400,np.float32)])
    x16 = ss.resample_poly(x,1,3).astype(np.float32)
    segs,_ = m.transcribe(x16, language="pl", beam_size=5, condition_on_previous_text=False, temperature=0)
    return ' '.join(s.text.strip() for s in segs)
for spec in sys.argv[1:]:
    win, a, b = spec.split(':'); print(f"{spec:24s} -> {hear(win, float(a), float(b))}", flush=True)
