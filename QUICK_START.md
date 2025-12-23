# UniKG Integration 빠른 시작 가이드

## 프로젝트 개요

이 프로젝트는 Knowledge Graph Construction 평가를 위한 통합 도구입니다.
- **데이터셋**: 5개 데이터셋 (GenWiki-Hard, CaRB-Expert, kelm_sub, SCIERC, webnlg20)
- **평가 메트릭**: EDC, GraphJudge 등
- **트리플 구축**: KGGen을 사용한 GPT-5.1 기반 트리플 생성

## 빠른 시작 (3단계)

### 1단계: 경로 수정

`evaluate/construction/baseline.sh` 파일 수정:

```bash
# 4번째 줄 수정
cd /Users/songmyoungseok/Downloads/UniKG_Integration || exit 1

# 변수 설정 (8-19번째 줄)
LOG_DIR="/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/construction/logs"
EXTRACT_DIR="/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen/output"
GOLDEN_DIR="/Users/songmyoungseok/Downloads/UniKG_Integration/datasets/construction"
```

### 2단계: 의존성 설치

```bash
# 가상환경 생성 (권장)
cd /Users/songmyoungseok/Downloads/UniKG_Integration
python3 -m venv venv
source venv/bin/activate

# KGGen 설치
cd evaluate/kg-gen
pip install -e .

# 추가 의존성 설치
pip install nervaluate beautifulsoup4 unidecode regex bert-score transformers \
    rouge-score nltk scipy numpy scikit-learn

# NLTK 데이터 다운로드
python3 -c "import nltk; nltk.download('punkt')"
```

### 3단계: API 키 설정

```bash
# 환경 변수로 설정
export OPENAI_API_KEY="your_openai_api_key_here"

# 또는 .env 파일 생성
echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
```

## KGGen으로 트리플 구축 및 최적화

### 실행

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen
python3 run_kggen_gpt5.1.py
```

### 출력

다음 디렉터리에 결과가 생성됩니다:
```
evaluate/kg-gen/output/
├── GenWiki/
│   ├── triples.txt                    # 기본 트리플
│   ├── triples_optimized_entity.txt   # 엔티티 최적화
│   └── triples_optimized_relation.txt # 관계 최적화
├── CaRB/
├── KELM-sub/
├── SCIERC/
└── webnlg20/
```

## 평가 실행

트리플 생성 후 평가를 실행합니다:

```bash
cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/construction
./baseline.sh
```

결과는 `evaluate/construction/result.csv`에 저장됩니다.

## 주요 파일 설명

### 실행 스크립트

| 파일 | 용도 |
|------|------|
| `evaluate/kg-gen/run_kggen_gpt5.1.py` | KGGen으로 트리플 구축 및 최적화 |
| `evaluate/construction/baseline.sh` | Baseline 모델 평가 실행 |
| `evaluate/construction/main.py` | 개별 파일 평가 실행 |

### 데이터셋

| 경로 | 설명 |
|------|------|
| `datasets/construction/*/articles.txt` | 원본 텍스트 |
| `datasets/construction/*/triples.txt` | 정답 트리플 |

### 출력

| 경로 | 설명 |
|------|------|
| `evaluate/kg-gen/output/*/triples.txt` | 생성된 트리플 |
| `evaluate/construction/result.csv` | 평가 결과 |

## 사용 가능한 옵션

### KGGen 실행 옵션

```bash
# 특정 데이터셋만 처리
python3 run_kggen_gpt5.1.py --datasets GenWiki-Hard CaRB-Expert

# 중단된 작업 재개
python3 run_kggen_gpt5.1.py --start 100

# 출력 디렉터리 변경
python3 run_kggen_gpt5.1.py --output-dir /custom/path
```

### 평가 실행 옵션

```bash
# 개별 파일 평가
python3 -m evaluate.construction.main \
    --pred /path/to/pred.txt \
    --gold /path/to/gold.txt \
    --models edc,graphjudge
```

## 문제 해결

### 경로 오류
- 모든 절대 경로가 현재 시스템과 일치하는지 확인
- `SETUP_GUIDE.md` 참고

### 모듈 import 오류
- `pip install -e .` 명령으로 패키지 설치 확인
- 가상환경이 활성화되어 있는지 확인

### API 키 오류
- 환경 변수 또는 `.env` 파일 확인
- `echo $OPENAI_API_KEY`로 확인

## 상세 가이드

- **설정 가이드**: `SETUP_GUIDE.md`
- **KGGen 사용 가이드**: `KGGEN_USAGE_GUIDE.md`
- **평가 코드 README**: `evaluate/construction/README.md`

## 다음 단계

1. ✅ 경로 수정 및 의존성 설치
2. ✅ API 키 설정
3. ✅ KGGen으로 트리플 구축
4. ✅ 평가 실행
5. 📊 결과 분석 (`result.csv` 확인)





