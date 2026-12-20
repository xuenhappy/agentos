#!/usr/bin/env bash
set -eu
name=$1
tag=build/$name
archive=$tag.pdf
if [ "$name" = main ]; then archive=build/AgentOS.pdf; fi
mkdir -p build
repeat='Rerun to get|rerun LaTeX|undefined references|re\)run BibTeX'
for run in 1 2 3 4; do
    echo "XeLaTeX $name ($run)"
    xelatex -no-shell-escape -no-pdf -interaction=nonstopmode -halt-on-error \
        -output-directory=build "$name.tex" > "$tag-console.log" || { tail -32 "$tag-console.log"; exit 1; }
    if [ "$run" -eq 1 ]; then
        (cd build && BIBINPUTS=".:..:" bibtex "$name") > "$tag-bib.log" || { tail -20 "$tag-bib.log"; exit 1; }
        continue
    fi
    if ! grep -Eq "$repeat" "$tag.log"; then break; fi
done
if grep -E "$repeat|Overfull |Missing character|multiply defined|^! " "$tag.log"; then exit 1; fi
xdvipdfmx -V 7 -o "$tag-staged.pdf" "$tag.xdv" > "$tag-pdf.log" 2>&1 || { tail -c 800 "$tag-pdf.log"; exit 1; }
pdfinfo "$tag-staged.pdf" | grep Pages
mv "$tag-staged.pdf" "$archive"
