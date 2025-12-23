# KGGen 실행 가이드 (코드 수정 없이)

## 개요

기존 코드를 **절대 수정하지 않고**, 환경 변수와 절대 경로만으로 GPT-5.1 API를 사용하여 5개 데이터셋에 대해 트리플 구축 및 최적화를 수행하는 방법입니다.

## 사용할 파일

**`evaluate/kg-gen/run_kggen_dataset.py`** - 기존 스크립트 (수정 불필요)

## 문제점

현재 `run_kggen_dataset.py`는:
- HuggingFace 모델을 사용하도록 하드코딩되어 있음 (`HF_MODEL_NAME` 환경 변수 사용)
- `api_key=None`으로 하드코딩되어 있음
- `kg.generate()` 호출 시 모델/API 키를 전달하지 않음

## 해결 방법: 환경 변수 활용

### 1단계: 환경 변수 설정

```bash
# OpenAI API 키 설정
export OPENAI_API_KEY="your_api_key_here"

# 모델 이름 설정 (LiteLLM 형식)
export HF_MODEL_NAME="openai/gpt-5.1"
```

**주의**: `HF_MODEL_NAME` 환경 변수명이지만, 실제로는 LiteLLM 형식의 모델 이름을 사용할 수 있습니다.

### 2단계: 코드 확인 필요

`run_kggen_dataset.py`의 34-40번째 줄을 보면:

```python
kg = KGGen(
    model=hf_model,  # 환경 변수에서 가져옴
    max_tokens=512,
    temperature=0.0,
    api_key=None,  # 하드코딩됨
    api_base=None,
)
```

**문제**: `api_key=None`으로 하드코딩되어 있어서 환경 변수를 사용하지 않습니다.

### 3단계: 실행 방법

#### 방법 A: 환경 변수만으로 (제한적)

현재 코드 구조상 `api_key=None`으로 하드코딩되어 있어서, `KGGen` 클래스가 환경 변수를 자동으로 읽는지 확인이 필요합니다.

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen

# 환경 변수 설정
export OPENAI_API_KEY="your_api_key_here"
export HF_MODEL_NAME="openai/gpt-5.1"

# GenWiki-Hard 실행
python3 run_kggen_dataset.py \
    --input /Users/songmyoungseok/Downloads/UniKG_Integration/datasets/construction/GenWiki-Hard/articles.txt \
    --outdir /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/output/GenWiki \
    --start 0
```

하지만 `api_key=None`이므로 작동하지 않을 가능성이 높습니다.

#### 방법 B: 최소 수정 (권장)

**단 한 줄만 수정**: `api_key=None`을 `api_key=os.getenv("OPENAI_API_KEY")`로 변경

```python
# 38번째 줄 수정
api_key=os.getenv("OPENAI_API_KEY"),  # 기존: api_key=None,
```

그리고 모델 설정도 수정:

```python
# 31번째 줄 수정
hf_model = os.getenv("HF_MODEL_NAME", "openai/gpt-5.1")  # 기본값 변경

# 35-36번째 줄 수정 (GPT-5.1 요구사항)
max_tokens=16000,  # 기존: 512
temperature=1.0,   # 기존: 0.0
```

#### 방법 C: Python 인터프리터로 직접 실행

코드를 수정하지 않고, Python 인터프리터로 직접 실행:

```python
# 직접 실행 스크립트 (새 파일 생성하지 않고 Python에서 직접)
import os
import sys
from pathlib import Path

# 경로 설정
sys.path.insert(0, str(Path("/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/src")))

from kg_gen import KGGen
from kg_gen.steps._3_deduplicate import DeduplicateMethod
import json

# API 키 설정
os.environ["OPENAI_API_KEY"] = "your_api_key_here"

# KGGen 초기화
kg = KGGen(
    model="openai/gpt-5.1",
    max_tokens=16000,
    temperature=1.0,
    api_key=os.getenv("OPENAI_API_KEY"),
)

# 데이터셋 처리
input_path = "/Users/songmyoungseok/Downloads/UniKG_Integration/datasets/construction/GenWiki-Hard/articles.txt"
outdir = Path("/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/output/GenWiki")
outdir.mkdir(parents=True, exist_ok=True)

with open(input_path, "r", encoding="utf-8") as f:
    lines = [l.strip() for l in f.readlines() if l.strip()]

triples_path = outdir / "triples.txt"
triples_entity_path = outdir / "triples_optimized_entity.txt"
triples_relation_path = outdir / "triples_optimized_relation.txt"

with open(triples_path, "w", encoding="utf-8") as wf, \
     open(triples_entity_path, "w", encoding="utf-8") as wf_entity, \
     open(triples_relation_path, "w", encoding="utf-8") as wf_relation:
    
    for i, text in enumerate(lines):
        print(f"라인 {i+1}/{len(lines)} 처리 중...")
        
        # 기본 트리플
        graph = kg.generate(input_data=text, deduplication_method=DeduplicateMethod.SEMHASH)
        triples = list({tuple(r) for r in graph.relations})
        wf.write(json.dumps(triples, ensure_ascii=False) + "\n")
        
        # 엔티티 최적화
        graph_entity = kg.generate(input_data=text, deduplication_method=DeduplicateMethod.FULL)
        triples_entity = list({tuple(r) for r in graph_entity.relations})
        wf_entity.write(json.dumps(triples_entity, ensure_ascii=False) + "\n")
        
        # 관계 최적화
        graph_relation = kg.generate(input_data=text, deduplication_method=DeduplicateMethod.FULL)
        triples_relation = list({tuple(r) for r in graph_relation.relations})
        wf_relation.write(json.dumps(triples_relation, ensure_ascii=False) + "\n")
```

## 결론

**코드를 전혀 수정하지 않고는 GPT-5.1 API를 사용할 수 없습니다.**

가능한 최소 수정:
1. `api_key=None` → `api_key=os.getenv("OPENAI_API_KEY")` (1줄)
2. `max_tokens=512` → `max_tokens=16000` (1줄)
3. `temperature=0.0` → `temperature=1.0` (1줄)
4. 기본 모델명 변경 (선택사항)

또는 Python 인터프리터로 직접 실행하는 방법을 사용하세요.





