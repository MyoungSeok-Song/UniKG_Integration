# KGGen 실행 가이드 (기존 코드 사용)

## 개요

기존 프로젝트 코드를 수정하지 않고 GPT-5.1 API로 5개 데이터셋에 대해 트리플 구축 및 최적화를 수행하는 방법입니다.

## 사용할 파일

**`evaluate/kg-gen/run_kggen_dataset.py`** - 기존 데이터셋 처리 스크립트 (수정 불필요)

## 실행 방법

### 1단계: API 키 설정

환경 변수로 설정:
```bash
export OPENAI_API_KEY="your_api_key_here"
```

또는 `.env` 파일 생성:
```bash
echo "OPENAI_API_KEY=your_api_key_here" > .env
```

### 2단계: 기본 트리플 구축

각 데이터셋의 `articles.txt` 파일을 입력으로 사용합니다.

#### GenWiki-Hard
```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen

python3 run_kggen_dataset.py \
    --input ../../datasets/construction/GenWiki-Hard/articles.txt \
    --outdir output/GenWiki \
    --start 0
```

**주의**: 기존 코드는 HuggingFace 모델을 사용하도록 되어 있으므로, `kg.generate()` 호출 시 모델과 API 키를 전달해야 합니다. 하지만 코드를 수정하지 않고는 GPT-5.1을 사용할 수 없습니다.

## 문제점

기존 `run_kggen_dataset.py`는:
- HuggingFace 모델을 사용하도록 하드코딩되어 있음
- `kg.generate()` 호출 시 모델이나 API 키를 전달하지 않음

## 해결 방법

### 방법 1: 환경 변수 활용 (코드 수정 최소화)

`run_kggen_dataset.py`의 `kg.generate()` 호출 부분만 수정하여 모델과 API 키를 전달:

```python
# 기존 (52-54번째 줄)
graph = kg.generate(
    input_data=text,
)

# 수정 (모델과 API 키 전달)
graph = kg.generate(
    input_data=text,
    model="openai/gpt-5.1",
    api_key=os.getenv("OPENAI_API_KEY"),
    temperature=1.0,
    max_tokens=16000,
)
```

하지만 사용자가 코드 변경을 원하지 않으므로, 이 방법은 사용할 수 없습니다.

### 방법 2: Python 스크립트로 직접 실행

기존 코드를 사용하지 않고, Python 스크립트를 직접 작성하여 실행:

```python
# run_kggen_custom.py (새 파일 생성)
import os
import json
from pathlib import Path
import sys

# 경로 설정
root = Path(__file__).resolve().parent
src = root / "src"
if str(src) not in sys.path:
    sys.path.insert(0, str(src))

from kg_gen import KGGen
from kg_gen.steps._3_deduplicate import DeduplicateMethod

# API 키 설정
api_key = os.getenv("OPENAI_API_KEY")  # 또는 직접 입력

# 데이터셋 경로
datasets = {
    "GenWiki": "../../datasets/construction/GenWiki-Hard/articles.txt",
    "CaRB": "../../datasets/construction/CaRB-Expert/articles.txt",
    "KELM-sub": "../../datasets/construction/kelm_sub/articles.txt",
    "SCIERC": "../../datasets/construction/SCIERC/articles.txt",
    "webnlg20": "../../datasets/construction/webnlg20/articles.txt",
}

# KGGen 초기화
kg = KGGen(
    model="openai/gpt-5.1",
    max_tokens=16000,
    temperature=1.0,
    api_key=api_key,
)

# 각 데이터셋 처리
for dataset_name, input_path in datasets.items():
    print(f"\n처리 중: {dataset_name}")
    
    # 파일 읽기
    with open(input_path, "r", encoding="utf-8") as f:
        lines = [l.strip() for l in f.readlines() if l.strip()]
    
    # 출력 디렉터리
    outdir = Path(f"output/{dataset_name}")
    outdir.mkdir(parents=True, exist_ok=True)
    
    # 출력 파일
    triples_path = outdir / "triples.txt"
    triples_entity_path = outdir / "triples_optimized_entity.txt"
    triples_relation_path = outdir / "triples_optimized_relation.txt"
    
    with open(triples_path, "w", encoding="utf-8") as wf, \
         open(triples_entity_path, "w", encoding="utf-8") as wf_entity, \
         open(triples_relation_path, "w", encoding="utf-8") as wf_relation:
        
        for i, text in enumerate(lines):
            print(f"  라인 {i+1}/{len(lines)} 처리 중...")
            
            try:
                # 기본 트리플
                graph = kg.generate(
                    input_data=text,
                    deduplication_method=DeduplicateMethod.SEMHASH,
                )
                triples = list({tuple(r) for r in graph.relations})
                wf.write(json.dumps(triples, ensure_ascii=False) + "\n")
                
                # 엔티티 최적화
                graph_entity = kg.generate(
                    input_data=text,
                    deduplication_method=DeduplicateMethod.FULL,
                )
                triples_entity = list({tuple(r) for r in graph_entity.relations})
                wf_entity.write(json.dumps(triples_entity, ensure_ascii=False) + "\n")
                
                # 관계 최적화
                graph_relation = kg.generate(
                    input_data=text,
                    deduplication_method=DeduplicateMethod.FULL,
                )
                triples_relation = list({tuple(r) for r in graph_relation.relations})
                wf_relation.write(json.dumps(triples_relation, ensure_ascii=False) + "\n")
                
            except Exception as e:
                print(f"  오류: {e}")
                wf.write(json.dumps([], ensure_ascii=False) + "\n")
                wf_entity.write(json.dumps([], ensure_ascii=False) + "\n")
                wf_relation.write(json.dumps([], ensure_ascii=False) + "\n")
```

## 결론

**기존 코드를 수정하지 않고는 GPT-5.1 API를 사용할 수 없습니다.**

가능한 옵션:
1. **최소한의 수정**: `kg.generate()` 호출 부분만 수정 (모델, API 키 전달)
2. **새 스크립트 작성**: 위의 `run_kggen_custom.py` 예시처럼 새 파일 생성
3. **환경 변수 활용**: 코드에서 `os.getenv("OPENAI_API_KEY")`를 사용하도록 이미 되어 있다면, 환경 변수만 설정

어떤 방법을 선호하시나요?





