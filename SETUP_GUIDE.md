# UniKG Integration 프로젝트 설정 가이드

## 1. 경로 수정 가이드

### 1.1 프로젝트 루트 경로 확인
현재 프로젝트 경로: `/Users/songmyoungseok/Downloads/UniKG_Integration`

### 1.2 `baseline.sh` 경로 수정

`evaluate/construction/baseline.sh` 파일을 열어 다음을 수정하세요:

```bash
# 기존 (4번째 줄)
cd /home/hyyang/my_workspace/KGC || exit 1

# 수정 후
cd /Users/songmyoungseok/Downloads/UniKG_Integration || exit 1
```

그리고 다음 변수들을 설정하세요:

```bash
# 로그 디렉터리 경로
LOG_DIR="/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/construction/logs"

# 예측 트리플 파일이 있는 모델의 폴더 경로
# (KGGen 실행 후 생성된 결과물이 저장될 경로)
EXTRACT_DIR="/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/output"

# 정답 데이터셋 디렉터리 경로
GOLDEN_DIR="/Users/songmyoungseok/Downloads/UniKG_Integration/datasets/construction"
```

### 1.3 `run_gpt-5.1.sh` 등 실행 스크립트 경로 수정

`evaluate/construction/run_gpt-5.1.sh` 파일을 열어 다음을 수정하세요:

```bash
# 기존 (4번째 줄)
cd /home/hyyang/my_workspace/KGC || exit 1

# 수정 후
cd /Users/songmyoungseok/Downloads/UniKG_Integration || exit 1
```

그리고 다음 변수들을 설정하세요:

```bash
LOG_DIR="/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/construction/logs"
EXTRACT_DIR="/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/graph_juadge/extract_LLM"
DATASET_DIR="/Users/songmyoungseok/Downloads/UniKG_Integration/datasets/construction"
```

## 2. 의존성 설치 가이드

### 2.1 Python 버전 확인
Python 3.10 이상이 필요합니다:
```bash
python3 --version
```

### 2.2 가상환경 생성 (권장)
```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# 또는
# venv\Scripts\activate  # Windows
```

### 2.3 KGGen 의존성 설치

KGGen 패키지와 의존성을 설치합니다:

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen
pip install -e .
```

또는 개별 패키지 설치:

```bash
pip install nltk pydantic>=2.0.0 openai>=1.108.1 sentence-transformers>=5.1.0 \
    tqdm>=4.67.1 datasets>=4.4.1 semhash>=0.3.2 inflect>=7.5.0 numpy>=1.24.0 \
    scipy>=1.10.0 scikit-learn>=1.7.2 rank-bm25>=0.2.2 networkx>=3.0 \
    python-dotenv>=1.0.0 dspy-ai>=3.0.4 typer>=0.17.4 neo4j>=5.0.0
```

### 2.4 Construction 평가 모듈 의존성 설치

```bash
pip install nervaluate beautifulsoup4 unidecode regex bert-score transformers \
    rouge-score nltk scipy numpy scikit-learn
```

NLTK 데이터 다운로드:
```python
python3 -c "import nltk; nltk.download('punkt')"
```

### 2.5 환경 변수 설정

`.env` 파일을 프로젝트 루트에 생성하세요:

```bash
# OpenAI API 키 (GPT-5.1 사용)
OPENAI_API_KEY=your_openai_api_key_here

# Gemini API 키 (Tree-KG의 RS 메트릭용, 선택사항)
GEMINI_API_KEY=your_gemini_api_key_here
```

또는 환경 변수로 직접 설정:
```bash
export OPENAI_API_KEY="your_openai_api_key_here"
export GEMINI_API_KEY="your_gemini_api_key_here"  # 선택사항
```

## 3. 프로젝트 구조 확인

설정이 완료되면 다음 명령으로 확인할 수 있습니다:

```bash
# 데이터셋 확인
ls -la /Users/songmyoungseok/Downloads/UniKG_Integration/datasets/construction/

# 평가 코드 확인
ls -la /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/construction/

# KGGen 코드 확인
ls -la /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/
```

## 4. 테스트 실행

### 4.1 KGGen 기본 테스트
```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen
python3 tests/test_basic.py
```

### 4.2 Construction 평가 모듈 테스트
```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration
python3 -m evaluate.construction.main \
    --pred evaluate/construction/references/pred1.txt \
    --gold evaluate/construction/references/g_article.txt \
    --models edc,graphjudge \
    --dataset evaluate/construction/references
```

## 5. 문제 해결

### 5.1 경로 오류
- 모든 절대 경로가 현재 시스템 경로와 일치하는지 확인
- 상대 경로 사용 시 프로젝트 루트에서 실행하는지 확인

### 5.2 모듈 import 오류
- `pip install -e .` 명령으로 패키지를 개발 모드로 설치했는지 확인
- Python 경로에 프로젝트가 포함되어 있는지 확인

### 5.3 API 키 오류
- `.env` 파일이 프로젝트 루트에 있는지 확인
- 환경 변수가 올바르게 설정되었는지 확인: `echo $OPENAI_API_KEY`





