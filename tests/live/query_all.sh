#!/bin/bash

# William J Borom
# "Wild Boar"
# 11DEC2026

cd "$(dirname "$0")" || exit 1

ENTITIES=(
    "test-cot-ellipse-001"
    "test-cot-circle-001"
    "test-cot-polygon-001"
    "test-cot-rectangle-001"
)

PASSED=0
FAILED=0

for ENTITY in "${ENTITIES[@]}"; do

    echo ""
    echo "========================================"
    echo "Querying: $ENTITY"
    echo "========================================"

    if python3 query_entities.py "$ENTITY"; then

        echo "PASSED: $ENTITY"
        PASSED=$((PASSED + 1))

    else

        echo "FAILED: $ENTITY"
        FAILED=$((FAILED + 1))

    fi

done

echo ""
echo "========================================"
echo "QUERY TEST SUMMARY"
echo "========================================"
echo "Total:  ${#ENTITIES[@]}"
echo "Passed: $PASSED"
echo "Failed: $FAILED"

if [ "$FAILED" -gt 0 ]; then
    exit 1
fi