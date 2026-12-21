#!/bin/bash
D="uncsgroup.com outdoorunc.com fununc.com sportsunc.com newsunc.com gameunc.com financeunc.com dripunc.com fashionaunt.com casaaunt.com"
RE='(^|[,.])(uncsgroup|outdoorunc|fununc|sportsunc|newsunc|gameunc|financeunc|dripunc|fashionaunt|casaaunt)\.com'
A="rank-check/1.0"
cd /tmp
echo "== TRANCO"; curl -sSL -A "$A" -o t.zip https://tranco-list.eu/top-1m.csv.zip && unzip -o -q t.zip && wc -l top-1m.csv && grep -E "$RE" top-1m.csv; echo "tranco id: $(curl -s -A "$A" https://tranco-list.eu/top-1m-id)"
echo "== UMBRELLA"; curl -sSL -o u.zip https://s3-us-west-1.amazonaws.com/umbrella-static/top-1m.csv.zip && unzip -o -q -d u u.zip && wc -l u/top-1m.csv && grep -E "$RE" u/top-1m.csv | head
echo "== MAJESTIC"; curl -sSL -A "$A" -o m.csv https://downloads.majestic.com/majestic_million.csv && wc -l m.csv && grep -E "$RE" m.csv
echo "== SIMILARWEB"; for d in $D; do echo "$d: $(curl -s -A "$A" -H 'Accept: application/json' "https://data.similarweb.com/api/v1/data?domain=$d" | head -c 400)"; done
echo "== END"
