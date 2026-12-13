#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
for version in before after; do
    package=filmoteka
    if [ "$version" = before ]; then package=../02-seminar-stratified-design/filmoteka; fi
    python3 diagrams/callgraph.py "$package" "diagrams/layers_$version.py" "diagrams/callgraph-$version"
    for graph in callgraph focus; do
        base=diagrams/$graph-$version
        dot -Tsvg "$base.dot" -o "$base.svg"
    done
done
