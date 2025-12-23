#!/usr/bin/env python3
"""
Llama-3.1-8B-Instruct를 사용한 KG 추출 파이프라인
llama.py 스타일로 구성하여 성능 최적화
Ollama API 사용 (Apple Silicon GPU 최적화)
"""
import os
import json
import re
from pathlib import Path
from typing import List, Dict, Tuple, Set
from collections import defaultdict
import requests
from tqdm import tqdm
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans
from scipy.spatial.distance import cdist
from rank_bm25 import BM25Okapi
from sklearn.metrics.pairwise import cosine_similarity
from semhash import SemHash
import inflect

# ===== 경로 설정 =====
BASE_DIR = Path(__file__).resolve().parent
# 원본 텍스트 파일 위치 (datasets/construction 폴더)
CONSTRUCTION_DIR = BASE_DIR.parent.parent / "datasets" / "construction"
# 또는 현재 디렉토리 (fallback)
DATASETS = {
    "CaRB": CONSTRUCTION_DIR / "CaRB-Expert" if (CONSTRUCTION_DIR / "CaRB-Expert").exists() else BASE_DIR / "CaRB",
    "GenWiki": CONSTRUCTION_DIR / "GenWiki-Hard" if (CONSTRUCTION_DIR / "GenWiki-Hard").exists() else BASE_DIR / "GenWiki",
    "KELM-sub": CONSTRUCTION_DIR / "kelm_sub" if (CONSTRUCTION_DIR / "kelm_sub").exists() else BASE_DIR / "KELM-sub",
    "SCIERC": CONSTRUCTION_DIR / "SCIERC" if (CONSTRUCTION_DIR / "SCIERC").exists() else BASE_DIR / "SCIERC",
    "webnlg20": CONSTRUCTION_DIR / "webnlg20" if (CONSTRUCTION_DIR / "webnlg20").exists() else BASE_DIR / "webnlg20",
}
OUTPUT_DIR = BASE_DIR / "llama_output"
OUTPUT_DIR.mkdir(exist_ok=True)


# ===== JSONL 로드/저장 (llama.py 스타일) =====
def load_jsonl(path: Path) -> List[Dict]:
    """JSONL 파일 로드"""
    data = []
    if not path.exists():
        print(f"[WARN] {path} does not exist")
        return data
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                data.append(json.loads(line))
            except json.JSONDecodeError:
                # 텍스트 파일인 경우
                data.append({"text": line})
    print(f"[LOAD] {path.name}: {len(data)} samples")
    return data


def save_jsonl(path: Path, data: List[Dict]):
    """JSONL 파일 저장"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for item in data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    print(f"[SAVE] {path}: {len(data)} items")


def load_text_lines(path: Path) -> List[str]:
    """텍스트 파일을 라인별로 로드"""
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    return lines


# ===== Llama Chat 템플릿 (llama.py 스타일) =====
SYSTEM_PROMPT_KG = (
    "You are an expert knowledge graph extraction model. "
    "Extract entities and relations from text accurately and thoroughly. "
    "Always respond with valid JSON."
)


def apply_llama_chat_template(user_prompt: str, system_prompt: str = None) -> List[Dict]:
    """Llama 3.1 Instruct chat 템플릿 적용 (Ollama용 메시지 형식)"""
    if system_prompt is None:
        system_prompt = SYSTEM_PROMPT_KG
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    return messages


# ===== 엔티티 추출 프롬프트 (KGGen TextEntities 참고) =====
def build_entity_extraction_prompt(text: str) -> str:
    """엔티티 추출 프롬프트 (KGGen의 TextEntities 시그니처 내용)"""
    prompt = f"""Extract key entities from the source text. Extracted entities are subjects or objects.
This is for an extraction task, please be THOROUGH and accurate to the reference text.

Return JSON:
{{
  "entities": ["entity1", "entity2", ...]
}}

Source text:
{text}
""".strip()
    return prompt


# ===== 관계 추출 프롬프트 (KGGen ExtractTextRelations 참고) =====
def build_relation_extraction_prompt(text: str, entities: List[str]) -> str:
    """관계 추출 프롬프트 (KGGen의 ExtractTextRelations 시그니처 내용)"""
    entities_str = "\n".join(f"- {e}" for e in entities[:100])  # 너무 많으면 잘라냄
    if len(entities) > 100:
        entities_str += f"\n... and {len(entities) - 100} more entities"
    
    prompt = f"""Extract subject-predicate-object triples from the source text.
