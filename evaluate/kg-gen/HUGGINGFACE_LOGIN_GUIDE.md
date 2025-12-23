# Hugging Face 로그인 가이드 (Llama 모델 접근)

Llama-3.1-8B-Instruct는 **gated 모델**이므로 접근 권한이 필요합니다.

## 1단계: Hugging Face 계정 및 모델 접근 권한

1. **Hugging Face 가입/로그인**
   - https://huggingface.co/join

2. **Llama 모델 접근 요청**
   - https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct 방문
   - "Agree and access repository" 버튼 클릭
   - 약관 동의 및 접근 요청

3. **토큰 생성**
   - https://huggingface.co/settings/tokens
   - "New token" 클릭
   - 이름: `llama-access` (임의)
   - 권한: **Read** 선택
   - 토큰 복사 (한 번만 표시됨!)

## 2단계: 토큰 설정

### 방법 A: 환경 변수 (권장)

```bash
# 터미널에서 실행 (현재 세션만)
export HF_TOKEN="your_token_here"

# 영구 설정 (추천)
echo 'export HF_TOKEN="your_token_here"' >> ~/.zshrc
source ~/.zshrc
```

### 방법 B: 코드에서 직접 설정

`llama_pipeline.py` 실행 전에:

```python
import os
os.environ["HF_TOKEN"] = "your_token_here"
```

## 3단계: 실행

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen
python3 llama_pipeline.py --datasets CaRB --modes none
```

## 대안: 공개 모델 사용

Llama 접근이 어려우면 다른 모델 사용 가능:

### 옵션 1: Llama 3.2 (공개)
```bash
python3 llama_pipeline.py --model meta-llama/Llama-3.2-3B-Instruct --datasets CaRB --modes none
```

### 옵션 2: Mistral (공개)
```bash
python3 llama_pipeline.py --model mistralai/Mistral-7B-Instruct-v0.2 --datasets CaRB --modes none
```

### 옵션 3: Qwen (공개)
```bash
python3 llama_pipeline.py --model Qwen/Qwen2.5-7B-Instruct --datasets CaRB --modes none
```

## 확인

토큰이 제대로 설정되었는지 확인:

```bash
echo $HF_TOKEN
```

토큰이 출력되면 설정 완료!


