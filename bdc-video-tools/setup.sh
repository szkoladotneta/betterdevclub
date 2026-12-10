#!/bin/bash
# One-time setup of a cloud session (~2-3 min): Python deps, Whisper small int8 from npm (Hugging Face is blocked),
# Haar cascades, synthetic SFX. Idempotent. usage: bash setup.sh   (after: source env.sh NN)
set -e
T="$(cd "$(dirname "$0")" && pwd)"
M="${BDC_MODELS:-/home/claude/models}"
pip install -q -r "$T/requirements.txt" --break-system-packages 2>&1 | grep -v -i "warning\|root" || true

# Whisper small (CTranslate2 int8) — 4 npm parts, checked with the package's sha256
W="$M/whisper-small"
if [ ! -f "$W/model.bin" ]; then
  mkdir -p "$W" /tmp/wnpm && cd /tmp/wnpm
  for i in 0 1 2 3; do
    curl -s -o p$i.tgz https://registry.npmjs.org/@skillninja/shortmovie-telop-model-p$i/-/shortmovie-telop-model-p$i-1.0.0.tgz
    mkdir -p p$i && tar xzf p$i.tgz -C p$i
  done
  cat p0/package/model.bin.part0 p1/package/model.bin.part1 p2/package/model.bin.part2 p3/package/model.bin.part3 > "$W/model.bin"
  for f in config.json preprocessor_config.json tokenizer.json vocabulary.json; do
    [ -f p0/package/$f ] && cp p0/package/$f "$W/"
  done
  want=$(cat p0/package/model.sha256 2>/dev/null | awk '{print $1}')
  got=$(sha256sum "$W/model.bin" | awk '{print $1}')
  if [ -n "$want" ] && [ "$want" != "$got" ]; then echo "whisper sha256 MISMATCH"; rm -f "$W/model.bin"; exit 1; fi
  echo "whisper-small ok ($got)"
  cd - > /dev/null
fi

# Haar cascades from the opencv wheel (no network to GitHub needed)
H="$M/haar"
if [ ! -f "$H/haarcascade_frontalface_default.xml" ]; then
  mkdir -p "$H" /tmp/cvw && cd /tmp/cvw
  pip download -q opencv-python-headless==4.10.0.84 --no-deps -d . 2>/dev/null
  python3 -c "import zipfile,glob; z=zipfile.ZipFile(glob.glob('*.whl')[0]); [open('$H/'+n.split('/')[-1],'wb').write(z.read(n)) for n in z.namelist() if 'haarcascade_frontalface_' in n]"
  ls "$H"; cd - > /dev/null
fi

# synthetic SFX into $BDC_EPDIR/work/sfx (needs PYTHONPATH from env.sh)
if [ -n "$BDC_EPDIR" ]; then (cd "$T/reels" && python3 sfx.py > /dev/null && echo "sfx ok -> $BDC_EPDIR/work/sfx"); fi

# fonts: bundled in fonts/ (OFL); emoji from the system or the repo's thumbnails/assets/fonts
python3 - <<PY
import sys; sys.path.insert(0, '$T/common')
import bdcenv
from PIL import ImageFont
for n in ('MONT', 'INTER', 'LORA', 'MONO', 'MONO_B', 'EMOJI'):
    p = getattr(bdcenv, n); print(f'{n:7s}', 'OK ' if p else 'MISSING', p)
ImageFont.truetype(bdcenv.JB + 'JetBrainsMono-Medium.woff2', 20); print('woff2   OK')
PY
