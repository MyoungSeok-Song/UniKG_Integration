import json
import ast
from pathlib import Path
from typing import Any, Iterable, Tuple, Set

# CaRB 제외한 4개 데이터셋의 3가지 버전 (RAW, SEMHASH, FULL)
BASE_DIR = Path("/Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen")

DATASETS = {
    "SCIERC": "SCIERC",
    "webnlg20": "webnlg20",
    "GenWiki-Hard": "GenWiki-Hard",
    "kelm_sub": "kelm_sub"
}

VERSIONS = ["gpt-5.1-raw", "gpt-5.1", "gpt-5.1-full"]

FILE_PATHS = []
for ds_name, ds_dir in DATASETS.items():
    for version in VERSIONS:
        file_path = BASE_DIR / ds_dir / version / "triples.txt"
        FILE_PATHS.append((ds_name, version, file_path))


def parse_line(line: str) -> Any:
    line = line.strip()
    if not line:
        return None

    try:
        return json.loads(line)
    except Exception:
        pass

    try:
        return ast.literal_eval(line)
    except Exception as e:
        raise ValueError(f"라인 파싱 실패: {e}")


def iter_triples(obj: Any) -> Iterable[Tuple[str, str, str]]:
    if not isinstance(obj, list):
        return
    for item in obj:
        if isinstance(item, (list, tuple)) and len(item) == 3:
            s, r, o = item
            yield str(s), str(r), str(o)


def process_file(path: Path):
    total_triples = 0                 # 중복 포함 트리플 수
    unique_triples: Set[Tuple[str, str, str]] = set()  # 중복 제거 트리플
    entities: Set[str] = set()        # subject + object 고유
    relations: Set[str] = set()       # relation 고유
    bad_lines = 0

    with path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue

            try:
                parsed = parse_line(line)
                for s, r, o in iter_triples(parsed):
                    total_triples += 1
                    unique_triples.add((s, r, o))
                    entities.add(s)
                    entities.add(o)
                    relations.add(r)
            except Exception:
                bad_lines += 1

    return total_triples, unique_triples, entities, relations, bad_lines


def main():
    print("=" * 100)
    print("📊 트리플 통계 분석: CaRB 제외 4개 데이터셋 × 3가지 버전 (RAW, SEMHASH, FULL)")
    print("=" * 100)
    print()

    # 결과 저장용 딕셔너리
    results_dict = {}

    # 데이터셋별로 처리
    for ds_name in DATASETS.keys():
        results_dict[ds_name] = {}
        
        for version in VERSIONS:
            # 해당 데이터셋과 버전에 맞는 파일 찾기
            file_path = None
            for ds, ver, path in FILE_PATHS:
                if ds == ds_name and ver == version:
                    file_path = path
                    break
            
            if file_path is None:
                continue
            
            if not file_path.exists():
                print(f"[WARN] 파일을 찾을 수 없습니다: {file_path}")
                continue

            total_triples, unique_triples, entities, relations, bad_lines = process_file(file_path)

            version_name = {
                "gpt-5.1-raw": "RAW",
                "gpt-5.1": "SEMHASH",
                "gpt-5.1-full": "FULL"
            }.get(version, version)
            
            # 결과를 딕셔너리에 저장
            results_dict[ds_name][version_name] = {
                "total": total_triples,
                "unique_triples": len(unique_triples),
                "unique_entities": len(entities),
                "unique_relations": len(relations),
                "bad_lines": bad_lines,
                "file": str(file_path)
            }

    # 표 형식으로 출력
    print("\n" + "=" * 140)
    print("📊 표 형식 결과")
    print("=" * 140)
    
    for ds_name in DATASETS.keys():
        if ds_name not in results_dict:
            continue
            
        print(f"\n{'=' * 140}")
        print(f"📁 {ds_name}")
        print(f"{'=' * 140}")
        print(f"{'버전':<15} │ {'total_triples':<20} │ {'unique_triples':<18} │ {'unique_entities':<18} │ {'unique_relations':<18} │ {'bad_lines':<12}")
        print("-" * 140)
        
        for version in ["RAW", "SEMHASH", "FULL"]:
            if version not in results_dict[ds_name]:
                continue
            data = results_dict[ds_name][version]
            print(f"{version:<15} │ {data['total']:<20} │ {data['unique_triples']:<18} │ {data['unique_entities']:<18} │ {data['unique_relations']:<18} │ {data['bad_lines']:<12}")
        
        # 변화량 계산
        if "RAW" in results_dict[ds_name] and "FULL" in results_dict[ds_name]:
            print("-" * 140)
            raw = results_dict[ds_name]["RAW"]
            full = results_dict[ds_name]["FULL"]
            
            triple_diff = full["unique_triples"] - raw["unique_triples"]
            entity_diff = full["unique_entities"] - raw["unique_entities"]
            relation_diff = full["unique_relations"] - raw["unique_relations"]
            bad_lines_diff = full["bad_lines"] - raw["bad_lines"]
            
            triple_pct = (triple_diff / raw["unique_triples"] * 100) if raw["unique_triples"] > 0 else 0
            entity_pct = (entity_diff / raw["unique_entities"] * 100) if raw["unique_entities"] > 0 else 0
            relation_pct = (relation_diff / raw["unique_relations"] * 100) if raw["unique_relations"] > 0 else 0
            
            print(f"{'RAW→FULL 변화':<15} │ {'':<20} │ {triple_diff:+d} ({triple_pct:+.2f}%){'':<6} │ {entity_diff:+d} ({entity_pct:+.2f}%){'':<6} │ {relation_diff:+d} ({relation_pct:+.2f}%){'':<6} │ {bad_lines_diff:+d}")
    
    print("\n" + "=" * 140)
    print("✅ 분석 완료")
    print("=" * 140)


if __name__ == "__main__":
    main()

