#!/usr/bin/env python3
"""
MINE-2 (WikiQA) 데이터셋을 KGGen 실행을 위해 준비하는 스크립트

이 스크립트는:
1. WikiQA 데이터셋 다운로드 (필요시)
2. 다운로드된 기사 파일들을 하나의 articles.txt로 통합
3. KGGen 실행을 위한 준비 완료
"""

import os
import typer
from pathlib import Path
from typing import Literal

BASE_PATH = Path("data/wiki_qa")
OUTPUT_ARTICLES_DIR = BASE_PATH / "articles"
ARTICLES_TXT_PATH = BASE_PATH / "articles.txt"

app = typer.Typer()


def check_articles_exist() -> bool:
    """기사 파일들이 다운로드되어 있는지 확인"""
    if not OUTPUT_ARTICLES_DIR.exists():
        return False
    txt_files = list(OUTPUT_ARTICLES_DIR.glob("*.txt"))
    return len(txt_files) > 0


def download_articles(split_name: str):
    """WikiQA 기사 다운로드"""
    print(f"📥 WikiQA {split_name} 기사 다운로드 중...")
    from experiments.wikiqa._1_download_articles import main as download_main
    download_main(split_name)
    print("✅ 다운로드 완료")


def create_articles_txt(split_name: str = "test", overwrite: bool = False):
    """
    개별 기사 파일들을 하나의 articles.txt로 통합
    
    Args:
        split_name: 사용할 split (train, test, validation)
        overwrite: 기존 articles.txt를 덮어쓸지 여부
    """
    if ARTICLES_TXT_PATH.exists() and not overwrite:
        print(f"⚠️  {ARTICLES_TXT_PATH}가 이미 존재합니다. --overwrite 플래그를 사용하여 덮어쓰세요.")
        return
    
    if not OUTPUT_ARTICLES_DIR.exists():
        print(f"❌ 기사 디렉터리가 없습니다: {OUTPUT_ARTICLES_DIR}")
        print("   먼저 기사를 다운로드하세요:")
        print(f"   python _1_download_articles.py {split_name}")
        return
    
    txt_files = sorted(OUTPUT_ARTICLES_DIR.glob("*.txt"))
    if not txt_files:
        print(f"❌ 기사 파일이 없습니다: {OUTPUT_ARTICLES_DIR}")
        return
    
    print(f"📝 {len(txt_files)}개 기사를 articles.txt로 통합 중...")
    
    articles = []
    for txt_file in txt_files:
        try:
            with open(txt_file, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:  # 빈 파일 제외
                    articles.append(content)
        except Exception as e:
            print(f"⚠️  {txt_file.name} 읽기 실패: {e}")
    
    # articles.txt 저장
    BASE_PATH.mkdir(parents=True, exist_ok=True)
    with open(ARTICLES_TXT_PATH, "w", encoding="utf-8") as f:
        for article in articles:
            f.write(article + "\n")
    
    print(f"✅ {len(articles)}개 기사를 {ARTICLES_TXT_PATH}에 저장했습니다.")
    print(f"   파일 크기: {ARTICLES_TXT_PATH.stat().st_size / 1024 / 1024:.2f} MB")


@app.command()
def prepare(
    split: Literal["train", "test", "validation"] = "test",
    download: bool = typer.Option(False, "--download", "-d", help="기사 다운로드 실행"),
    overwrite: bool = typer.Option(False, "--overwrite", "-f", help="기존 articles.txt 덮어쓰기"),
):
    """
    MINE-2를 위한 KGGen 실행 준비
    
    사용 예:
        python prepare_for_kggen.py --split test --download
        python prepare_for_kggen.py --split test --overwrite
    """
    print("=" * 80)
    print("🚀 MINE-2 (WikiQA) KGGen 실행 준비")
    print("=" * 80)
    print()
    
    # 1. 기사 다운로드 확인
    if not check_articles_exist():
        if download:
            download_articles(split)
        else:
            print("❌ 기사 파일이 없습니다.")
            print("   다음 명령으로 기사를 다운로드하세요:")
            print(f"   python _1_download_articles.py {split}")
            print("   또는 --download 플래그를 사용하세요:")
            print(f"   python prepare_for_kggen.py --split {split} --download")
            return
    
    # 2. articles.txt 생성
    create_articles_txt(split_name=split, overwrite=overwrite)
    
    print()
    print("=" * 80)
    print("✅ 준비 완료!")
    print("=" * 80)
    print()
    print("다음 단계: KGGen 실행")
    print()
    print(f"cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen")
    print()
    print(f"python3 run_kggen_dataset.py \\")
    print(f"    --input experiments/wikiqa/data/wiki_qa/articles.txt \\")
    print(f"    --outdir experiments/wikiqa/output/{split} \\")
    print(f"    --start 0")
    print()


if __name__ == "__main__":
    app()


