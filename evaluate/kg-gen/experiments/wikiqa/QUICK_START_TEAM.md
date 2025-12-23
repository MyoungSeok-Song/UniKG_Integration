# 🚀 팀원 빠른 시작 (1분 가이드)

## 단계별로 따라하세요

### 1️⃣ 트리플 생성 완료 확인
✅ 여러분의 방법론으로 WikiQA 기사에서 트리플을 추출했나요?

---

### 2️⃣ 변환 스크립트 실행

**터미널에서 실행:**
```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/experiments/wikiqa

python convert_to_mine2_format.py \
    --input-dir 여러분의_출력_디렉터리 \
    --method 여러분의방법론 \
    --output-dir data/wiki_qa/kgs_여러분의방법론 \
    --csv-file data/wiki_qa/test_clean.csv
```

**옵션 설명:**
- `--input-dir`: 여러분이 생성한 트리플 파일들이 있는 디렉터리
- `--method`: `graphjudge`, `edc`, `rakg`, 또는 `generic` 중 선택
- `--output-dir`: 변환된 파일이 저장될 디렉터리
- `--csv-file`: 그대로 사용 (기사 제목 매핑용)

---

### 3️⃣ 결과 확인

```bash
# 파일이 생성되었는지 확인
ls data/wiki_qa/kgs_여러분의방법론/

# JSON 파일 내용 확인 (샘플)
cat data/wiki_qa/kgs_여러분의방법론/*.json | head -20
```

---

### 4️⃣ 문제 발생 시

**에러가 나면:**
1. 에러 메시지를 복사
2. 팀 리더에게 공유

**자주 발생하는 문제:**
- ❌ "입력 디렉터리를 찾을 수 없습니다" → 경로 확인
- ❌ "Article file not found" → CSV 파일 확인
- ❌ "Invalid triple format" → 트리플 형식 확인

---

## 📋 체크리스트

변환 전:
- [ ] 트리플이 `[["s", "p", "o"], ...]` 형식인가요?
- [ ] 입력 디렉터리 경로를 확인했나요?

변환 후:
- [ ] JSON 파일이 생성되었나요?
- [ ] 파일명이 기사 제목과 일치하나요?
- [ ] JSON 내용이 올바른 형식인가요?

---

## 💬 더 자세한 정보

- **상세 가이드:** `README_TEAM.md`
- **구두 설명용:** `ORAL_INSTRUCTIONS.md`
- **전체 가이드:** `MINE2_FORMAT_GUIDE.md`


