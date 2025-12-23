# MINE-2 평가를 위한 다양한 방법론 통합 가이드

이 가이드는 팀원들이 EDC, GraphJudge, RAKG 등 다양한 방법론으로 생성한 트리플을 MINE-2 평가 시스템에서 사용할 수 있도록 포맷을 통일하는 방법을 안내합니다.

## 📋 목차

1. [MINE-2 평가 시스템이 기대하는 포맷](#mine-2-평가-시스템이-기대하는-포맷)
2. [각 방법론별 출력 포맷](#각-방법론별-출력-포맷)
3. [포맷 변환 방법](#포맷-변환-방법)
4. [디렉터리 구조](#디렉터리-구조)
5. [평가 실행 방법](#평가-실행-방법)

---

## MINE-2 평가 시스템이 기대하는 포맷

MINE-2 평가는 **WikiQA 데이터셋의 각 기사별로** 지식 그래프를 필요로 합니다.

### 1. 개별 KG JSON 파일 (권장)

**경로:** `data/wiki_qa/kgs/{기사제목}.json`

**포맷:**
```json
{
  "entities": ["entity1", "entity2", "entity3", ...],
  "edges": ["relation1", "relation2", ...],
  "relations": [
    ["entity1", "relation1", "entity2"],
    ["entity2", "relation2", "entity3"],
    ...
  ],
  "entity_clusters": null,
  "edge_clusters": null
}
```

**특징:**
- `entities`: 모든 엔티티의 집합 (set)
- `edges`: 모든 관계(relation)의 집합 (set)
- `relations`: 트리플 리스트 (각 트리플은 `[subject, predicate, object]` 형식)
- `entity_clusters`, `edge_clusters`: 선택사항 (null 가능)

### 2. 통합 triples.txt 파일 (대안)

**경로:** `data/wiki_qa/kgs/triples.txt`

**포맷:** 각 라인은 하나의 기사에 대한 트리플 리스트 (JSON 배열)
```json
[["entity1", "relation1", "entity2"], ["entity3", "relation2", "entity4"]]
[["entity5", "relation3", "entity6"]]
```

**주의사항:**
- 각 라인은 하나의 기사에 해당
- 라인 순서는 `test_clean.csv` 또는 `test_clean_2.csv`의 기사 순서와 일치해야 함

---

## 각 방법론별 출력 포맷

### 1. KGGen

**출력 형식:**
- 개별 JSON 파일: `{기사제목}.json` (Graph 모델 형식)
- 통합 파일: `triples.txt` (각 라인마다 JSON 배열)

**예시:**
```json
// {기사제목}.json
{
  "entities": ["Lolita", "Stanley Kubrick", "Vladimir Nabokov"],
  "edges": ["directed by", "written by"],
  "relations": [
    ["Lolita (1962 film)", "directed by", "Stanley Kubrick"],
    ["Lolita (1962 film)", "based on", "Lolita (novel)"]
  ]
}
```

### 2. GraphJudge

**출력 형식:**
- 각 기사별로 `[['subj', 'pred', 'obj'], ...]` 형식의 리스트
- 파일 형식: 텍스트 파일 또는 JSON 파일

**예시:**
```python
[
  ["Lolita (1962 film)", "directed by", "Stanley Kubrick"],
  ["Lolita (1962 film)", "based on", "Lolita (novel)"]
]
```

### 3. EDC

**출력 형식:**
- 라인별 파이썬 리스트 문자열
- 각 라인은 하나의 기사에 대한 트리플 리스트

**예시:**
```
[['Lolita (1962 film)', 'directed by', 'Stanley Kubrick'], ['Lolita (1962 film)', 'based on', 'Lolita (novel)']]
[['Apple Inc.', 'founded by', 'Steve Jobs'], ['Apple Inc.', 'headquarters', 'Cupertino']]
```

### 4. RAKG (또는 기타 방법론)

**출력 형식:**
- 방법론에 따라 다를 수 있음
- 일반적으로 트리플 리스트 형식

**예시:**
```json
{
  "triples": [
    {"subject": "Lolita (1962 film)", "predicate": "directed by", "object": "Stanley Kubrick"},
    {"subject": "Lolita (1962 film)", "predicate": "based on", "object": "Lolita (novel)"}
  ]
}
```

---

## 포맷 변환 방법

### 자동 변환 스크립트 사용

**스크립트 위치:** `evaluate/kg-gen/experiments/wikiqa/convert_to_mine2_format.py`

**사용법:**

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/experiments/wikiqa

# GraphJudge 출력을 MINE-2 포맷으로 변환
python convert_to_mine2_format.py \
    --input-dir /path/to/graphjudge/output \
    --method graphjudge \
    --output-dir data/wiki_qa/kgs_graphjudge

# EDC 출력을 MINE-2 포맷으로 변환
python convert_to_mine2_format.py \
    --input-dir /path/to/edc/output \
    --method edc \
    --output-dir data/wiki_qa/kgs_edc

# RAKG 출력을 MINE-2 포맷으로 변환
python convert_to_mine2_format.py \
    --input-dir /path/to/rakg/output \
    --method rakg \
    --output-dir data/wiki_qa/kgs_rakg
```

### 수동 변환 가이드

#### 1. GraphJudge → MINE-2 포맷

**입력:** GraphJudge가 생성한 트리플 리스트
```python
triples = [
  ["Lolita (1962 film)", "directed by", "Stanley Kubrick"],
  ["Lolita (1962 film)", "based on", "Lolita (novel)"]
]
```

**변환 코드:**
```python
import json

def convert_graphjudge_to_mine2(triples, article_title):
    # 엔티티 추출
    entities = set()
    edges = set()
    
    for s, p, o in triples:
        entities.add(s)
        entities.add(o)
        edges.add(p)
    
    # MINE-2 포맷 생성
    kg_data = {
        "entities": list(entities),
        "edges": list(edges),
        "relations": triples,
        "entity_clusters": None,
        "edge_clusters": None
    }
    
    # 파일 저장
    output_path = f"data/wiki_qa/kgs/{sanitize_filename(article_title)}.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(kg_data, f, indent=2, ensure_ascii=False)
```

#### 2. EDC → MINE-2 포맷

**입력:** EDC가 생성한 라인별 트리플 문자열
```
[['Lolita (1962 film)', 'directed by', 'Stanley Kubrick'], ['Lolita (1962 film)', 'based on', 'Lolita (novel)']]
```

**변환 코드:**
```python
import json
import ast

def convert_edc_to_mine2(line, article_title):
    # EDC 포맷 파싱 (ast.literal_eval 사용)
    triples = ast.literal_eval(line)
    
    # 엔티티 및 관계 추출
    entities = set()
    edges = set()
    
    for s, p, o in triples:
        entities.add(s)
        entities.add(o)
        edges.add(p)
    
    # MINE-2 포맷 생성
    kg_data = {
        "entities": list(entities),
        "edges": list(edges),
        "relations": triples,
        "entity_clusters": None,
        "edge_clusters": None
    }
    
    # 파일 저장
    output_path = f"data/wiki_qa/kgs/{sanitize_filename(article_title)}.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(kg_data, f, indent=2, ensure_ascii=False)
```

#### 3. RAKG → MINE-2 포맷

**입력:** RAKG가 생성한 JSON 형식
```json
{
  "triples": [
    {"subject": "Lolita (1962 film)", "predicate": "directed by", "object": "Stanley Kubrick"},
    {"subject": "Lolita (1962 film)", "predicate": "based on", "object": "Lolita (novel)"}
  ]
}
```

**변환 코드:**
```python
import json

def convert_rakg_to_mine2(rakg_data, article_title):
    # 트리플 추출 및 변환
    triples = []
    entities = set()
    edges = set()
    
    for triple in rakg_data.get("triples", []):
        s = triple["subject"]
        p = triple["predicate"]
        o = triple["object"]
        
        triples.append([s, p, o])
        entities.add(s)
        entities.add(o)
        edges.add(p)
    
    # MINE-2 포맷 생성
    kg_data = {
        "entities": list(entities),
        "edges": list(edges),
        "relations": triples,
        "entity_clusters": None,
        "edge_clusters": None
    }
    
    # 파일 저장
    output_path = f"data/wiki_qa/kgs/{sanitize_filename(article_title)}.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(kg_data, f, indent=2, ensure_ascii=False)
```

---

## 디렉터리 구조

각 방법론별로 별도의 디렉터리에 저장하는 것을 권장합니다:

```
data/wiki_qa/
├── articles/                    # 원본 기사 텍스트
│   ├── Lolita_1962_film.txt
│   └── ...
├── kgs/                        # KGGen 결과 (기본)
│   ├── Lolita_1962_film.json
│   └── ...
├── kgs_graphjudge/            # GraphJudge 결과
│   ├── Lolita_1962_film.json
│   └── ...
├── kgs_edc/                    # EDC 결과
│   ├── Lolita_1962_film.json
│   └── ...
└── kgs_rakg/                   # RAKG 결과
    ├── Lolita_1962_film.json
    └── ...
```

---

## 평가 실행 방법

### 1. KGGen 결과로 평가

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/experiments/wikiqa

# MINE-2 RAG 평가 실행
python test_mine2_rag.py --kg-dir data/wiki_qa/kgs
```

### 2. GraphJudge 결과로 평가

```bash
# GraphJudge 결과를 MINE-2 포맷으로 변환 후 평가
python convert_to_mine2_format.py \
    --input-dir /path/to/graphjudge/output \
    --method graphjudge \
    --output-dir data/wiki_qa/kgs_graphjudge

# 평가 실행
python test_mine2_rag.py --kg-dir data/wiki_qa/kgs_graphjudge
```

### 3. EDC 결과로 평가

```bash
# EDC 결과를 MINE-2 포맷으로 변환 후 평가
python convert_to_mine2_format.py \
    --input-dir /path/to/edc/output \
    --method edc \
    --output-dir data/wiki_qa/kgs_edc

# 평가 실행
python test_mine2_rag.py --kg-dir data/wiki_qa/kgs_edc
```

### 4. RAKG 결과로 평가

```bash
# RAKG 결과를 MINE-2 포맷으로 변환 후 평가
python convert_to_mine2_format.py \
    --input-dir /path/to/rakg/output \
    --method rakg \
    --output-dir data/wiki_qa/kgs_rakg

# 평가 실행
python test_mine2_rag.py --kg-dir data/wiki_qa/kgs_rakg
```

---

## 주의사항

### 1. 파일명 일치

**중요:** 각 KG JSON 파일의 이름은 원본 기사 파일명과 일치해야 합니다.

- 기사 파일: `data/wiki_qa/articles/Lolita_1962_film.txt`
- KG 파일: `data/wiki_qa/kgs/Lolita_1962_film.json` ✅

파일명이 일치하지 않으면 평가 시스템이 해당 기사의 KG를 찾을 수 없습니다.

### 2. 기사 순서

`triples.txt`를 사용하는 경우, 각 라인의 순서는 `test_clean.csv` 또는 `test_clean_2.csv`의 기사 순서와 일치해야 합니다.

### 3. 트리플 형식

모든 트리플은 `[subject, predicate, object]` 형식의 3요소 리스트여야 합니다:
- ✅ 올바른 형식: `["entity1", "relation1", "entity2"]`
- ❌ 잘못된 형식: `["entity1", "relation1"]` (요소 부족)
- ❌ 잘못된 형식: `{"subject": "entity1", "predicate": "relation1", "object": "entity2"}` (딕셔너리 형식)

### 4. 빈 트리플 처리

기사에 트리플이 없는 경우:
- 빈 리스트로 처리: `[]`
- 또는 해당 기사의 KG 파일을 생성하지 않음 (평가 시 건너뜀)

---

## 문제 해결

### Q1: "Article file not found" 에러

**원인:** KG 파일명이 기사 파일명과 일치하지 않음

**해결:**
1. 기사 파일명 확인: `ls data/wiki_qa/articles/`
2. KG 파일명 확인: `ls data/wiki_qa/kgs/`
3. 파일명이 다르면 변환 스크립트의 `sanitize_filename` 함수 확인

### Q2: "Invalid triple format" 에러

**원인:** 트리플 형식이 올바르지 않음

**해결:**
1. 트리플이 `[subject, predicate, object]` 형식인지 확인
2. 각 요소가 문자열인지 확인
3. 빈 문자열(`""`)이 있는지 확인 (허용되지만 주의 필요)

### Q3: "Missing entities or edges" 경고

**원인:** `relations`에 있는 엔티티나 관계가 `entities`/`edges`에 없음

**해결:**
- 변환 스크립트가 자동으로 `entities`와 `edges`를 `relations`에서 추출하도록 구현되어 있음
- 수동 변환 시 `relations`를 먼저 파싱한 후 `entities`와 `edges`를 추출

---

## 추가 리소스

- **KGGen 가이드:** `MINE2_KGGEN_GUIDE.md`
- **변환 스크립트:** `convert_to_mine2_format.py`
- **평가 스크립트:** `test_mine2_rag.py`

---

## 문의

문제가 발생하거나 추가 도움이 필요한 경우:
1. 이 가이드의 "문제 해결" 섹션 확인
2. 변환 스크립트의 에러 메시지 확인
3. 팀 리더에게 문의


