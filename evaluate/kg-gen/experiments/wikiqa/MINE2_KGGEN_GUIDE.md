# MINE-2 KGGen 실행 가이드

기존 `_2_generate_kgs.py` 코드를 수정하여 GPT-5.1을 사용하고 `triples.txt` 형식으로도 저장할 수 있도록 개선했습니다.

## 준비 단계

### 1. WikiQA 데이터셋 다운로드

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/experiments/wikiqa

# test split 다운로드
python _1_download_articles.py test
```

이 명령은:
- WikiQA 데이터셋을 HuggingFace에서 다운로드
- Wikipedia에서 기사 텍스트를 가져와서 `data/wiki_qa/articles/`에 저장
- `data/wiki_qa/test_clean.csv` 생성

### 2. (선택) 기사 필터링

기사에 답변이 포함되어 있는지 확인하여 필터링:

```bash
# 이 단계는 선택사항입니다. 시간이 오래 걸릴 수 있습니다.
# clean_2.csv가 이미 있다면 건너뛰어도 됩니다.
python -c "from experiments.wikiqa._2_generate_kgs import clean_rows_article_no_response; clean_rows_article_no_response('test')"
```

## KGGen 실행

### 기본 사용법 (Gemini 모델)

```bash
# 환경 변수 설정
export GEMINI_API_KEY="your_gemini_api_key"

# KG 생성
python _2_generate_kgs.py test
```

### GPT-5.1 사용

```bash
# 환경 변수 설정
export OPENAI_API_KEY="your_openai_api_key"

# GPT-5.1로 KG 생성
python _2_generate_kgs.py test \
    --model "openai/gpt-5.1" \
    --api-key-env "OPENAI_API_KEY"
```

### triples.txt도 함께 생성

```bash
# GPT-5.1 + triples.txt 생성
python _2_generate_kgs.py test \
    --model "openai/gpt-5.1" \
    --api-key-env "OPENAI_API_KEY" \
    --output-triples
```

이렇게 하면:
- `data/wiki_qa/kgs/` 디렉터리에 각 기사별 JSON 파일 저장
- `data/wiki_qa/kgs/triples.txt` 파일에 모든 트리플 저장 (한 줄에 하나의 기사 트리플 리스트)

## 출력 파일

### 개별 KG JSON 파일
- 경로: `data/wiki_qa/kgs/{기사제목}.json`
- 형식: KGGen의 표준 Graph JSON 형식

### triples.txt (--output-triples 옵션 사용 시)
- 경로: `data/wiki_qa/kgs/triples.txt`
- 형식: 각 라인은 JSON 배열로 트리플 리스트
  ```json
  [["entity1", "relation1", "entity2"], ["entity3", "relation2", "entity4"]]
  [["entity5", "relation3", "entity6"]]
  ```

## 모델별 설정

### GPT-5.1
- `temperature`: 1.0 (자동 설정)
- `max_tokens`: 16000 (자동 설정)
- `reasoning_effort`: "medium" (자동 설정)
- `chunk_size`: 사용 안 함

### Gemini (기본)
- `chunk_size`: 2048
- 기타 설정은 기본값 사용

## 주의사항

1. **API 비용**: GPT-5.1 사용 시 비용이 발생합니다. 대량 데이터 처리 전에 비용을 확인하세요.

2. **처리 시간**: 
   - 기본적으로 100개 스레드로 병렬 처리됩니다
   - `thread_count` 변수를 수정하여 조정 가능합니다

3. **재시작**: 이미 생성된 KG 파일이 있으면 건너뜁니다. 강제로 재생성하려면 기존 파일을 삭제하세요.

4. **에러 로그**: 
   - `data/wiki_qa/kgs/{split}_missing_files.json`: 기사 파일을 찾을 수 없는 경우
   - `data/wiki_qa/kgs/{split}_generation_errors.json`: KG 생성 중 에러 발생한 경우

## 다음 단계

KG 생성이 완료되면 MINE-2 평가를 실행할 수 있습니다:

```bash
# MINE-2 RAG 평가 실행
python test_mine2_rag.py
```


