#!/usr/bin/env python3
"""
MINE-2 평가를 위한 다양한 방법론 출력 포맷 변환 스크립트

사용법:
    python convert_to_mine2_format.py \
        --input-dir /path/to/input \
        --method graphjudge \
        --output-dir data/wiki_qa/kgs_graphjudge \
        --csv-file data/wiki_qa/test_clean.csv
"""

import json
import ast
import argparse
import os
from pathlib import Path
from typing import List, Tuple, Dict, Any
import pandas as pd


def sanitize_filename(title: str) -> str:
    """파일명으로 사용할 수 없는 문자를 제거/치환"""
    # Windows/Mac/Linux에서 파일명으로 사용할 수 없는 문자 제거
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        title = title.replace(char, '_')
    # 공백을 언더스코어로 치환
    title = title.replace(' ', '_')
    # 연속된 언더스코어 제거
    while '__' in title:
        title = title.replace('__', '_')
    # 앞뒤 언더스코어 제거
    title = title.strip('_')
    return title


def parse_triples_from_line(line: str) -> List[Tuple[str, str, str]]:
    """다양한 형식의 트리플 문자열을 파싱"""
    line = line.strip()
    if not line:
        return []
    
    # 방법 1: JSON 형식
    try:
        data = json.loads(line)
        if isinstance(data, list):
            triples = []
            for item in data:
                if isinstance(item, list) and len(item) == 3:
                    triples.append(tuple(item))
            return triples
    except:
        pass
    
    # 방법 2: Python 리스트 문자열 (ast.literal_eval)
    try:
        data = ast.literal_eval(line)
        if isinstance(data, list):
            triples = []
            for item in data:
                if isinstance(item, (list, tuple)) and len(item) == 3:
                    triples.append(tuple(item))
            return triples
    except:
        pass
    
    return []


def convert_graphjudge_format(input_data: Any, article_title: str) -> Dict[str, Any]:
    """GraphJudge 출력을 MINE-2 포맷으로 변환"""
    triples = []
    
    # 입력 데이터 형식에 따라 처리
    if isinstance(input_data, list):
        # 리스트 형식: [["s", "p", "o"], ...]
        for item in input_data:
            if isinstance(item, (list, tuple)) and len(item) == 3:
                triples.append(list(item))
    elif isinstance(input_data, str):
        # 문자열 형식: 파싱 필요
        triples_list = parse_triples_from_line(input_data)
        triples = [list(t) for t in triples_list]
    elif isinstance(input_data, dict):
        # 딕셔너리 형식: {"triples": [...]} 또는 {"relations": [...]}
        if "triples" in input_data:
            triples = input_data["triples"]
        elif "relations" in input_data:
            triples = input_data["relations"]
    
    # 엔티티 및 관계 추출
    entities = set()
    edges = set()
    
    for s, p, o in triples:
        entities.add(str(s))
        entities.add(str(o))
        edges.add(str(p))
    
    return {
        "entities": list(entities),
        "edges": list(edges),
        "relations": triples,
        "entity_clusters": None,
        "edge_clusters": None
    }


def convert_edc_format(input_data: Any, article_title: str) -> Dict[str, Any]:
    """EDC 출력을 MINE-2 포맷으로 변환"""
    triples = []
    
    # EDC는 일반적으로 라인별 파이썬 리스트 문자열
    if isinstance(input_data, str):
        triples_list = parse_triples_from_line(input_data)
        triples = [list(t) for t in triples_list]
    elif isinstance(input_data, list):
        # 이미 리스트 형식
        for item in input_data:
            if isinstance(item, (list, tuple)) and len(item) == 3:
                triples.append(list(item))
    
    # 엔티티 및 관계 추출
    entities = set()
    edges = set()
    
    for s, p, o in triples:
        entities.add(str(s))
        entities.add(str(o))
        edges.add(str(p))
    
    return {
        "entities": list(entities),
        "edges": list(edges),
        "relations": triples,
        "entity_clusters": None,
        "edge_clusters": None
    }


def convert_rakg_format(input_data: Any, article_title: str) -> Dict[str, Any]:
    """RAKG 출력을 MINE-2 포맷으로 변환"""
    triples = []
    
    # RAKG는 일반적으로 JSON 형식
    if isinstance(input_data, dict):
        # {"triples": [...]} 형식
        if "triples" in input_data:
            for triple in input_data["triples"]:
                if isinstance(triple, dict):
                    s = triple.get("subject", "")
                    p = triple.get("predicate", "")
                    o = triple.get("object", "")
                    triples.append([s, p, o])
                elif isinstance(triple, (list, tuple)) and len(triple) == 3:
                    triples.append(list(triple))
        # {"relations": [...]} 형식
        elif "relations" in input_data:
            triples = input_data["relations"]
    elif isinstance(input_data, list):
        # 리스트 형식
        for item in input_data:
            if isinstance(item, dict):
                s = item.get("subject", "")
                p = item.get("predicate", "")
                o = item.get("object", "")
                triples.append([s, p, o])
            elif isinstance(item, (list, tuple)) and len(item) == 3:
                triples.append(list(item))
    
    # 엔티티 및 관계 추출
    entities = set()
    edges = set()
    
    for s, p, o in triples:
        entities.add(str(s))
        entities.add(str(o))
        edges.add(str(p))
    
    return {
        "entities": list(entities),
        "edges": list(edges),
        "relations": triples,
        "entity_clusters": None,
        "edge_clusters": None
    }


