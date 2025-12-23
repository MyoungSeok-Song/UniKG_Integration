# Llama-3.1-8B KG Extraction Pipeline

llama.py 스타일로 구성된 지식 그래프 추출 파이프라인입니다.
transformers + MPS (Apple Silicon GPU)를 사용하여 맥북에서도 실행 가능합니다.

## 특징

- **llama.py 스타일**:** 성능 최적화를 위한 프롬프트 구성 및 배치 처리
- **transformers + MPS**: Apple Silicon GPU 지원 (맥북 M4 Pro 등)
- **5개 데이터셋 지원**: CaRB, GenWiki, KELM-sub, SCIERC, webnlg20
- **2가지 모드**: None (SEMHASH만), FULL (SEMHASH + LLM dedup)

## 요구사항

```bash
pip install torch transformers sentence-transformers scikit-learn rank-bm25 semhash tqdm
```

## 사용법

### 기본 실행 (모든 데이터셋, 모든 모드)

```bash
cd evaluate/kg-gen
python llama_pipeline.py
```

### 특정 데이터셋만 처리

```bash
python llama_pipeline.py --datasets CaRB GenWiki
```

### 특정 모드만 처리

```bash
python llama_pipeline.py --modes full
```

### 배치 크기 조정 (MPS 메모리에 따라)

```bash
python llama_pipeline.py --batch-size 1
```

### 전체 옵션

```bash
python llama_pipeline.py \
    --datasets CaRB GenWiki KELM-sub SCIERC webnlg20 \
    --modes none full \
    --model meta-llama/Llama-3.1-8B-Instruct \
    --batch-size 2
```

## 데이터셋 형식

각 데이터셋 폴더에 다음 중 하나가 있어야 합니다:

1. **input.txt**: 텍스트 파일 (라인별로 하나의 문서)
2. **\*.jsonl**: JSONL 파일 (각 라인에 `{"text": "..."}` 형식)
3. **\*.txt**: 기타 텍스트 파일 (triples.txt 제외)

예시:
```
CaRB/
  input.txt  # 또는 data.jsonl
GenWiki/
  input.txt
...
```

## 출력 형식

```
llama_output/
├── CaRB/
│   ├── llama-3.1-8b-none/
│   │   ├── graphs/
│   │   │   ├── graph_000000.json
│   │   │   └── ...
│   │   └── triples.txt
│   └── llama-3.1-8b-full/
│       ├── graphs/
│       └── triples.txt
├── GenWiki/
│   └── ...
└── ...
```

각 `graph_*.json` 파일 형식:
```json
{
  "entities": ["entity1", "entity2", ...],
  "relations": [
    ["subject", "predicate", "object"],
    ...
  ],
  "edges": ["predicate1", "predicate2", ...]
}
```

`triples.txt` 형식:
```
[["subject", "predicate", "object"], ...]
[["subject2", "predicate2", "object2"], ...]
```

## 모드 설명

### None 모드
- SEMHASH 기반 중복 제거만 수행
- 빠르지만 정확도는 낮을 수 있음

### FULL 모드
- SEMHASH 먼저 적용
- KMeans 클러스터링
- LLM 기반 중복 제거 (각 클러스터마다)
- 느리지만 정확도 높음

## 성능 최적화

- **배치 크기**: MPS 메모리에 따라 조정 (기본값: 2)
- **모델 로딩**: 한 번만 로드하고 재사용
- **배치 추론**: 가능한 경우 배치로 처리

## 주의사항

1. **메모리**: Llama-3.1-8B는 약 16GB 메모리 필요 (M4 Pro 24GB면 충분)
2. **속도**: MPS는 CUDA보다 느릴 수 있음
3. **데이터셋**: 원본 텍스트 파일이 필요함 (triples.txt만으로는 불가)

## 문제 해결

### "No input text found" 에러
- 데이터셋 폴더에 `input.txt` 또는 `*.jsonl` 파일이 있는지 확인
- 파일 형식이 올바른지 확인

### 메모리 부족
- `--batch-size 1`로 줄이기
- 모델을 CPU로 실행 (자동으로 fallback)

### 느린 속도
- 배치 크기 조정
- FULL 모드 대신 None 모드 사용
- 서버(CUDA GPU)에서 실행 고려


