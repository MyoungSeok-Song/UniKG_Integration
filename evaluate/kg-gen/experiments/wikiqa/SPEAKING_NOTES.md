# 📝 구두 설명용 간단 노트 (1페이지 요약)

## 🎯 핵심 메시지 (30초)

"여러분이 생성한 트리플을 MINE-2 평가 포맷으로 변환해주세요. 
변환 스크립트를 실행하면 자동으로 처리됩니다."

---

## 📋 기본 명령어 (복사해서 사용)

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/experiments/wikiqa

python convert_to_mine2_format.py \
    --input-dir 여러분의_출력_디렉터리 \
    --method 여러분의방법론 \
    --output-dir data/wiki_qa/kgs_여러분의방법론 \
    --csv-file data/wiki_qa/test_clean.csv
```

---

## 🔧 방법론별 --method 값

| 방법론 | --method 값 |
|--------|------------|
| GraphJudge | `graphjudge` |
| EDC | `edc` |
| RAKG | `rakg` |
| 기타 | `generic` |

---

## ✅ 확인 사항 (변환 후)

1. JSON 파일이 생성되었는지 확인
   ```bash
   ls data/wiki_qa/kgs_여러분의방법론/
   ```

2. 파일명이 기사 제목과 일치하는지 확인
   - 예: `Lolita_1962_film.json` ✅

3. JSON 내용이 올바른 형식인지 확인
   ```json
   {
     "entities": [...],
     "edges": [...],
     "relations": [["s", "p", "o"], ...]
   }
   ```

---

## ❌ 자주 발생하는 에러

| 에러 메시지 | 해결 방법 |
|------------|----------|
| "입력 디렉터리를 찾을 수 없습니다" | `--input-dir` 경로 확인 (절대 경로 권장) |
| "Article file not found" | CSV 파일 확인, 파일명 일치 확인 |
| "Invalid triple format" | 트리플이 `[["s", "p", "o"], ...]` 형식인지 확인 |

---

## 💬 설명할 때 사용할 문구

### 시작
"여러분이 생성한 트리플을 MINE-2 평가 포맷으로 변환해주세요."

### 실행 방법
"터미널에서 변환 스크립트를 실행해주세요. 
`--input-dir`에는 여러분의 출력 디렉터리를, 
`--method`에는 여러분의 방법론을 넣어주세요."

### 결과 확인
"변환이 완료되면 출력 디렉터리에 JSON 파일이 생성되었는지 확인해주세요."

### 문제 발생 시
"에러가 발생하면 에러 메시지를 복사해서 공유해주세요. 
자세한 가이드는 `README_TEAM.md`를 참고해주세요."

---

## 📚 참고 문서

- **빠른 시작:** `QUICK_START_TEAM.md`
- **상세 가이드:** `README_TEAM.md`
- **구두 설명 스크립트:** `SPEAKING_SCRIPT.md`
- **전체 가이드:** `MINE2_FORMAT_GUIDE.md`

---

## 🎤 설명 순서 (권장)

1. **상황 설명** (30초)
   - "트리플을 MINE-2 포맷으로 변환해야 합니다"

2. **스크립트 소개** (30초)
   - "변환 스크립트가 준비되어 있습니다"

3. **실행 방법** (1분)
   - 기본 명령어 보여주기
   - 방법론별 예시

4. **결과 확인** (30초)
   - 확인 사항 체크리스트

5. **문제 대응** (30초)
   - 자주 발생하는 에러와 해결 방법

6. **마무리** (30초)
   - 문서 참조 안내
   - 질문 받기

**총 소요 시간: 약 3-4분**