Subject and object must be from entities list. Entities provided were previously extracted from the same source text.
This is for an extraction task, please be thorough, accurate, and faithful to the reference text.

Entities:
{entities_str}

Return JSON:
{{
  "relations": [
    {{"subject": "...", "predicate": "...", "object": "..."}},
    ...
  ]
}}

Source text:
{text}
""".strip()
    return prompt


# ===== 중복 제거 프롬프트 (KGGen Deduplicate 참고) =====
def build_dedup_prompt(item: str, relevant_items: List[str], item_type: str = "entity") -> str:
    """중복 제거 프롬프트 (KGGen의 Deduplicate 시그니처 내용)"""
    plural_type = "entities" if item_type == "entity" else "relations"
    singular_type = "entity" if item_type == "entity" else "relation"
    
    items_str = "\n".join(f"- {item}" for item in relevant_items[:16])
    
    prompt = f"""Find duplicate {plural_type} for the item and an alias that best represents the duplicates.
Duplicates are those that are the same in meaning, such as with variation in tense, plural form, stem form, case, abbreviation, shorthand.
Return an empty list if there are none.

Item to check: {item}

Candidate {plural_type}:
{items_str}

Return JSON:
{{
  "duplicates": ["duplicate1", "duplicate2", ...],
  "alias": "best_{singular_type}_name"
}}

