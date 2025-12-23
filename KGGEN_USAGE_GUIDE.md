# KGGen GPT-5.1 사용 가이드

## 개요

이 가이드는 KGGen을 사용하여 GPT-5.1 API로 5개 데이터셋에 대해 트리플 구축과 최적화(엔티티, 관계)를 수행하는 방법을 설명합니다.

## 목표

- **5개 데이터셋**: GenWiki-Hard, CaRB-Expert, kelm_sub, SCIERC, webnlg20
- **각 데이터셋에 대해**:
  1. 기본 트리플 구축
  2. 엔티티 최적화 (deduplication)
  3. 관계 최적화 (deduplication)
- **총 10개 임베딩**: 5개 데이터셋 × 2 (엔티티, 관계)

## 사전 준비

### 1. 의존성 설치

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen
pip install -e .
```

필요한 패키지가 자동으로 설치됩니다.

### 2. API 키 설정

`.env` 파일을 프로젝트 루트에 생성하거나 환경 변수로 설정:

```bash
export OPENAI_API_KEY="your_openai_api_key_here"
```

또는 `.env` 파일:
```
OPENAI_API_KEY=your_openai_api_key_here
```

## 실행 방법

### 기본 실행 (모든 데이터셋)

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen
python3 run_kggen_gpt5.1.py
```

### 특정 데이터셋만 실행

```bash
python3 run_kggen_gpt5.1.py --datasets GenWiki-Hard CaRB-Expert
```

### 시작 라인 지정 (중단된 작업 재개)

```bash
python3 run_kggen_gpt5.1.py --start 100
```

### 출력 디렉터리 변경

```bash
python3 run_kggen_gpt5.1.py \
    --output-dir /path/to/custom/output
```

### API 키 직접 지정

```bash
python3 run_kggen_gpt5.1.py --api-key sk-...
```

## 출력 구조

실행 후 다음 구조로 파일이 생성됩니다:

```
output/
├── GenWiki/
│   ├── triples.txt                    # 기본 트리플
│   ├── triples_optimized_entity.txt   # 엔티티 최적화 트리플
│   ├── triples_optimized_relation.txt # 관계 최적화 트리플
│   ├── graphs/                        # 기본 그래프 JSON 파일들
│   └── optimized/                     # 최적화된 그래프 JSON 파일들
│       ├── graph_entity_000000.json
│       └── graph_relation_000000.json
├── CaRB/
│   └── ...
├── KELM-sub/
│   └── ...
├── SCIERC/
│   └── ...
└── webnlg20/
    └── ...
```

## 파일 형식

### triples.txt 형식

각 라인은 JSON 형식의 트리플 리스트입니다:

```json
[["entity1", "relation1", "entity2"], ["entity3", "relation2", "entity4"]]
[["entity5", "relation3", "entity6"]]
```

### 그래프 JSON 형식

```json
{
  "entities": ["entity1", "entity2", ...],
  "relations": [["entity1", "relation1", "entity2"], ...],
  "edges": ["relation1", "relation2", ...],
  "entity_clusters": {
    "cluster_key": ["entity1", "entity2", ...]
  },
  "edge_clusters": {
    "cluster_key": ["relation1", "relation2", ...]
  }
}
```

## 처리 과정

각 데이터셋의 각 라인(텍스트)에 대해:

1. **기본 트리플 구축**
   - KGGen으로 엔티티와 관계 추출
   - SEMHASH 방식으로 기본 중복 제거
   - `triples.txt`에 저장

2. **엔티티 최적화**
   - FULL deduplication 방식 사용
   - 엔티티 클러스터링 및 중복 제거
   - `triples_optimized_entity.txt`에 저장

3. **관계 최적화**
   - FULL deduplication 방식 사용
   - 관계 클러스터링 및 중복 제거
   - `triples_optimized_relation.txt`에 저장

## 평가 코드와 연동

생성된 트리플 파일을 평가 코드에서 사용하려면:

### 1. 평가 스크립트 경로 수정

`evaluate/construction/baseline.sh`에서:

```bash
EXTRACT_DIR="/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/output"
```

### 2. 평가 실행

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/construction
./baseline.sh
```

## 주의사항

1. **API 비용**: GPT-5.1 API 사용 시 비용이 발생합니다. 대량 데이터 처리 전에 비용을 확인하세요.

2. **처리 시간**: 각 라인마다 3번의 API 호출(기본 + 엔티티 최적화 + 관계 최적화)이 필요하므로 시간이 오래 걸릴 수 있습니다.

3. **중단 및 재개**: `--start` 옵션을 사용하여 중단된 지점부터 재개할 수 있습니다.

4. **에러 처리**: 개별 라인 처리 중 오류가 발생해도 다음 라인 처리를 계속합니다. 빈 리스트가 저장되어 라인 수는 일치합니다.

## 문제 해결

### API 키 오류
```
ValueError: OpenAI API 키가 필요합니다.
```
→ `.env` 파일 또는 환경 변수에 `OPENAI_API_KEY` 설정 확인

### 모듈 import 오류
```
ModuleNotFoundError: No module named 'kg_gen'
```
→ `pip install -e .` 명령으로 패키지 설치 확인

### 경로 오류
```
FileNotFoundError: [Errno 2] No such file or directory
```
→ `--dataset-dir`와 `--output-dir` 경로 확인

## 추가 정보

- KGGen 공식 문서: `evaluate/kg-gen/README.md`
- 평가 코드 문서: `evaluate/construction/README.md`
- 설정 가이드: `SETUP_GUIDE.md`





