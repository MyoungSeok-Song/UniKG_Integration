#!/bin/bash

# 5개 데이터셋을 각각 처리하는 스크립트
# CaRB, GenWiki, KELM-sub, SCIERC, webnlg20

cd /Users/songmyoungseok/Downloads/UniKG_Integration/evaluate/kg-gen

echo "============================================================"
echo "5개 데이터셋 Llama-3.1-8B KG 추출 시작"
echo "============================================================"
echo ""

# 각 데이터셋별로 실행
datasets=("CaRB" "GenWiki" "KELM-sub" "SCIERC" "webnlg20")
modes=("raw" "full")

for dataset in "${datasets[@]}"; do
    echo ""
    echo "============================================================"
    echo "처리 중: $dataset"
    echo "============================================================"
    
    for mode in "${modes[@]}"; do
        echo ""
        echo "--- 모드: $mode ---"
        python3 llama_pipeline.py --datasets "$dataset" --modes "$mode" --batch-size 2
    done
done

echo ""
echo "============================================================"
echo "모든 데이터셋 처리 완료!"
echo "============================================================"

