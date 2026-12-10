"""Loads the per-episode config for the full-episode montage: $BDC_EPCFG or $BDC_EPDIR/episode.py
(start from templates/episode/episode.py). Missing optional names fall back to the defaults below."""
import importlib.util, os
import bdcenv

PATH = os.environ.get('BDC_EPCFG', str(bdcenv.EPDIR / 'episode.py'))
_spec = importlib.util.spec_from_file_location('bdc_episode_cfg', PATH)
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

DEFAULTS = dict(
    FPS=24,
    KOFF=2 / 24,                       # Kajetan's raw track = export time - KOFF (#50: exactly 2 frames)
    FLOOR={'K': -90.0, 'P': -78.0},    # noise floor of each raw track, dB (5 ms RMS, 16 kHz)
    LOUD={'K': -50.0, 'P': -46.0},     # clearly voiced speech
    QUIET={'K': -76.0, 'P': -65.0},    # floor + ~13 dB: anything audible
    ASR_PROMPT="Rozmowa w podcaście Better Dev Club, Kajetan i Piotrek.",
    MUTES={'K': [], 'P': []},          # {who: [(start, end), ...]} content cuts on one track (export time)
    BLEEPS=[],                         # [(who, start, end)] 1 kHz bleep
    COLD=[],                           # cold open quotes [(start, end, who)] — default: none ("jak zawsze")
    HM={},                             # {range start: (mute until, fade)} residue of the previous word
    TMUTE={},                          # {range start: ['P']} tracks muted in a cold-open quote
    STING=False,                       # logo sting after the cold open
    CAM='split',                       # 'split': split screen by default, full frame for KEY lines | 'solo'
    KEY=[],                            # [(start, end, who)] key lines that get a full frame of the speaker
    BROLL=[],                          # [(start, end, reel_start)] reel PiP while someone talks about the reels
    REEL=None,                         # reel file for BROLL, relative to Movies/
    INSERTS=[],                        # [(id, start, end, 'K'|'P', {event: time})] full-screen graphics with speaker PiP
    INSERT_JOBS={},                    # {id: (kind, kwargs)} see gfx_inserts.py
    MATERIALS=None,                    # folder with real materials for inserts (cloud path of the staged 'do NN' folder)
    STING_NF=36, OUTRO_NF=480,
    TRACKS_CLOUD='/mnt/user-data/uploads/Movies/_bdc_work/',   # staged k48.flac / p48.flac
    MOVIES_DEVICE='~/mnt/Movies',      # device side, used by render_v.py
    KRAW=None, PRAW=None,              # raw track file names in Movies/
    GFX_DEVICE=None,                   # device folder (relative to Movies/) with sting/outro/ins_*.mp4
    SHOTS=None,                        # crops per shot, see finalize_edl.py (faces differ per episode)
    TARGET_LUFS=-15.0,
)
for k, v in DEFAULTS.items():
    if not hasattr(C, k):
        setattr(C, k, v)

# all episode scripts read and write their files (k16.f32, asr_*.json, edl_*.json, gfx/...) in BDC_EPDIR
os.makedirs(bdcenv.EPDIR, exist_ok=True)
os.chdir(bdcenv.EPDIR)
