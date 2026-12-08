#!/bin/bash
# Print one page to pdf/<name>.pdf at a fixed page height.  usage: ./pr.sh name height
cd "$(dirname "$0")"; mkdir -p pdf
n=$1; h=$2
awk -v h="$h" '!d && /<\/head>/{sub(/<\/head>/,"<style>@page{size:1600px "h"px;margin:0}html,body{-webkit-print-color-adjust:exact;print-color-adjust:exact}</style></head>");d=1}1' $n.html > p_$n.html
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --use-angle=swiftshader --enable-unsafe-swiftshader --virtual-time-budget=40000 --hide-scrollbars --allow-file-access-from-files --force-device-scale-factor=1 --window-size=1600,$h --no-pdf-header-footer --print-to-pdf="$(cygpath -w "$PWD/pdf/$n.pdf")" "file:///$(cygpath -m "$PWD")/p_$n.html" 2>/dev/null
rm -f p_$n.html
python -I -c "import pypdf,sys;n=len(pypdf.PdfReader(sys.argv[1]).pages);print(sys.argv[1],n,'' if n==1 else '<-- OVERFLOW: raise the height')" pdf/$n.pdf
