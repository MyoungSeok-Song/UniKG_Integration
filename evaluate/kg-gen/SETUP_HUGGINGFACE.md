# Hugging Face 설정 가이드

Llama-3.1-8B-Instruct 모델을 사용하기 위한 설정 방법입니다.

## 방법 1: 토큰 없이 실행 (대부분의 경우)

**Llama-3.1-8B-Instruct는 공개 모델**이므로 토큰 없이도 다운로드 가능합니다.

```bash
cd evaluate/kg-gen
python llama_pipeline.py
```

첫 실행 시 자동으로 모델이 다운로드됩니다 (~16GB).

## 방법 2: Hugging Face 토큰 설정 (필요한 경우)

일부 모델이나 제한된 모델의 경우 토큰이 필요할 수 있습니다.

### 2-1. 토큰 발급

1. [Hugging Face](https://huggingface.co/)에 가입/로그인
2. [Settings > Access Tokens](https://huggingface.co/settings/tokens)에서 토큰 생성
3. "Read" 권한으로 생성

### 2-2. 환경 변수로 설정

```bash
# zsh (맥북 기본)
export HF_TOKEN="your_token_here"

# 또는
export HUGGINGFACE_HUB_TOKEN="your_token_here"

# 영구적으로 설정하려면 ~/.zshrc에 추가
echo 'export HF_TOKEN="your_token_here"' >> ~/.zshrc
source ~/.zshrc
```

### 2-3. 실행

```bash
cd evaluate/kg-gen
python llama_pipeline.py
```

## 방법 3: Python 코드로 로그인

```python
from huggingface_hub import login

login(token="your_token_here")
```

## 모델 다운로드 위치

모델은 다음 위치에 캐시됩니다:

```bash
~/.cache/huggingface/hub/models--meta-llama--Llama-3.1-8B-Instruct/
```

## 문제 해결

### "401 Unauthorized" 에러
- Hugging Face 토큰이 필요한 경우입니다
- 방법 2를 따라 토큰을 설정하세요

### "Model not found" 에러
- 모델 이름 확인: `meta-llama/Llama-3.1-8B-Instruct`
- 인터넷 연결 확인

### 다운로드 속도가 느림
- Hugging Face 미러 사용 고려
- 또는 미리 다운로드:
  ```python
  from transformers import AutoModelForCausalLM
  AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.1-8B-Instruct")
  ```

## 참고

- 대부분의 경우 **토큰 없이도 작동**합니다
- 문제가 발생하면 토큰을 설정해보세요
- 모델 크기: 약 16GB (디스크 공간 확인)


