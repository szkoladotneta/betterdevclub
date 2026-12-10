"""Config pełnego odcinka BDC #NN — skopiuj do $BDC_EPDIR/episode.py i uzupełnij.
Czasy w sekundach osi eksportu Riverside (= ścieżka Piotrka). Wartości techniczne poniżej to pomiary z #50 —
sprawdź je dla nowego odcinka (sync.py, en.py, kadry z Haar), zanim zaczniesz planować."""

EP = 'NN'

# --- źródła (Movies/ na Macu) -------------------------------------------------------------
KRAW = "riverside_kajetan_raw-video-cfr_kajetan_duszyński's_XXXX.mp4"
PRAW = "riverside_piotrek_stapp_raw-video-cfr_kajetan_duszyński's_XXXX.mp4"
GFX_DEVICE = '_bdcNN_work'                      # tu na Macu lądują sting/outro/ins_*.mp4 i edl_video.json
TRACKS_CLOUD = '/mnt/user-data/uploads/Movies/_bdcNN_work/'   # k48.flac, p48.flac po stagingu
MATERIALS = '/mnt/user-data/uploads/Movies/do NN/'             # prawdziwe materiały do przebitek

# --- synchronizacja i poziomy (#50) --------------------------------------------------------
KOFF = 2 / 24                                   # Kajetan w eksporcie opóźniony o 2 klatki — sprawdź sync.py
FLOOR = {'K': -90.0, 'P': -78.0}
LOUD = {'K': -50.0, 'P': -46.0}
QUIET = {'K': -76.0, 'P': -65.0}

ASR_PROMPT = ("Rozmowa w podcaście Better Dev Club, Kajetan i Piotrek. "
              "<nazwy narzędzi, modeli i osób z tego odcinka — z episodes.json i oficjalnej transkrypcji>")

# --- treść ----------------------------------------------------------------------------------
MAIN = (31 / 24, 2998.9167)                    # od „Cześć Piotrek” do końca rozmowy (klatkowo)
MUTES = {'K': [], 'P': []}                      # tylko oczywiste zamieszanie, np. {'P': [(2434.86, 2450.52)]}
BLEEPS = []                                     # przekleństwa: [('K', 2664.19, 2664.71)]
COLD = []                                       # „jak zawsze”: bez cold openu (decyzja z #50)
STING = False

# --- kamery ---------------------------------------------------------------------------------
CAM = 'split'                                   # domyślnie split, pełny kadr tylko dla KEY
KEY = [                                         # ~70 kluczowych kwestii po przeczytaniu transkrypcji: puenty, tezy,
    # (4.75, 10.0, 'P'),                        # pytania otwierające wątki; granice dociągane do mowy automatycznie
]
SHOTS = None                                    # None = kadry z #50 (finalize_edl.py); inne twarze -> własne cropy

# --- przebitki z prawdziwych materiałów -------------------------------------------------------
REEL = None                                     # np. 'BDC49_rolki/Reel1_....mp4' (PiP rolki, shot PB)
BROLL = []                                      # [(start, end, czas_w_rolce)]
INSERTS = [                                     # (id, start, end, kto w okienku, {zdarzenie: czas})
    # ('discord', 467.4, 476.5, 'P', {}),
]
INSERT_JOBS = {                                 # id -> (rodzaj, parametry), rodzaje w gfx_inserts.py
    # 'discord': ('still', dict(file='discord.png', w=1240, h=600, cy=420)),
}
