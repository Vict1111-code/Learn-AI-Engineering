#!/usr/bin/env bash
# Builds the practice evidence for the Hope Clinic project. Everything in it is made up.
#
#   bash make_evidence.sh main      creates evidence-main/   (the branch you report on)
#   bash make_evidence.sh north     creates evidence-north/  (a second branch, to prove your script is general)
#
# Run it on real Linux: GitHub Codespaces, WSL (inside your home folder, not /mnt/c) or a virtual machine.
set -eu
branch="${1:-main}"
out="evidence-$branch"
case "$branch" in main|north) ;; *) echo "Use: bash make_evidence.sh main   or   bash make_evidence.sh north"; exit 1 ;; esac

# Windows folders seen from WSL ignore chmod, and then the whole exercise is meaningless. Check first.
probe=$(mktemp -p . probe.XXXX); chmod 600 "$probe"; m1=$(stat -c %a "$probe"); chmod 644 "$probe"; m2=$(stat -c %a "$probe"); rm -f "$probe"
if [ "$m1$m2" != "600644" ]; then
  echo "This folder does not keep Linux permissions. Move the project into your Linux home folder (cd ~) and run this again."; exit 1
fi

if [ -e "$out" ]; then chmod -R u+rwX "$out"; rm -r "$out"; fi
mkdir -p "$out"/clinic/{patients,public,scripts,staff,forms}

put() { printf '%s\n' "$3" > "$out/$1"; chmod "$2" "$out/$1"; }       # path, permissions, content
fail() { echo "Jan $1 $2 $host sshd[$3]: Failed password for $4 from $5 port $6 ssh2"; }
okay() { echo "Jan $1 $2 $host sshd[$3]: Accepted password for $4 from $5 port $6 ssh2"; }

if [ "$branch" = main ]; then
  host=clinic-main
  {
    fail 12 07:58:40 533 ngozi 192.168.1.20 40110
    okay 12 07:58:51 533 ngozi 192.168.1.20 40110
    okay 12 08:03:02 540 bello 192.168.1.31 40555
    for i in $(seq 0 46); do
      names=(root admin test oracle "invalid user guest" printer backup)
      fail 13 "$(printf '02:%02d:%02d' $((10 + i / 20)) $((i * 3 % 60)))" $((700 + i)) "${names[$((i % 7))]}" 203.0.113.9 $((50100 + i * 2))
    done
    okay 13 02:12:31 748 printer 203.0.113.9 50196
    for i in $(seq 0 7); do fail 13 "$(printf '05:%02d:09' $((i * 7)))" $((790 + i)) root 198.51.100.77 $((61000 + i)); done
    okay 13 08:01:10 820 ngozi 192.168.1.20 40333
    fail 13 08:04:44 822 chuka 192.168.1.24 40871
    fail 13 08:04:52 822 chuka 192.168.1.24 40871
    okay 13 08:05:03 822 chuka 192.168.1.24 40871
    okay 13 17:40:00 901 bello 192.168.1.31 41002
  } > "$out/auth.log"

  put clinic/patients/ada-okon.txt 644 "Name: Ada Okon (made-up patient) | Test: malaria | Result: positive"
  put clinic/patients/musa-ibrahim.txt 644 "Name: Musa Ibrahim (made-up patient) | Visit: blood pressure"
  put clinic/patients/grace-ude.txt 600 "Name: Grace Ude (made-up patient) | Visit: antenatal"
  put clinic/patients/sani-bala.txt 664 "Name: Sani Bala (made-up patient) | Visit: typhoid"
  put clinic/public/opening-hours.txt 644 "Monday to Saturday, 8:00 to 17:00"
  put clinic/public/price-list.txt 646 "Consultation 3000 | Malaria test 1500"
  put clinic/scripts/nightly-backup.sh 757 "cp -r clinic /backup     # root runs this every night at 01:00"
  put clinic/staff/salaries.csv 644 "ngozi,120000"
  put clinic/staff/rota.txt 640 "Monday: Ngozi | Tuesday: Chuka"
  put clinic/forms/consent-form.txt 644 "I agree to treatment."
  ports="0.0.0.0:22 0.0.0.0:443 0.0.0.0:445 127.0.0.1:5432 0.0.0.0:3306 0.0.0.0:2222"
  procs="root|1|0.0|0.3|/sbin/init