Rules:
- Return exact matches to items in the candidate set
- Choose the best {singular_type} name to represent the duplicates, ideally from the candidate set
- If no duplicates, return empty list for duplicates and the original item as alias
""".strip()
    return prompt


# ===== JSON 파싱 헬퍼 =====
def parse_json_from_text(text: str) -> Dict:
    """텍스트에서 JSON 블록 추출"""
    text = text.strip()
    # JSON 블록 찾기
    try:
        # {...} 패턴 찾기
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return json.loads(match.group())
    except:
        pass
    
    # 실패하면 전체 텍스트를 JSON으로 시도
    try:
        return json.loads(text)
    except:
        return {}


# ===== Ollama API 추론 =====
OLLAMA_BASE_URL = "http://localhost:11434/api"

def call_ollama(
    model_name: str,
    messages: List[Dict],
    max_tokens: int = 512,
    temperature: float = 0.0,
) -> str:
    """Ollama API 호출 (단일 요청)"""
    url = f"{OLLAMA_BASE_URL}/chat"
    payload = {
        "model": model_name,
        "messages": messages,
        "options": {
            "num_predict": max_tokens,
            "temperature": temperature,
        },
        "stream": False,
    }
    
    try:
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        result = response.json()
        return result.get("message", {}).get("content", "")
    except Exception as e:
        print(f"[ERROR] Ollama API call failed: {e}")
        raise


def run_inference_batch(
    model_name: str,
    messages_list: List[List[Dict]],
    max_new_tokens: int = 512,
    batch_size: int = 4,
    temperature: float = 0.0,
) -> List[str]:
    """배치 추론 (Ollama API)"""
    results = []
    
    for i in tqdm(range(0, len(messages_list), batch_size), desc="Inference batches"):
        batch_messages = messages_list[i:i + batch_size]
        
        # Ollama는 배치 처리를 지원하지 않으므로 순차 처리
        for messages in batch_messages:
            generated = call_ollama(
                model_name=model_name,
                messages=messages,
                max_tokens=max_new_tokens,
                temperature=temperature,
            )
            results.append(generated)
    
    return results


# ===== SEMHASH 중복 제거 (KGGen 참고) =====
class SemHashDeduplicator:
    """SEMHASH 기반 중복 제거"""
    
    def __init__(self, threshold: float = 0.95):
        self.threshold = threshold
        self.inflect_engine = inflect.engine()
        # SemHash는 from_records로 초기화해야 함 (직접 초기화 불가)
    
    def normalize(self, text: str) -> str:
        """텍스트 정규화"""
        import unicodedata
        return unicodedata.normalize("NFKC", text)
    
    def singularize(self, text: str) -> str:
        """단수형 변환"""
        tokens = []
        for tok in text.split():
            sing = self.inflect_engine.singular_noun(tok)
            tokens.append(sing if isinstance(sing, str) and sing else tok)
        return " ".join(tokens).strip()
    
    def deduplicate(self, items: List[str]) -> Tuple[List[str], Dict[str, str]]:
        """SEMHASH로 중복 제거 (KGGen의 DeduplicateList 방식 참고)"""
        if not items:
            return [], {}
        
        # Normalize and singularize each string (KGGen 방식)
        original_map = {}  # 원본 -> 정규화된 항목
        items_map = {}      # 정규화된 항목 -> 원본 (첫 번째 원본)
        normalized_items = set()
        
        for item in items:
            normalized = self.normalize(item)
            singular = self.singularize(normalized)
            original_map[item] = singular
            if singular not in items_map:
                items_map[singular] = item  # 첫 번째 원본만 저장
            normalized_items.add(singular)
        
        # SemHash.from_records로 초기화 (KGGen 방식)
        semhash = SemHash.from_records(records=list(normalized_items))
        deduplication_result = semhash.self_deduplicate(threshold=self.threshold)
        
        # 중복된 항목들 매핑 (KGGen 방식)
        for duplicate in deduplication_result.duplicates:
            normalized_dup = duplicate.record
            if duplicate.duplicates and len(duplicate.duplicates) > 0 and len(duplicate.duplicates[0]) > 0:
                duplicate_value = duplicate.duplicates[0][0]  # 대표 항목
                if normalized_dup in items_map and duplicate_value in items_map:
                    items_map[normalized_dup] = items_map[duplicate_value]
        
        # 선택된 항목들 (중복 제거된 항목)
        deduplicated = []
        item_to_canonical = {}
        
        for selected in deduplication_result.selected:
            normalized = selected.record
            if normalized in items_map:
                canonical = items_map[normalized]
                deduplicated.append(canonical)
        
        # 모든 원본 항목에 대해 canonical 매핑 생성
        for item in items:
            normalized = original_map[item]
            if normalized in items_map:
                item_to_canonical[item] = items_map[normalized]
            else:
                item_to_canonical[item] = item
        
        return deduplicated, item_to_canonical


# ===== FULL Dedup 클러스터링 (KGGen LLMDeduplicate 참고) =====
class FullDeduplicator:
    """FULL deduplication: SEMHASH + KMeans + LLM (Ollama)"""
    
    def __init__(self, retrieval_model, model_name: str, semhash_threshold=0.95):
        self.retrieval_model = retrieval_model
        self.model_name = model_name
        self.semhash_dedup = SemHashDeduplicator(semhash_threshold)
    
    def get_relevant_items(self, query: str, items: List[str], embeddings, bm25, top_k=16) -> List[str]:
        """BM25 + 임베딩으로 관련 아이템 검색"""
        if not items:
            return []
        
        # BM25
        query_tokens = query.lower().split()
        bm25_scores = bm25.get_scores(query_tokens)
        
        # Embedding
        query_embedding = self.retrieval_model.encode([query], show_progress_bar=False)
        embedding_scores = cosine_similarity(query_embedding, embeddings).flatten()
        
        # Rank fusion
        combined_scores = 0.5 * bm25_scores + 0.5 * embedding_scores
        top_indices = np.argsort(combined_scores)[::-1][:top_k]
        return [items[i] for i in top_indices]
    
    def cluster(self, items: List[str], cluster_size=128) -> List[List[str]]:
        """KMeans 클러스터링"""
        if not items:
            return []
        
        embeddings = self.retrieval_model.encode(items, show_progress_bar=True)
        n_samples = len(embeddings)
        num_clusters = max(1, n_samples // cluster_size)
        
        kmeans = KMeans(
            n_clusters=num_clusters,
            init="random",
            n_init=1,
            max_iter=20,
            tol=0.0,
            algorithm="lloyd",
            random_state=42,
        )
        kmeans.fit(embeddings.astype(np.float32))
        centroids = kmeans.cluster_centers_
        
        # 각 포인트를 가장 가까운 centroid에 할당
        distances = cdist(embeddings, centroids)
        assignments = np.argsort(distances, axis=1)
        
        clusters: List[List[int]] = [[] for _ in range(num_clusters)]
        assigned = np.zeros(n_samples, dtype=bool)
        
        for rank in range(num_clusters):
            for i in range(n_samples):
                if assigned[i]:
                    continue
                cluster_id = assignments[i, rank]
                if len(clusters[cluster_id]) < cluster_size:
                    clusters[cluster_id].append(i)
                    assigned[i] = True
        
        # 미할당 아이템 처리
        unassigned = np.where(~assigned)[0]
        if len(unassigned) > 0:
            clusters.append(unassigned.tolist())
        
        # 인덱스를 실제 아이템으로 변환
        return [[items[idx] for idx in cluster] for cluster in clusters]
    
    def deduplicate_cluster(
        self, cluster: List[str], item_type: str = "entity"
    ) -> Tuple[Set[str], Dict[str, Set[str]]]:
        """클러스터 내 중복 제거 (LLM 사용)"""
        cluster = cluster.copy()
        items = set()
        item_clusters = {}
        
        # 임베딩 및 BM25 준비
        if not cluster:
            return items, item_clusters
        
        embeddings = self.retrieval_model.encode(cluster, show_progress_bar=False)
        bm25_tokenized = [text.lower().split() for text in cluster]
        bm25 = BM25Okapi(bm25_tokenized)
        
        while len(cluster) > 0:
            item = cluster.pop()
            relevant_items = self.get_relevant_items(item, cluster, embeddings, bm25, top_k=16)
            
            # LLM으로 중복 판단 (Ollama API)
            prompt = build_dedup_prompt(item, relevant_items, item_type)
            messages = apply_llama_chat_template(prompt)
            
            # Ollama API 호출
            generated = call_ollama(
                model_name=self.model_name,
                messages=messages,
                max_tokens=256,
                temperature=0.0,
            )
            result = parse_json_from_text(generated)
            
            alias = result.get("alias", item)
            duplicates = result.get("duplicates", [])
            duplicates = [d for d in duplicates if d in cluster]
            
            items.add(alias)
            if duplicates:
                item_clusters[alias] = {item}
                for dup in duplicates:
                    cluster.remove(dup)
                    item_clusters[alias].add(dup)
            else:
                item_clusters[item] = {item}
        
        return items, item_clusters
    
    def deduplicate(
        self, entities: Set[str], relations: Set[Tuple[str, str, str]]
    ) -> Tuple[Set[str], Set[Tuple[str, str, str]]]:
        """FULL deduplication 실행"""
        # 1. SEMHASH 먼저
        entity_list = list(entities)
        print(f"[DEDUP] Starting SEMHASH deduplication for {len(entity_list)} entities...")
        dedup_entities, entity_map = self.semhash_dedup.deduplicate(entity_list)
        print(f"[DEDUP] SEMHASH completed: {len(dedup_entities)} entities remaining")
        
        # 2. LLM-based dedup
        print(f"[DEDUP] Starting KMeans clustering for {len(dedup_entities)} entities...")
        entity_clusters_list = self.cluster(dedup_entities, cluster_size=128)
        print(f"[DEDUP] Clustering completed: {len(entity_clusters_list)} clusters")
        final_entities = set()
        entity_clusters_dict = {}
        
        for cluster_idx, cluster in enumerate(entity_clusters_list):
            print(f"[DEDUP] Processing entity cluster {cluster_idx + 1}/{len(entity_clusters_list)} ({len(cluster)} items)...")
            cluster_entities, cluster_map = self.deduplicate_cluster(cluster, "entity")
            final_entities.update(cluster_entities)
            entity_clusters_dict.update(cluster_map)
        
        # 3. Relations 업데이트
        final_relations = set()
        for s, p, o in relations:
            # Entity 매핑 적용
            s = entity_clusters_dict.get(s, s)
            o = entity_clusters_dict.get(o, o)
            final_relations.add((s, p, o))
        
        return final_entities, final_relations


# ===== 메인 파이프라인 =====
def process_dataset(
    dataset_name: str,
    dataset_path: Path,
    mode: str,  # "raw", "none", or "full"
    model_name: str = "llama3.1:8b",  # Ollama 모델 이름
    batch_size: int = 4,  # Ollama는 배치 처리 지원 안 함 (순차 처리)
    max_new_tokens: int = 512,
):
    """단일 데이터셋 처리 (Ollama API 사용)"""
    print(f"\n{'='*60}")
    print(f"Processing: {dataset_name} (mode={mode})")
    print(f"{'='*60}")
    
    # Ollama 모델 확인 및 다운로드
    print(f"[INFO] Using Ollama model: {model_name}")
    try:
        # Ollama 모델 목록 확인
        response = requests.get(f"{OLLAMA_BASE_URL}/tags", timeout=10)
        if response.status_code == 200:
            models = [m.get("name", "") for m in response.json().get("models", [])]
            if model_name not in models:
                print(f"[INFO] Model {model_name} not found. Pulling...")
                pull_response = requests.post(
                    f"{OLLAMA_BASE_URL}/pull",
                    json={"name": model_name},
                    timeout=600,  # 다운로드는 시간이 걸릴 수 있음
                )
                if pull_response.status_code != 200:
                    print(f"[ERROR] Failed to pull model: {pull_response.text}")
                    raise ValueError(f"Failed to pull model {model_name}")
                print(f"[INFO] Model {model_name} pulled successfully")
        else:
            print(f"[WARN] Could not check Ollama models. Assuming {model_name} is available.")
    except Exception as e:
        print(f"[WARN] Ollama connection check failed: {e}")
        print(f"[INFO] Assuming model {model_name} is available. If not, run: ollama pull {model_name}")
    
    # Retrieval model (FULL 모드용)
    retrieval_model = None
    if mode == "full":
        print("[INFO] Loading retrieval model for FULL dedup...")
        retrieval_model = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")
    
    # 데이터 로드 - 다양한 형식 지원
    texts = []
    
    # 1. articles.txt 우선 시도 (일반적인 데이터셋 형식)
    articles_file = dataset_path / "articles.txt"
    if articles_file.exists():
        texts = load_text_lines(articles_file)
        print(f"[INFO] Loaded from articles.txt")
    
    # 2. input.txt 또는 기타 *.txt 파일 시도
    if not texts:
        text_files = list(dataset_path.glob("input.txt")) + list(dataset_path.glob("*.txt"))
        text_files = [f for f in text_files if f.name not in ["triples.txt", "articles.txt"]]  # triples.txt, articles.txt 제외
        
        if text_files:
            # 첫 번째 텍스트 파일 사용
            texts = load_text_lines(text_files[0])
            print(f"[INFO] Loaded from {text_files[0].name}")
    
    # 3. JSONL 파일 시도
    if not texts:
        jsonl_files = list(dataset_path.glob("*.jsonl"))
        if jsonl_files:
            data = load_jsonl(jsonl_files[0])
            texts = [item.get("text", item.get("content", str(item))) for item in data]
            print(f"[INFO] Loaded from {jsonl_files[0].name}")
    
    # 4. graphs 폴더에서 원본 텍스트 찾기 (이미 생성된 그래프가 있는 경우)
    if not texts:
        graphs_dir = dataset_path / "gpt-5.1" / "graphs"
        if graphs_dir.exists():
            # 원본 텍스트는 없지만 그래프만 있는 경우 - 스킵
            print(f"[WARN] Only graphs found, no source text for {dataset_name}")
            print(f"[INFO] If you have source text, create input.txt in {dataset_path}")
            return
    
    if not texts:
        print(f"[ERROR] No input text found for {dataset_name}")
        print(f"[INFO] Expected files: input.txt, *.jsonl, or text files in {dataset_path}")
        return
    
    print(f"[INFO] Loaded {len(texts)} texts")
    
    # 출력 디렉토리 (raw 모드는 "raw"로, 나머지는 모드명 그대로)
    mode_suffix = "raw" if mode == "raw" else f"llama-3.1-8b-{mode}"
    output_dir = OUTPUT_DIR / dataset_name / mode_suffix
    output_dir.mkdir(parents=True, exist_ok=True)
    graphs_dir = output_dir / "graphs"
    graphs_dir.mkdir(exist_ok=True)
    triples_path = output_dir / "triples.txt"
    
    all_triples = []
    
    # 각 텍스트 처리
    for idx, text in enumerate(tqdm(texts, desc=f"Processing {dataset_name}")):
        try:
            # 1. 엔티티 추출 (Ollama API)
            entity_prompt = build_entity_extraction_prompt(text)
            entity_messages = apply_llama_chat_template(entity_prompt)
            
            entity_generated = call_ollama(
                model_name=model_name,
                messages=entity_messages,
                max_tokens=max_new_tokens,
                temperature=0.0,
            )
            entity_result = parse_json_from_text(entity_generated)
            entities = entity_result.get("entities", [])
            
            if not entities:
                print(f"[WARN] No entities extracted for text {idx}, saving empty triples")
                # 엔티티가 없어도 빈 배열로 저장 (라인 번호 일치를 위해)
                all_triples.append([])
                # 빈 그래프도 저장
                graph_data = {
                    "entities": [],
                    "relations": [],
                    "edges": [],
                }
                with open(graphs_dir / f"graph_{idx:06d}.json", "w", encoding="utf-8") as f:
                    json.dump(graph_data, f, ensure_ascii=False, indent=2)
                continue
            
            # 2. 관계 추출 (Ollama API)
            relation_prompt = build_relation_extraction_prompt(text, entities)
            relation_messages = apply_llama_chat_template(relation_prompt)
            
            relation_generated = call_ollama(
                model_name=model_name,
                messages=relation_messages,
                max_tokens=max_new_tokens,
                temperature=0.0,
            )
            relation_result = parse_json_from_text(relation_generated)
            relations_data = relation_result.get("relations", [])
            
            # 트리플 변환
            triples = [(r.get("subject", ""), r.get("predicate", ""), r.get("object", ""))
                      for r in relations_data if all(k in r for k in ["subject", "predicate", "object"])]
            
            entities_set = set(entities)
            relations_set = set(triples)
            
            # 3. Deduplication
            if mode == "raw":
                # 중복 제거 없음 (원본 그대로)
                pass
            elif mode == "full" and retrieval_model:
                dedup = FullDeduplicator(retrieval_model, model_name)
                entities_set, relations_set = dedup.deduplicate(entities_set, relations_set)
            elif mode == "none":
                # SEMHASH만
                semhash_dedup = SemHashDeduplicator()
                dedup_entities, entity_map = semhash_dedup.deduplicate(list(entities_set))
                entities_set = set(dedup_entities)
                # Relations 업데이트
                new_relations = set()
                for s, p, o in relations_set:
                    s = entity_map.get(s, s)
                    o = entity_map.get(o, o)
                    new_relations.add((s, p, o))
                relations_set = new_relations
            
            # 저장
            graph_data = {
                "entities": list(entities_set),
                "relations": [list(t) for t in relations_set],
                "edges": list({r[1] for r in relations_set}),
            }
            
            with open(graphs_dir / f"graph_{idx:06d}.json", "w", encoding="utf-8") as f:
                json.dump(graph_data, f, ensure_ascii=False, indent=2)
            
            all_triples.append(list(relations_set))
            
        except Exception as e:
            print(f"[ERROR] Processing text {idx} failed: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # triples.txt 저장
    with open(triples_path, "w", encoding="utf-8") as f:
        for triples in all_triples:
            f.write(json.dumps(triples, ensure_ascii=False) + "\n")
    
    print(f"[SAVE] Results saved to {output_dir}")
    print(f"  - Graphs: {graphs_dir}")
    print(f"  - Triples: {triples_path}")


def main():
    """메인 실행 함수"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Llama-3.1-8B KG Extraction Pipeline")
    parser.add_argument("--datasets", nargs="+", default=list(DATASETS.keys()),
                       help="Datasets to process (default: all)")
    parser.add_argument("--modes", nargs="+", default=["raw", "none", "full"],
                       choices=["raw", "none", "full"],
                       help="Deduplication modes: raw (no dedup), none (SEMHASH only), full (SEMHASH + LLM) (default: raw, none, full)")
    parser.add_argument("--model", default="llama3.1:8b",
                       help="Ollama model name (default: llama3.1:8b)")
    parser.add_argument("--batch-size", type=int, default=4,
                       help="Batch size for inference (default: 2)")
    
    args = parser.parse_args()
    
    print("="*60)
    print("Llama-3.1-8B KG Extraction Pipeline")
    print("="*60)
    print(f"Datasets: {args.datasets}")
    print(f"Modes: {args.modes}")
    print(f"Model: {args.model}")
    print(f"Batch size: {args.batch_size}")
    print("="*60)
    
    # 각 데이터셋 x 모드 조합 처리
    for dataset_name in args.datasets:
        if dataset_name not in DATASETS:
            print(f"[WARN] Unknown dataset: {dataset_name}, skipping...")
            continue
        
        dataset_path = DATASETS[dataset_name]
        if not dataset_path.exists():
            print(f"[WARN] Dataset path not found: {dataset_path}, skipping...")
            continue
        
        for mode in args.modes:
            try:
                process_dataset(
                    dataset_name=dataset_name,
                    dataset_path=dataset_path,
                    mode=mode,
                    model_name=args.model,
                    batch_size=args.batch_size,
                )
            except Exception as e:
                print(f"[ERROR] Failed to process {dataset_name} (mode={mode}): {e}")
                import traceback
                traceback.print_exc()
                continue
    
    print("\n" + "="*60)
    print("All processing completed!")
    print("="*60)


if __name__ == "__main__":
    main()

