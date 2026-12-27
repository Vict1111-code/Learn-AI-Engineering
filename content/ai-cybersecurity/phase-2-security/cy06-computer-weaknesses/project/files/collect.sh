#!/usr/bin/env bash
# Describes THIS computer in one text, for audit.py. It only reads, and changes nothing.
#
#     sudo bash collect.sh > own.txt
#
# Without sudo, some parts are empty. The result is a map of your computer. Do not publish it.
export LC_ALL=C PATH="$PATH:/usr/sbin:/sbin"

command -v ss > /dev/null || { echo "The program ss is missing: sudo apt install iproute2" >&2; exit 2; }
[ "$(id -u)" = 0 ] || echo "Without sudo, some parts will be empty." >&2

part() { printf '=== %s ===\n' "$1"; }

part info
echo "name $(uname -n)"
echo "system $(. /etc/os-release && echo "$PRETTY_NAME")"
echo "taken $(date +%Y-%m-%dT%H:%M)"

part packages
dpkg-query -W -f '${db:Status-Abbrev}\t${Package}\t${Version}\n' | awk -F'\t' '$1 ~ /^ii/ {print $2 "\t" $3}' | sort -u

part listening
ss -tulnH 2>/dev/null | tr -s ' '

part sshd
# In reading order: the small files first, because the first line of the main file reads them.
for file in /etc/ssh/sshd_config.d/*.conf /etc/ssh/sshd_config; do
  [ -e "$file" ] && [ ! -r "$file" ] && echo "I may not read $file" >&2
  [ -r "$file" ] && { echo "# from $file"; grep -v -i '^[[:space:]]*include' "$file"; echo; }
done

part passwd
cat /etc/passwd

part group
cat /etc/group

part password_status
passwd -S -a 2>/dev/null

# What does root start by itself? Jobs with a fixed time, and services that run as root.
runs=$(
  {
    grep -hsvE '^[[:space:]]*(#|$)|^[A-Z_]+=' /etc/crontab /etc/cron.d/* | awk '$6 == "root"' | grep -oE '/[^ ;|&>"'"'"')]+'
    crontab -l -u root 2>/dev/null | grep -vE '^[[:space:]]*(#|$)' | grep -oE '/[^ ;|&>"'"'"')]+'
    find /etc/cron.hourly /etc/cron.daily /etc/cron.weekly /etc/cron.monthly -type f ! -name .placeholder 2>/dev/null
    for unit in /etc/systemd/system/*.service; do
      [ -f "$unit" ] && ! grep -qE '^User=' "$unit" && grep -hE '^Exec(Start|StartPre|StartPost)=' "$unit" | sed -E 's/^[A-Za-z]+=[-@:+!]*//' | awk '{print $1}'
    done
  } | sort -u | while read -r path; do [ -f "$path" ] && realpath "$path"; done | sort -u
)

part root_runs
[ -n "$runs" ] && echo "$runs"

part files
{
  echo "$runs" | while read -r path; do
    while [ -n "$path" ]; do echo "$path"; [ "$path" = / ] && break; path=$(dirname "$path"); done
  done
  find / -xdev -type f -perm -4000 2>/dev/null
  ls -d /etc/shadow /root/.ssh /etc/ssh/ssh_host_*_key /etc/*/*.env 2>/dev/null
} | sort -u | while read -r path; do [ -n "$path" ] && find "$path" -maxdepth 0 -printf '%m %u %g %y %p\n'; done

part sudoers
cat /etc/sudoers /etc/sudoers.d/* 2>/dev/null | grep -vE '^[[:space:]]*(#|@|$)'

part backups
echo "[]"
