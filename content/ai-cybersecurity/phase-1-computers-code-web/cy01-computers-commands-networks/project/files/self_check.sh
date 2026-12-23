#!/usr/bin/env bash
# Checks your check.sh and fix.sh before you submit. It tells you WHAT is wrong, not the answer.
#
#   bash self_check.sh | tee self_check.txt        then commit self_check.txt
set -u
cd "$(dirname "$0")"
pass=0; total=0
say() { total=$((total + 1)); if [ "$1" = 1 ]; then pass=$((pass + 1)); echo "PASS  $2"; else echo "FAIL  $2"; fi; }
sum() { printf '%s' "$1" | tr -s ' ' | sed 's/ *$//' | sha256sum | cut -c1-12; }

labels=("Failed logins" "Busiest address" "Logins by the busiest address" "Files others can read" "Files others can change" "Unexpected open ports" "Programs started from /tmp" "Page address" "Page encryption" "Page status" "Page cookies")
main_sums=(6208ef0f7750 d861b7e91033 6b86b273ff34 2c624232cdd2 d4735e3a265e 6cb8381aba87 6b86b273ff34 37650fa10135 b47d03f5a620 27badc983df1 d4735e3a265e)
north_sums=(4ec9599fc203 3d595255b46e 5feceb66ffc8 4e07408562be 6b86b273ff34 6c237681e709 5feceb66ffc8 e183220b699c e3b0c44298fc 6b3c238ebcf1 5feceb66ffc8)

for f in check.sh fix.sh README.md report.md page-load.md network-map.md; do
  if [ -s "$f" ]; then say 1 "$f is there"; else say 0 "$f is missing or empty"; fi
done
for b in main north; do
  bash make_evidence.sh "$b" > /dev/null || { bash make_evidence.sh "$b"; exit 1; }
  got=$(bash check.sh "evidence-$b" 2>/dev/null)
  if [ "$b" = main ]; then want=("${main_sums[@]}"); else want=("${north_sums[@]}"); fi
  for i in "${!labels[@]}"; do
    line=$(printf '%s\n' "$got" | grep -m1 -F "${labels[$i]}:" || true)
    value="${line#*:}"; value="${value# }"
    if [ -z "$line" ]; then say 0 "$b: there is no line that starts with '${labels[$i]}:'"
    elif [ "$(sum "$value")" = "${want[$i]}" ]; then say 1 "$b: ${labels[$i]}"
    else say 0 "$b: ${labels[$i]} is not right (you printed '$value')"; fi
  done
done

mode() { stat -c %a "$1" 2>/dev/null; }
e=evidence-main/clinic
before=$(cat "$e"/public/* "$e"/patients/* | sha256sum)
bash fix.sh evidence-main > /dev/null 2>&1
ok=1; for f in "$e"/patients/*; do [ "$(mode "$f")" = 600 ] || ok=0; done
say $ok "after fix.sh: every patient file is 600"
say "$([ "$(mode $e/patients)" = 700 ] && echo 1 || echo 0)" "after fix.sh: the patients folder is 700"
say "$([ "$(mode $e/staff/salaries.csv)" = 600 ] && echo 1 || echo 0)" "after fix.sh: the salary file is 600"
say "$([ "$(mode $e/scripts/nightly-backup.sh)" = 700 ] && echo 1 || echo 0)" "after fix.sh: the backup script is 700"
say "$([ "$(mode $e/public/price-list.txt)" = 644 ] && [ "$(mode $e/public/opening-hours.txt)" = 644 ] && [ "$(mode $e/forms/consent-form.txt)" = 644 ] && echo 1 || echo 0)" "after fix.sh: public files can be read by all and changed only by the owner"
say "$([ "$(cat "$e"/public/* "$e"/patients/* | sha256sum)" = "$before" ] && echo 1 || echo 0)" "fix.sh changed permissions only, never the contents"
bash make_evidence.sh main > /dev/null

echo
echo "$pass of $total checks passed"
[ "$pass" = "$total" ]
