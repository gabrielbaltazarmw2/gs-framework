#!/usr/bin/env bash
# T9 p4: reproduz o anchor V-PCC 1F-C2 (r01-r05) da manwithfruit_tracked
# seguindo o ctc/README.md do TMC2 release-28.0 (f891c019).
# Saida fora de results/. Avalia o PLY do DECODER. Tempos so informativos.
set -euo pipefail

TMC2=${TMC2:-$HOME/mpeg/methods/tmc2}
SEQ_DIR=${SEQ_DIR:-$HOME/mpeg/datasets/manwithfruit_tracked}
GST=${GST:-$HOME/mpeg/tools/mpeg-gsc-tools_mpeg156/gsTools/build/msvc/Release/bin/gstools}
IMP=${IMP:-$HOME/mpeg/tools/mpeg-gsc-importance_mpeg156/build/gcc/Release/bin/importance-scores}
MET=${MET:-$HOME/mpeg/tools/mpeg-gsc-metrics_mpeg156/build/Release/bin/mpeg-gsc-metrics}
OUT=${OUT:-$HOME/mpeg/scratch/t9_repro}
SEQ=manwithfruit_tracked
F=81; FID=$(printf '%04d' "$F")
W=3840; H=2160            # resolucao de referencia da manwithfruit (README)
RATES=${RATES:-"r01 r02 r03 r04 r05"}
THREADS=2                 # valor do README (importancia e metrica)

mkdir -p "$OUT/frames" "$OUT/logs"
CMDS="$OUT/commands.txt"; ENV="$OUT/env.txt"

run() {  # run <tag> <cmd...>: registra o comando e roda com /usr/bin/time -v
  local tag=$1; shift
  { printf '[%s] %s\n' "$(date '+%F %T')" "$tag"; printf '%q ' "$@"; printf '\n\n'; } >> "$CMDS"
  /usr/bin/time -v -o "$OUT/logs/$tag.timev" "$@" > "$OUT/logs/$tag.log" 2>&1
}

# ---- ambiente e versoes -------------------------------------------------
{
  echo "date: $(date -Is)"; echo "host: $(hostname)"; uname -a
  echo "CONDA_PREFIX=[${CONDA_PREFIX:-}]"; echo "OMP_NUM_THREADS=[${OMP_NUM_THREADS:-}]"
  g++ --version | head -1; cmake --version | head -1; nproc; uptime
  echo "tmc2: $(git -C "$TMC2" rev-parse HEAD) $(git -C "$TMC2" describe --tags --always)"
  echo "tmc2 dirty: [$(git -C "$TMC2" status -s | tr '\n' ' ')]"
  echo "v3c-cpp-coder: $(git -C "$TMC2" submodule status)"
  echo "HM: $(git -C "$TMC2/dependencies/HM-18.0" rev-parse HEAD)"
  echo "importance: $(git -C "$(dirname "$IMP")/../../../.." rev-parse HEAD 2>/dev/null || echo ?)"
  "$IMP" --help 2>&1 | head -1 || true
  echo "metrics: $(git -C "$HOME/mpeg/tools/mpeg-gsc-metrics_mpeg156" rev-parse HEAD)"
  echo "gstools: $(git -C "$HOME/mpeg/tools/mpeg-gsc-tools_mpeg156" rev-parse HEAD)"
  for b in "$TMC2/bin/PccGs4AppEncoder" "$TMC2/bin/PccAppDecoder" "$IMP" "$MET" "$GST"; do
    echo "== $b"; md5sum "$b"; ldd "$b" | grep -E 'gomp|tbb' || echo "   (sem libgomp/tbb)"
  done
} > "$ENV" 2>&1

# ---- entrada conferida pelo .md5 oficial --------------------------------
PLY="$SEQ_DIR/plys/frame_$FID.ply"
EXP=$(grep "frame_$FID.ply" "$SEQ_DIR/${SEQ}_plys.md5" | awk '{print $1}')
GOT=$(md5sum "$PLY" | awk '{print $1}')
echo "input $PLY md5 $GOT expected $EXP" | tee -a "$ENV"
[ -n "$EXP" ] && [ "$EXP" = "$GOT" ] || { echo "MD5 DA ENTRADA NAO CONFERE"; exit 1; }
md5sum "$SEQ_DIR/colmap_data/frame_$FID/sparse/"*.bin >> "$ENV"

# ---- camera header + importancia (uma vez por quadro) -------------------
CAM="$OUT/frames/frame_$FID.camerpos.ply"
SCORES="$OUT/frames/frame_$FID.impScores.txt"
run gstools_camera "$GST" camera --input="$PLY" --output="$CAM" \
  --image="$SEQ_DIR/colmap_data/frame_$FID/sparse/images.bin" \
  --camera="$SEQ_DIR/colmap_data/frame_$FID/sparse/cameras.bin"
run importance "$IMP" --threads=$THREADS -a "$CAM" --impScore="$SCORES" --downscaleFactor=2

# ---- encode / decode / metrica por ponto ---------------------------------
cd "$TMC2"   # README: rodar da raiz do TMC2 (bin/ e cfg/)
for R in $RATES; do
  D="$OUT/1F/$SEQ/$R"; B="1F_${SEQ}_$R"
  mkdir -p "$D/plys" "$D/metrics"
  run "enc_$R" bin/PccGs4AppEncoder \
    --uncompressedDataPath="$SEQ_DIR/plys/frame_%04i.ply" \
    --configurationFolder=cfg/gs4/ \
    --config=cfg/gs4/gs-ctc-anchor.cfg \
    --config=cfg/gs4/hm-main10/rate/$R.cfg \
    --importanceScoresPath="$OUT/frames/frame_%04i.impScores.txt" \
    --startFrameNumber=$F --frameCount=1 \
    --compressedStreamPath="$D/$B.bin"
  run "dec_$R" bin/PccAppDecoder \
    --compressedStreamPath="$D/$B.bin" \
    --reconstructedDataPath="$D/plys/${B}_%04i.decoded.ply" \
    --startFrameNumber=$F --computeMetrics=0 --computeChecksum=0
  run "met_$R" "$MET" --verbose=1 --save=0 \
    --startFrame=0 --frameCount=1 --cpu=1 --threads=$THREADS \
    --useCameraPosition=1 --width=$W --height=$H \
    --source="$CAM" \
    --decode="$D/plys/${B}_$FID.decoded.ply" \
    --output="$D/metrics/${B}_$FID.decoded.ply.metric"
  md5sum "$D/$B.bin" "$D/plys/${B}_$FID.decoded.ply" >> "$OUT/md5.txt"
  stat -c '%s %n' "$D/$B.bin" >> "$OUT/sizes.txt"
done
echo "FIM $(date -Is)" | tee -a "$CMDS"
