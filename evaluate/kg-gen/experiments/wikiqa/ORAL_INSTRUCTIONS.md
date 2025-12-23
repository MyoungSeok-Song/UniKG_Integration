# 팀원 구두 설명용 체크리스트

## 📝 설명할 때 사용할 문구

### 1단계: 트리플 생성 완료 확인

"여러분이 담당한 방법론(EDC/GraphJudge/RAKG 등)으로 WikiQA 기사에서 트리플을 추출하셨나요?"

✅ **확인 사항:**
- 트리플이 `[["subject", "predicate", "object"], ...]` 형식인지 확인해주세요
- 각 기사별로 트리플이 생성되었는지 확인해주세요

---

### 2단계: 변환 스크립트 실행 안내

"이제 생성한 트리플을 MINE-2 포맷으로 변환해주세요."

**GraphJudge 사용자:**
```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/experiments/wikiqa

python convert_to_mine2_format.py \
    --input-dir 여러분의_출력_디렉터리_경로 \
    --method graphjudge \
    --output-dir data/wiki_qa/kgs_graphjudge \
    --csv-file data/wiki_qa/test_clean.csv
```

**EDC 사용자:**
```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/experiments/wikiqa

python convert_to_mine2_format.py \
    --input-dir 여러분의_출력_디렉터리_경로 \
    --method edc \
    --output-dir data/wiki_qa/kgs_edc \
    --csv-file data/wiki_qa/test_clean.csv
```

**RAKG 사용자:**
```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/experiments/wikiqa

python convert_to_mine2_format.py \
    --input-dir 여러분의_출력_디렉터리_경로 \
    --method rakg \
    --output-dir data/wiki_qa/kgs_rakg \
    --csv-file data/wiki_qa/test_clean.csv
```

**다른 방법론 사용자:**
```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/experiments/wikiqa

python convert_to_mine2_format.py \
    --input-dir 여러분의_출력_디렉터리_경로 \
    --method generic \
    --output-dir data/wiki_qa/kgs_여러분의방법론 \
    --csv-file data/wiki_qa/test_clean.csv
```

**설명할 때:**
- `--input-dir`에는 여러분이 생성한 트리플 파일들이 있는 디렉터리 경로를 넣어주세요
- `--output-dir`에는 변환된 파일이 저장될 디렉터리 경로를 넣어주세요
- `--csv-file`은 기사 제목 매핑을 위한 파일이니 그대로 사용해주세요

---

### 3단계: 변환 결과 확인

"변환이 완료되면 다음을 확인해주세요:"

✅ **확인 사항:**
1. 출력 디렉터리에 JSON 파일들이 생성되었는지 확인해주세요
   ```bash
   ls data/wiki_qa/kgs_여러분의방법론/
   ```

2. 파일명이 기사 제목과 일치하는지 확인해주세요
   - 예: `Lolita_1962_film.json` ✅
   - 파일명에 특수문자가 있으면 안 됩니다

3. JSON 파일 내용이 올바른지 확인해주세요
   ```bash
   cat data/wiki_qa/kgs_여러분의방법론/Lolita_1962_film.json | head -20
   ```
   
   다음 형식이어야 합니다:
   ```json
   {
     "entities": [...],
     "edges": [...],
     "relations": [
       ["subject", "predicate", "object"],
       ...
     ]
   }
   ```

---

### 4단계: 문제 발생 시

"변환 중 에러가 발생하면 다음을 확인해주세요:"

**에러 1: "입력 디렉터리를 찾을 수 없습니다"**
- `--input-dir` 경로가 올바른지 확인해주세요
- 절대 경로를 사용하는 것을 권장합니다

**에러 2: "Article file not found"**
- CSV 파일의 기사 제목과 트리플 파일명이 일치하는지 확인해주세요
- 파일명에 특수문자가 있으면 변환 스크립트가 자동으로 처리합니다

**에러 3: "Invalid triple format"**
- 트리플이 `[["s", "p", "o"], ...]` 형식인지 확인해주세요
- 각 트리플이 정확히 3개 요소를 가지고 있는지 확인해주세요

**그래도 해결이 안 되면:**
- 에러 메시지를 복사해서 공유해주세요
- 입력 파일 샘플을 보여주시면 더 정확히 도와드릴 수 있습니다

---

## 🎯 핵심 요약 (30초 설명용)

"여러분이 생성한 트리플을 MINE-2 평가 포맷으로 변환해주세요."

1. **변환 스크립트 실행:**
   ```bash
   python convert_to_mine2_format.py \
       --input-dir 여러분의_출력경로 \
       --method 여러분의방법론 \
       --output-dir data/wiki_qa/kgs_여러분의방법론 \
       --csv-file data/wiki_qa/test_clean.csv
   ```

2. **결과 확인:**
   - `data/wiki_qa/kgs_여러분의방법론/` 디렉터리에 JSON 파일이 생성되었는지 확인해주세요

3. **문제 발생 시:**
   - 에러 메시지를 공유해주시면 도와드리겠습니다

---

## 💡 추가 팁

**구두 설명 시 강조할 점:**

1. **파일명 일치가 중요합니다**
   - 기사 파일명과 KG 파일명이 일치해야 평가 시스템이 찾을 수 있습니다
   - 변환 스크립트가 자동으로 처리하지만, 확인은 해주세요

2. **트리플 형식이 중요합니다**
   - `[["subject", "predicate", "object"], ...]` 형식이어야 합니다
   - 각 트리플은 정확히 3개 요소를 가져야 합니다

3. **출력 디렉터리는 분리해주세요**
   - 각 방법론별로 별도 디렉터리를 사용하세요
   - 예: `kgs_graphjudge`, `kgs_edc`, `kgs_rakg`

4. **CSV 파일은 필수입니다**
   - `--csv-file` 옵션을 반드시 포함해주세요
   - 기사 제목 매핑에 필요합니다


