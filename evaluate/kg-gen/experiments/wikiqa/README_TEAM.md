# 팀원을 위한 MINE-2 평가 가이드

이 문서는 팀원들이 EDC, GraphJudge, RAKG 등 다양한 방법론으로 생성한 트리플을 MINE-2 평가 시스템에서 사용하기 위한 빠른 가이드입니다.

## 🚀 빠른 시작

### 1단계: 트리플 생성

각자 담당한 방법론으로 WikiQA 기사에서 트리플을 추출합니다.

**예시:**
- GraphJudge: `evaluate/graph_juadge/` 디렉터리에서 실행
- EDC: `evaluate/construction/EDC/` 디렉터리에서 실행
- RAKG: 각자의 RAKG 코드로 실행

### 2단계: 포맷 변환

생성한 트리플을 MINE-2 포맷으로 변환합니다.

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/experiments/wikiqa

# GraphJudge 결과 변환
python convert_to_mine2_format.py \
    --input-dir /path/to/your/graphjudge/output \
    --method graphjudge \
    --output-dir data/wiki_qa/kgs_graphjudge \
    --csv-file data/wiki_qa/test_clean.csv

# EDC 결과 변환
python convert_to_mine2_format.py \
    --input-dir /path/to/your/edc/output \
    --method edc \
    --output-dir data/wiki_qa/kgs_edc \
    --csv-file data/wiki_qa/test_clean.csv

# RAKG 결과 변환
python convert_to_mine2_format.py \
    --input-dir /path/to/your/rakg/output \
    --method rakg \
    --output-dir data/wiki_qa/kgs_rakg \
    --csv-file data/wiki_qa/test_clean.csv
```

### 3단계: 평가 실행

변환된 KG로 MINE-2 평가를 실행합니다.

```bash
# 평가 스크립트가 있다면
python test_mine2_rag.py --kg-dir data/wiki_qa/kgs_graphjudge
```

## 📋 필수 요구사항

### 트리플 형식

모든 트리플은 다음 형식이어야 합니다:

```python
[["subject", "predicate", "object"], ...]
```

**예시:**
```python
[
  ["Lolita (1962 film)", "directed by", "Stanley Kubrick"],
  ["Lolita (1962 film)", "based on", "Lolita (novel)"]
]
```

### 파일명 규칙

**중요:** 각 KG 파일의 이름은 원본 기사 파일명과 일치해야 합니다.

- 기사 파일: `Lolita_1962_film.txt`
- KG 파일: `Lolita_1962_film.json` ✅

파일명이 다르면 평가 시스템이 KG를 찾을 수 없습니다.

### 출력 디렉터리 구조

```
data/wiki_qa/
├── articles/              # 원본 기사 (이미 있음)
│   ├── Lolita_1962_film.txt
│   └── ...
├── kgs/                  # KGGen 결과 (기본)
├── kgs_graphjudge/       # GraphJudge 결과 (여기에 저장)
├── kgs_edc/              # EDC 결과 (여기에 저장)
└── kgs_rakg/             # RAKG 결과 (여기에 저장)
```

## 🔧 방법론별 변환 가이드

### GraphJudge

**입력 형식:**
- Python 리스트: `[["s", "p", "o"], ...]`
- JSON 파일: `{"triples": [...]}` 또는 `{"relations": [...]}`

**변환 명령:**
```bash
python convert_to_mine2_format.py \
    --input-dir /path/to/graphjudge/output \
    --method graphjudge \
    --output-dir data/wiki_qa/kgs_graphjudge \
    --csv-file data/wiki_qa/test_clean.csv
```

### EDC

**입력 형식:**
- 라인별 파이썬 리스트 문자열
- 각 라인: `[['s', 'p', 'o'], ...]`

**변환 명령:**
```bash
python convert_to_mine2_format.py \
    --input-dir /path/to/edc/output \
    --method edc \
    --output-dir data/wiki_qa/kgs_edc \
    --csv-file data/wiki_qa/test_clean.csv
```

### RAKG

**입력 형식:**
- JSON: `{"triples": [{"subject": "...", "predicate": "...", "object": "..."}]}`
- 또는 리스트: `[["s", "p", "o"], ...]`

**변환 명령:**
```bash
python convert_to_mine2_format.py \
    --input-dir /path/to/rakg/output \
    --method rakg \
    --output-dir data/wiki_qa/kgs_rakg \
    --csv-file data/wiki_qa/test_clean.csv
```

### 기타 방법론

**입력 형식이 불확실한 경우:**
```bash
python convert_to_mine2_format.py \
    --input-dir /path/to/your/output \
    --method generic \
    --output-dir data/wiki_qa/kgs_yourmethod \
    --csv-file data/wiki_qa/test_clean.csv
```

`generic` 방법은 자동으로 형식을 감지하여 변환을 시도합니다.

## ❓ 문제 해결

### Q: "Article file not found" 에러

**원인:** KG 파일명이 기사 파일명과 일치하지 않음

**해결:**
1. 기사 파일명 확인: `ls data/wiki_qa/articles/ | head -5`
2. KG 파일명 확인: `ls data/wiki_qa/kgs_yourmethod/ | head -5`
3. 파일명이 다르면 변환 스크립트에 `--csv-file` 옵션을 사용하여 매핑

### Q: "Invalid triple format" 에러

**원인:** 트리플 형식이 올바르지 않음

**해결:**
1. 트리플이 `[subject, predicate, object]` 형식인지 확인
2. 각 요소가 문자열인지 확인
3. 빈 리스트는 허용됨: `[]`

### Q: 변환 스크립트가 파일을 찾지 못함

**원인:** 입력 디렉터리 경로가 잘못됨

**해결:**
1. 입력 디렉터리 경로 확인: `ls /path/to/your/output`
2. 절대 경로 사용 권장
3. 파일이 하위 디렉터리에 있으면 스크립트 수정 필요 (팀 리더에게 문의)

## 📚 상세 가이드

더 자세한 정보는 다음 문서를 참고하세요:

- **상세 가이드:** `MINE2_FORMAT_GUIDE.md`
- **KGGen 가이드:** `MINE2_KGGEN_GUIDE.md`

## 💬 문의

문제가 발생하거나 추가 도움이 필요한 경우:
1. 이 가이드의 "문제 해결" 섹션 확인
2. 변환 스크립트의 에러 메시지 확인
3. 팀 리더에게 문의


