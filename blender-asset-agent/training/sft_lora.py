"""QLoRA supervised fine-tuning of an open-weight coder model on the agent's SFT data.

STATUS: TEMPLATE, NOT RUN IN THIS PROJECT YET. It needs an NVIDIA GPU (≈16–24 GB VRAM for a 7B model with QLoRA),
e.g. a rented cloud GPU, Kaggle or Colab. The Hugging Face libraries change often: if a keyword argument errors,
check the current TRL/PEFT docs for its new name (for example `max_seq_length` became `max_length` in newer TRL).

Setup on the GPU machine (Linux):
    pip install "torch" "transformers" "datasets" "peft" "trl" "bitsandbytes" "accelerate"
    python training/build_sft_dataset.py              # or copy training/data/ from your PC
    python training/sft_lora.py --base Qwen/Qwen2.5-Coder-7B-Instruct --out training/out/qwen7b-am3d-lora

Afterwards: evaluate with benchmark/run_benchmark.py (serve the merged model via Ollama or vLLM) and compare with
the base model on the SAME benchmark. Only keep the adapter if it is measurably better."""
import argparse

import torch
from datasets import load_dataset
from peft import LoraConfig
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from trl import SFTConfig, SFTTrainer


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="Qwen/Qwen2.5-Coder-7B-Instruct", help="HF model id (check its license)")
    ap.add_argument("--train", default="training/data/sft_train.jsonl")
    ap.add_argument("--val", default="training/data/sft_val.jsonl")
    ap.add_argument("--out", default="training/out/lora")
    ap.add_argument("--epochs", type=float, default=2.0)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--max-len", type=int, default=6144, help="system prompt + DSL reference + code is long")
    a = ap.parse_args()

    tok = AutoTokenizer.from_pretrained(a.base)
    model = AutoModelForCausalLM.from_pretrained(
        a.base, device_map="auto", torch_dtype=torch.bfloat16,
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                               bnb_4bit_compute_dtype=torch.bfloat16))
    data = load_dataset("json", data_files={"train": a.train, "validation": a.val})

    lora = LoraConfig(r=a.rank, lora_alpha=2 * a.rank, lora_dropout=0.05, task_type="CAUSAL_LM",
                      target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
    cfg = SFTConfig(output_dir=a.out, num_train_epochs=a.epochs, learning_rate=a.lr, lr_scheduler_type="cosine",
                    warmup_ratio=0.05, per_device_train_batch_size=1, gradient_accumulation_steps=8,
                    gradient_checkpointing=True, bf16=True, logging_steps=10, eval_strategy="epoch",
                    save_strategy="epoch", max_length=a.max_len, report_to="none")
    trainer = SFTTrainer(model=model, args=cfg, train_dataset=data["train"], eval_dataset=data["validation"],
                         processing_class=tok, peft_config=lora)
    trainer.train()
    trainer.save_model(a.out)
    print("Saved LoRA adapter to", a.out)
    print("Next: merge the adapter into the base model, convert to GGUF (llama.cpp convert_hf_to_gguf.py), "
          "quantize (e.g. Q4_K_M), create an Ollama Modelfile, then run benchmark/run_benchmark.py.")


if __name__ == "__main__":
    main()
