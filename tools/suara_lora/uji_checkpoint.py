"""Buat suara uji yang sama dari model dasar dan tiap checkpoint LoRA (dipanggil latih.sh di mesin GPU)."""
import json, os
from pathlib import Path
import soundfile as sf
import torch
from voxcpm import VoxCPM

W = Path(__file__).resolve().parents[1]
D, C = W / "lora_suara", W / "contoh"
UJI = {  # tidak ada di naskah rekam, supaya yang dinilai kemampuan, bukan hafalan
    "1_narasi": "Maneh baru aja mau tidur, tapi ada yang manggil nama maneh dari dalem lemari baju.",
    "2_sunda": "Kenaha atuh sendal aing aya di luhur genteng, saha nu nalapung?",
    "3_dihijiin": "Jangan pernah you nyemil remote tipi, meskipun beuteungnyah geus kelaperan.",
    "4_teriak": "Innamaa syududuu! Itu mah lain kucing, itu teh kepala desa!",
}
acuan = json.loads((D / "acuan.json").read_text(encoding="utf-8"))
C.mkdir(exist_ok=True)
ck = sorted(p for p in (W / "keluar").glob("step_*") if any(p.glob("lora_weights.*")) and int(p.name[5:]) > 0)
for nama, lora in [("dasar", None)] + [(p.name, str(p)) for p in ck]:
    m = VoxCPM.from_pretrained(os.environ["M"], load_denoiser=False, **({"lora_weights_path": lora} if lora else {}))
    for k, teks in UJI.items():
        torch.manual_seed(7)
        wav = m.generate(text=teks, prompt_wav_path=str(D / acuan["audio"]), prompt_text=acuan["text"],
                         reference_wav_path=str(D / acuan["audio"]), cfg_value=2.0, inference_timesteps=10)
        sf.write(C / f"{k}__{nama}.wav", wav, m.tts_model.sample_rate)
    print("contoh:", nama, flush=True)
    del m; torch.cuda.empty_cache()
