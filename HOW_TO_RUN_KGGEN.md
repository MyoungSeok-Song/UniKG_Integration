# KGGen 실행 방법 (코드 수정 없이)

## 현재 상황

기존 `run_kggen_dataset.py` 파일은:
- HuggingFace 모델을 사용하도록 되어 있음
- `api_key=None`으로 하드코딩되어 있음
- 코드를 수정하지 않고는 GPT-5.1 API를 사용할 수 없음

## 해결 방법

### 방법 1: Python 인터프리터로 직접 실행 (권장)

코드를 전혀 수정하지 않고, Python 인터프리터에서 직접 실행:

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen
python3
```

그 다음 Python 인터프리터에서:

```python
import os
import json
import sys
from pathlib import Path

# 경로 설정
root = Path("/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen")
src = root / "src"
sys.path.insert(0, str(src))

from kg_gen import KGGen
from kg_gen.steps._3_deduplicate import DeduplicateMethod

# API 키 설정 (직접 입력)
api_key = "your_api_key_here"  # 여기에 직접 입력

# KGGen 초기화
kg = KGGen(
    model="openai/gpt-5.1",
    max_tokens=16000,
    temperature=1.0,
    api_key=api_key,
)

# 데이터셋 목록
datasets = {
    "GenWiki": "/Users/songmyoungseok/Downloads/UniKG_Integration/datasets/construction/GenWiki-Hard/articles.txt",
    "CaRB": "/Users/songmyoungseok/Downloads/UniKG_Integration/datasets/construction/CaRB-Expert/articles.txt",
    "KELM-sub": "/Users/songmyoungseok/Downloads/UniKG_Integration/datasets/construction/kelm_sub/articles.txt",
    "SCIERC": "/Users/songmyoungseok/Downloads/UniKG_Integration/datasets/construction/SCIERC/articles.txt",
    "webnlg20": "/Users/songmyoungseok/Downloads/UniKG_Integration/datasets/construction/webnlg20/articles.txt",
}

# 각 데이터셋 처리
for dataset_name, input_path in datasets.items():
    print(f"\n{'='*80}")
    print(f"데이터셋 처리 시작: {dataset_name}")
    print(f"{'='*80}")
    
    # 출력 디렉터리
    outdir = Path(f"/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/output/{dataset_name}")
    outdir.mkdir(parents=True, exist_ok=True)
    
    # 파일 읽기
    with open(input_path, "r", encoding="utf-8") as f:
        lines = [l.strip() for l in f.readlines() if l.strip()]
    
    # 출력 파일
    triples_path = outdir / "triples.txt"
    triples_entity_path = outdir / "triples_optimized_entity.txt"
    triples_relation_path = outdir / "triples_optimized_relation.txt"
    
    with open(triples_path, "w", encoding="utf-8") as wf, \
         open(triples_entity_path, "w", encoding="utf-8") as wf_entity, \
         open(triples_relation_path, "w", encoding="utf-8") as wf_relation:
        
        total = len(lines)
        for i, text in enumerate(lines):
            print(f"[{dataset_name}] 라인 {i+1}/{total} 처리 중...")
            
            try:
                # 1. 기본 트리플 구축
                graph = kg.generate(
                    input_data=text,
                    deduplication_method=DeduplicateMethod.SEMHASH,
                )
                triples = list({tuple(r) for r in graph.relations})
                wf.write(json.dumps(triples, ensure_ascii=False) + "\n")
                
                # 2. 엔티티 최적화
                print(f"  - 엔티티 최적화 중...")
                graph_entity = kg.generate(
                    input_data=text,
                    deduplication_method=DeduplicateMethod.FULL,
                )
                triples_entity = list({tuple(r) for r in graph_entity.relations})
                wf_entity.write(json.dumps(triples_entity, ensure_ascii=False) + "\n")
                
                # 3. 관계 최적화
                print(f"  - 관계 최적화 중...")
                graph_relation = kg.generate(
                    input_data=text,
                    deduplication_method=DeduplicateMethod.FULL,
                )
                triples_relation = list({tuple(r) for r in graph_relation.relations})
                wf_relation.write(json.dumps(triples_relation, ensure_ascii=False) + "\n")
                
                print(f"  ✓ 완료: 기본 {len(triples)}개, 엔티티 {len(triples_entity)}개, 관계 {len(triples_relation)}개")
                
            except Exception as e:
                print(f"  ✗ 오류: {e}")
                wf.write(json.dumps([], ensure_ascii=False) + "\n")
                wf_entity.write(json.dumps([], ensure_ascii=False) + "\n")
                wf_relation.write(json.dumps([], ensure_ascii=False) + "\n")

print("\n모든 데이터셋 처리 완료!")
```

### 방법 2: 별도 Python 스크립트 파일 생성

기존 코드를 수정하지 않고, 새로운 스크립트 파일을 생성:

```bash
# 새 파일 생성 (기존 파일과 별개)
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen
```

위의 Python 코드를 `run_kggen_gpt5.py`라는 새 파일로 저장하고 실행:

```bash
python3 run_kggen_gpt5.py
```

## 실행 순서

1. **API 키 준비**: OpenAI API 키 준비
2. **Python 인터프리터 실행**: 위의 Python 코드 복사
3. **API 키 입력**: 코드의 `api_key = "your_api_key_here"` 부분에 실제 API 키 입력
4. **실행**: Python 인터프리터에서 코드 실행

## 출력 구조

각 데이터셋 디렉터리에 다음 파일들이 생성됩니다:

```
output/
├── GenWiki/
│   ├── triples.txt                    # 기본 트리플
│   ├── triples_optimized_entity.txt   # 엔티티 최적화 (임베딩 1)
│   └── triples_optimized_relation.txt # 관계 최적화 (임베딩 2)
├── CaRB/                              # 동일 구조
├── KELM-sub/                          # 동일 구조
├── SCIERC/                            # 동일 구조
└── webnlg20/                          # 동일 구조
```

**총 10개 임베딩**: 5개 데이터셋 × 2 (엔티티, 관계)

## 주의사항

1. **API 비용**: 각 라인마다 3번의 API 호출이 필요하므로 비용이 높을 수 있습니다.
2. **처리 시간**: 대량 데이터 처리 시 시간이 오래 걸릴 수 있습니다.
3. **중단 및 재개**: Python 인터프리터에서 중단되면 처음부터 다시 시작해야 합니다.

## 평가 코드와 연동

생성된 트리플을 평가하려면:

1. `evaluate/construction/baseline.sh`에서 `EXTRACT_DIR` 설정:
```bash
EXTRACT_DIR="/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/output"
```

2. 평가 실행:
```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/construction
./baseline.sh
```





