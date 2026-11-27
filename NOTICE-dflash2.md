# inkling2-dflash2-Q8_0.gguf

A modified copy of `model.safetensors` of [incoai/Inkling-2-Mini-DFlash2](https://huggingface.co/incoai/Inkling-2-Mini-DFlash2)
(Inco AI and z-lab, Apache License 2.0; SHA-256 `217980ab00d116693fa5946df7bbfd967caf5fac1f529afd541fbd470ddb54ee`).

Changes (made 2026-11-27, `scripts/2b-make-dflash2.sh` repeats them):
- converted to GGUF with llama.cpp b12777's `convert_hf_to_gguf.py` at Q8_0 (the norms, convolution bases and biases
  stay F32), with the target layer ids written as in the checkpoint;
- the tokenizer metadata replaced by the 200,058-token vocabulary of ISTA-DASLab's `dspark-Inkling-2-Mini-Q8_0.gguf`
  (Inkling-2-Mini's real vocabulary; the converter took the 201,024 padded entries);
- the selector's predecessor and successor codebooks cut to their first 200,058 rows (the padding tokens' rows);
- `token_embd_norm.weight` (Inkling-2-Mini's embedding norm, from the same DSpark file) added.

No other weight was changed. Licensed under the Apache License 2.0 (https://www.apache.org/licenses/LICENSE-2.0).
