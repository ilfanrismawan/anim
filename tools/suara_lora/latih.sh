#!/usr/bin/env bash
# Dijalankan DI MESIN GPU (Ubuntu 22.04, NVIDIA 24 GB): bash suara_lora/latih.sh
# Butuh lora_suara/ (hasil siapkan.py) di sebelah folder suara_lora/. Keluaran: keluar/ (checkpoint) dan contoh/ (WAV uji).
set -euo pipefail
cd "$(dirname "$0")/.."
W="$PWD"; D="$W/lora_suara"; K="$W/keluar"; V="$W/VoxCPM"
KOMIT=300e4260b509066151d623dc9c0aa922cf82232b   # versi yang sudah dibaca saat paket ini dibuat (29 Des 2026)
[ -s "$D/train.jsonl" ] || { echo "Tidak ada $D/train.jsonl"; exit 1; }
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
export DEBIAN_FRONTEND=noninteractive HF_HOME="$W/hf"
command -v ffmpeg >/dev/null && command -v git >/dev/null && python3 -m venv --help >/dev/null 2>&1 && dpkg -s python3-venv >/dev/null 2>&1 \
  || { apt-get update -qq; apt-get install -y -qq git ffmpeg libsndfile1 python3-venv python3-pip; }
[ -d "$V" ] || git clone -q https://github.com/OpenBMB/VoxCPM.git "$V"
git -C "$V" checkout -q "$KOMIT"
[ -d "$W/venv" ] || python3 -m venv "$W/venv"
. "$W/venv/bin/activate"
pip install -q -U pip && pip install -q -e "$V" tensorboardX
python -c "import torch; assert torch.cuda.is_available(), 'CUDA tidak terlihat'; print('torch', torch.__version__)"
M=$(python -c "from huggingface_hub import snapshot_download as s; print(s('openbmb/VoxCPM2'))")
sed -e "s#__MODEL__#$M#; s#__DATA__#$D#; s#__KELUAR__#$K#" "$W/suara_lora/lora_suara.yaml" > "$W/lora_terisi.yaml"
[ -s "$D/val.jsonl" ] || sed -i '/^val_manifest/d' "$W/lora_terisi.yaml"
(cd "$V" && python scripts/train_voxcpm_finetune.py --config_path "$W/lora_terisi.yaml")
M="$M" python "$W/suara_lora/uji_checkpoint.py"
tar -cf "$W/lora_hasil.tar" -C "$W" contoh $(cd "$W" && find keluar -path keluar/latest -prune -o \( -name 'lora_weights.*' -o -name lora_config.json -o -name train.log \) -print)
echo "SELESAI: unduh $W/lora_hasil.tar, lalu HAPUS instance GPU-nya."
