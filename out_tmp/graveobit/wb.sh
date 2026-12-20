#!/bin/sh
cd /c/users/derek/hunter-knotts/out_tmp/graveobit
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
fetch () {
  out="$1"; url="$2"
  for i in 1 2 3 4 5 6 7 8 9 10; do
    code=$(curl -s -L --compressed -A "$UA" -o "$out" -w "%{http_code}" "$url")
    sz=$(wc -c < "$out")
    echo "$(date +%H:%M:%S) $out try$i HTTP $code size=$sz"
    if [ "$code" = "200" ] && [ "$sz" -gt 8000 ]; then return 0; fi
    sleep 100
  done
  return 1
}
fetch luton.html "https://web.archive.org/web/20210227220147id_/https://elgin.ogs.on.ca/ancestor-indexes/cemetery-transcriptions/luton-cemetery/"
fetch ayl3034.html "https://web.archive.org/web/2021id_/https://elgin.ogs.on.ca/ancestor-indexes/newspaper-indexes/aylmer-express-indexes/aylmer-express-indexes-1930-1934/"
echo DONE