root|801|0.0|0.4|/usr/sbin/sshd
ngozi|2210|3.1|41.5|/usr/lib/firefox/firefox
bello|2950|1.0|12.8|/usr/bin/thunderbird
ngozi|2333|0.2|6.0|/usr/bin/libreoffice
mysql|1200|0.4|9.1|/usr/sbin/mysqld
printer|2901|96.0|2.1|/tmp/.cache/kworkerd"
  addr=203.0.113.80; site=clinic.example; status="200 OK"; tls="* SSL connection using TLSv1.3 / TLS_AES_256_GCM_SHA384
* Server certificate:
*  subject: CN=clinic.example
*  expire date: Jan 20 23:59:59 2027 GMT"; port=443
  cookies="< Set-Cookie: session=8f3b91; Path=/
< Set-Cookie: lang=en; Path=/"
else
  host=clinic-north
  {
    for i in $(seq 0 11); do fail 14 "$(printf '03:00:%02d' $((i * 4)))" $((300 + i)) root 198.51.100.50 $((42000 + i)); done
    for i in $(seq 0 4); do fail 14 "$(printf '03:30:%02d' $((i * 9)))" $((330 + i)) admin 203.0.113.140 $((43000 + i)); done
    fail 14 08:10:00 400 amaka 192.168.5.11 40100
    okay 14 08:10:12 400 amaka 192.168.5.11 40100
  } > "$out/auth.log"
  put clinic/patients/ife-ojo.txt 604 "Name: Ife Ojo (made-up patient) | Visit: dental"
  put clinic/patients/new-patient.txt 666 "Name: Joy Eze (made-up patient) | Visit: eye test"
  put clinic/public/opening-hours.txt 644 "Monday to Friday, 9:00 to 16:00"
  put clinic/scripts/nightly-backup.sh 700 "cp -r clinic /backup"
  put clinic/staff/salaries.csv 640 "amaka,110000"
  ports="0.0.0.0:22 0.0.0.0:8080 127.0.0.1:3306"
  procs="root|1|0.0|0.3|/sbin/init
amaka|10|1.0|9.5|/usr/bin/chrome
amaka|11|1.0|22.0|/usr/bin/java
amaka|13|1.0|10.1|/usr/bin/zoom
root|14|0.1|0.1|/usr/bin/tmpwatch"
  addr=198.51.100.7; site=north.example; status="404 Not Found"; tls=""; port=80; cookies=""
fi

{
  echo "State  Recv-Q Send-Q Local Address:Port      Peer Address:Port"
  for p in $ports; do printf 'LISTEN 0      128    %-23s 0.0.0.0:*\n' "$p"; done
} > "$out/ports.txt"
printf '22\n443\n' > "$out/expected.txt"
{ echo "USER PID CPU MEM COMMAND"; echo "$procs" | tr '|' ' '; } > "$out/processes.txt"
{
  echo "* Host $site:$port was resolved."
  echo "* IPv4: $addr"
  echo "* Connected to $site ($addr) port $port"
  if [ -n "$tls" ]; then echo "$tls"; fi
  echo "> GET /appointments HTTP/1.1"
  echo "> Host: $site"
  echo "< HTTP/1.1 $status"
  echo "< Content-Type: text/html"
  if [ -n "$cookies" ]; then echo "$cookies"; fi
} > "$out/pageload.txt"
chmod 755 "$out"/clinic "$out"/clinic/*
echo "Created $out/ (made-up evidence, safe to share)."
