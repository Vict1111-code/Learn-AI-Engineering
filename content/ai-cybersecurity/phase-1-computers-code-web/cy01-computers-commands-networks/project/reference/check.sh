#!/usr/bin/env bash
# Usage: bash check.sh evidence-main
set -eu
cd "$1"
ADDRESS='[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+'

failed=$(grep -c "Failed password" auth.log || true)
busiest=$(grep "Failed password" auth.log | grep -oE "$ADDRESS" | sort | uniq -c | sort -rn | head -n 1 | tr -s ' ' | cut -d' ' -f3)
got_in=$(grep "Accepted password" auth.log | grep -cF " $busiest " || true)
readable=$(find clinic -type f -perm /004 | wc -l)
writable=$(find clinic -type f -perm /002 | wc -l)
ports=$(grep LISTEN ports.txt | tr -s ' ' | cut -d' ' -f4 | grep '^0\.0\.0\.0:' | cut -d: -f2 | grep -vxFf expected.txt | sort -n | tr '\n' ' ')
from_tmp=$(grep -c ' /tmp/' processes.txt || true)

echo "SECURITY CHECK: $1"
echo "Failed logins: $failed"
echo "Busiest address: $busiest"
echo "Logins by the busiest address: $got_in"
echo "Files others can read: $readable"
echo "Files others can change: $writable"
echo "Unexpected open ports: $ports"
echo "Programs started from /tmp: $from_tmp"
echo "Page address: $(grep 'IPv4:' pageload.txt | cut -d' ' -f3)"
echo "Page encryption: $(grep -oE 'TLSv[0-9.]+' pageload.txt | head -n 1)"
echo "Page status: $(grep '^< HTTP' pageload.txt | cut -d' ' -f3)"
echo "Page cookies: $(grep -c '^< Set-Cookie' pageload.txt || true)"
