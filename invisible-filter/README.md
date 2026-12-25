# 안 보이는 필터 실험 1

Stable Diffusion의 VAE(그림을 읽는 부분)를 상대로 픽셀을 최대 ±4, ±8 (255단계)만 바꿔 본 실험입니다.
AI 학습(LoRA 등)을 실제로 방해하는지는 **검증하지 않았습니다**.

- `make_filter.py`: 필터 생성, `evaluate.py`: 측정, `result.png`: 결과 비교
- 실행: `pip install torch diffusers transformers safetensors pillow scikit-image` 후 이 폴더에서 `python make_filter.py && python evaluate.py`
- 조건: 256px 이미지 2장, CPU, 36단계

값은 AI가 읽은 결과의 변화량(클수록 많이 바뀜)이며, 괄호는 같은 세기의 무작위 노이즈입니다. 순서는 일러스트 / 사진, 세기 ±4.

| 조건 | SD VAE | SDXL VAE (필터 제작에 쓰지 않은 모델) |
|---|---|---|
| 그대로 | 1.02 (0.63) / 0.66 (0.26) | 0.96 (0.78) / 0.47 (0.33) |
| 60% 축소 + JPEG 60 | 0.58 (0.35) / 0.35 (0.21) | 0.87 (0.61) / 0.41 (0.35) |
| 노이즈 제거 | 0.41 (0.18) / 0.42 (0.09) | 0.65 (0.51) / 0.33 (0.23) |