def convert_generic_format(input_data: Any, article_title: str) -> Dict[str, Any]:
    """일반적인 형식을 자동 감지하여 변환"""
    triples = []
    
    # 다양한 형식 시도
    if isinstance(input_data, dict):
        # KGGen 형식인지 확인
        if "relations" in input_data and "entities" in input_data:
            # 이미 MINE-2 포맷
            return input_data
        # RAKG 형식 시도
        return convert_rakg_format(input_data, article_title)
    elif isinstance(input_data, list):
        # 리스트 형식
        for item in input_data:
            if isinstance(item, (list, tuple)) and len(item) == 3:
                triples.append(list(item))
            elif isinstance(item, dict):
                s = item.get("subject", item.get("s", ""))
                p = item.get("predicate", item.get("p", item.get("relation", "")))
                o = item.get("object", item.get("o", ""))
                if s and p and o:
                    triples.append([s, p, o])
    elif isinstance(input_data, str):
        # 문자열 형식: JSON 또는 Python 리스트
        triples_list = parse_triples_from_line(input_data)
        triples = [list(t) for t in triples_list]
    
    # 엔티티 및 관계 추출
    entities = set()
    edges = set()
    
    for s, p, o in triples:
        entities.add(str(s))
        entities.add(str(o))
        edges.add(str(p))
    
    return {
        "entities": list(entities),
        "edges": list(edges),
        "relations": triples,
        "entity_clusters": None,
        "edge_clusters": None
    }


def load_input_file(file_path: Path) -> Any:
    """입력 파일을 로드 (JSON, 텍스트 등)"""
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read().strip()
        
        # JSON 형식 시도
        try:
            return json.loads(content)
        except:
            pass
        
        # Python 리스트 형식 시도
        try:
            return ast.literal_eval(content)
        except:
            pass
        
        # 일반 텍스트로 반환
        return content


def convert_directory(
    input_dir: Path,
    output_dir: Path,
    method: str,
    csv_file: Path = None,
    file_mapping: Dict[str, str] = None
):
    """디렉터리 내의 모든 파일을 변환"""
    os.makedirs(output_dir, exist_ok=True)
    
    # 변환 함수 선택
    convert_funcs = {
        "graphjudge": convert_graphjudge_format,
        "edc": convert_edc_format,
        "rakg": convert_rakg_format,
        "generic": convert_generic_format,
    }
    
    convert_func = convert_funcs.get(method.lower(), convert_generic_format)
    
    # CSV 파일에서 기사 제목 매핑 로드
    article_mapping = {}
    if csv_file and csv_file.exists():
        df = pd.read_csv(csv_file)
        for _, row in df.iterrows():
            title = row.get("document_title", "")
            if title:
                article_mapping[sanitize_filename(title)] = title
    
    # 입력 파일 처리
    converted_count = 0
    error_count = 0
    
    # 입력 디렉터리의 모든 파일 처리
    input_files = list(input_dir.glob("*"))
    
    for input_file in input_files:
        if input_file.is_dir():
            continue
        
        try:
            # 입력 데이터 로드
            input_data = load_input_file(input_file)
            
            # 파일명에서 기사 제목 추출
            file_stem = input_file.stem  # 확장자 제거
            
            # 파일명 매핑 확인
            if file_mapping and file_stem in file_mapping:
                article_title = file_mapping[file_stem]
            elif file_stem in article_mapping:
                article_title = article_mapping[file_stem]
            else:
                # 파일명을 그대로 사용 (이미 sanitize된 경우)
                article_title = file_stem
            
            # 변환
            kg_data = convert_func(input_data, article_title)
            
            # 출력 파일 경로
            output_filename = sanitize_filename(article_title) + ".json"
            output_path = output_dir / output_filename
            
            # 저장
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(kg_data, f, indent=2, ensure_ascii=False)
            
            converted_count += 1
            print(f"✅ 변환 완료: {input_file.name} → {output_filename}")
            
        except Exception as e:
            error_count += 1
            print(f"❌ 변환 실패: {input_file.name} - {str(e)}")
    
    print(f"\n📊 변환 결과: 성공 {converted_count}개, 실패 {error_count}개")


def main():
    parser = argparse.ArgumentParser(
        description="다양한 방법론의 출력을 MINE-2 포맷으로 변환"
    )
    parser.add_argument(
        "--input-dir",
        type=str,
        required=True,
        help="입력 디렉터리 경로"
    )
    parser.add_argument(
        "--method",
        type=str,
        choices=["graphjudge", "edc", "rakg", "generic"],
        default="generic",
        help="입력 방법론 (graphjudge, edc, rakg, generic)"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        required=True,
        help="출력 디렉터리 경로"
    )
    parser.add_argument(
        "--csv-file",
        type=str,
        default=None,
        help="기사 제목 매핑을 위한 CSV 파일 (test_clean.csv 등)"
    )
    
    args = parser.parse_args()
    
    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    csv_file = Path(args.csv_file) if args.csv_file else None
    
    if not input_dir.exists():
        print(f"❌ 입력 디렉터리를 찾을 수 없습니다: {input_dir}")
        return 1
    
    print(f"📁 입력 디렉터리: {input_dir}")
    print(f"📁 출력 디렉터리: {output_dir}")
    print(f"🔧 방법론: {args.method}")
    if csv_file:
        print(f"📄 CSV 파일: {csv_file}")
    print()
    
    convert_directory(
        input_dir=input_dir,
        output_dir=output_dir,
        method=args.method,
        csv_file=csv_file
    )
    
    return 0


if __name__ == "__main__":
    exit(main())


