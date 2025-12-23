# 🗣️ 구두 설명용 스크립트

## 시작 인사

"안녕하세요. 오늘은 여러분이 생성한 트리플을 MINE-2 평가 시스템에서 사용할 수 있도록 포맷을 변환하는 방법을 설명드리겠습니다."

---

## 1. 상황 설명

"여러분은 각자 담당한 방법론으로 WikiQA 기사에서 트리플을 추출하셨을 겁니다. 
이제 이 트리플들을 MINE-2 평가 시스템에서 사용할 수 있는 표준 포맷으로 변환해야 합니다."

---

## 2. 변환 스크립트 소개

"변환을 위해 준비된 스크립트가 있습니다. 
`convert_to_mine2_format.py`라는 파일인데, 여러분의 트리플을 자동으로 MINE-2 포맷으로 변환해줍니다."

---

## 3. 실행 방법 설명

"스크립트 실행은 간단합니다. 터미널에서 다음 명령어를 실행해주세요:"

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/experiments/wikiqa

python convert_to_mine2_format.py \
    --input-dir 여러분의_출력_디렉터리 \
    --method 여러분의방법론 \
    --output-dir data/wiki_qa/kgs_여러분의방법론 \
    --csv-file data/wiki_qa/test_clean.csv
```

**설명:**
- "`--input-dir`에는 여러분이 생성한 트리플 파일들이 있는 디렉터리 경로를 넣어주세요."
- "`--method`에는 여러분의 방법론을 넣어주세요. GraphJudge면 `graphjudge`, EDC면 `edc`, RAKG면 `rakg`를 넣어주세요."
- "`--output-dir`에는 변환된 파일이 저장될 디렉터리를 지정해주세요. 예를 들어 `data/wiki_qa/kgs_graphjudge`처럼요."
- "`--csv-file`은 그대로 사용하시면 됩니다. 기사 제목 매핑에 필요합니다."

---

## 4. 방법론별 예시

### GraphJudge 사용자

"GraphJudge를 사용하신 분은 이렇게 실행해주세요:"

```bash
python convert_to_mine2_format.py \
    --input-dir /path/to/graphjudge/output \
    --method graphjudge \
    --output-dir data/wiki_qa/kgs_graphjudge \
    --csv-file data/wiki_qa/test_clean.csv
```

---

### EDC 사용자

"EDC를 사용하신 분은 이렇게 실행해주세요:"

```bash
python convert_to_mine2_format.py \
    --input-dir /path/to/edc/output \
    --method edc \
    --output-dir data/wiki_qa/kgs_edc \
    --csv-file data/wiki_qa/test_clean.csv
```

---

### RAKG 사용자

"RAKG를 사용하신 분은 이렇게 실행해주세요:"

```bash
python convert_to_mine2_format.py \
    --input-dir /path/to/rakg/output \
    --method rakg \
    --output-dir data/wiki_qa/kgs_rakg \
    --csv-file data/wiki_qa/test_clean.csv
```

---

### 기타 방법론 사용자

"다른 방법론을 사용하신 분은 `--method`에 `generic`을 넣어주세요. 
스크립트가 자동으로 형식을 감지해서 변환해줍니다."

```bash
python convert_to_mine2_format.py \
    --input-dir /path/to/your/output \
    --method generic \
    --output-dir data/wiki_qa/kgs_yourmethod \
    --csv-file data/wiki_qa/test_clean.csv
```

---

## 5. 결과 확인 방법

"변환이 완료되면 다음을 확인해주세요:"

"첫 번째, 출력 디렉터리에 JSON 파일들이 생성되었는지 확인해주세요."
```bash
ls data/wiki_qa/kgs_여러분의방법론/
```

"두 번째, 파일명이 기사 제목과 일치하는지 확인해주세요. 
예를 들어 `Lolita_1962_film.json`처럼요."

"세 번째, JSON 파일 내용이 올바른지 확인해주세요."
```bash
cat data/wiki_qa/kgs_여러분의방법론/Lolita_1962_film.json | head -20
```

"다음 형식이어야 합니다:"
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

## 6. 문제 발생 시 대응

"변환 중 에러가 발생하면 다음을 확인해주세요:"

**에러 1: "입력 디렉터리를 찾을 수 없습니다"**
- "`--input-dir` 경로가 올바른지 확인해주세요. 절대 경로를 사용하는 것을 권장합니다."

**에러 2: "Article file not found"**
- "CSV 파일의 기사 제목과 트리플 파일명이 일치하는지 확인해주세요. 
  파일명에 특수문자가 있으면 변환 스크립트가 자동으로 처리합니다."

**에러 3: "Invalid triple format"**
- "트리플이 `[["s", "p", "o"], ...]` 형식인지 확인해주세요. 
  각 트리플이 정확히 3개 요소를 가지고 있어야 합니다."

"그래도 해결이 안 되면 에러 메시지를 복사해서 공유해주세요. 
입력 파일 샘플을 보여주시면 더 정확히 도와드릴 수 있습니다."

---

## 7. 중요 사항 강조

"몇 가지 중요한 사항을 강조하겠습니다:"

1. **"파일명 일치가 중요합니다"**
   - "기사 파일명과 KG 파일명이 일치해야 평가 시스템이 찾을 수 있습니다. 
     변환 스크립트가 자동으로 처리하지만, 확인은 해주세요."

2. **"트리플 형식이 중요합니다"**
   - "`[["subject", "predicate", "object"], ...]` 형식이어야 합니다. 
     각 트리플은 정확히 3개 요소를 가져야 합니다."

3. **"출력 디렉터리는 분리해주세요"**
   - "각 방법론별로 별도 디렉터리를 사용하세요. 
     예를 들어 `kgs_graphjudge`, `kgs_edc`, `kgs_rakg`처럼요."

4. **"CSV 파일은 필수입니다"**
   - "`--csv-file` 옵션을 반드시 포함해주세요. 
     기사 제목 매핑에 필요합니다."

---

## 8. 마무리

"변환이 완료되면 변환된 KG 파일로 MINE-2 평가를 실행할 수 있습니다. 
평가 실행 방법은 별도로 안내드리겠습니다."

"질문이 있으시면 언제든지 말씀해주세요. 
자세한 가이드는 `README_TEAM.md` 파일을 참고해주세요."

"감사합니다."

---

## 💡 설명 팁

### 설명할 때 강조할 점:

1. **단계별로 천천히**
   - 각 단계를 설명한 후 잠시 멈춰서 질문을 받으세요

2. **예시 중심**
   - 실제 명령어 예시를 보여주면서 설명하세요

3. **에러 대응 미리 안내**
   - 자주 발생하는 에러와 해결 방법을 미리 알려주세요

4. **체크리스트 제공**
   - 변환 전/후 확인 사항을 체크리스트로 제공하세요

5. **문서 참조 안내**
   - 더 자세한 정보는 문서를 참고하도록 안내하세요


