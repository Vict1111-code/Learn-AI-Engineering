failed=$(grep -c "Failed password" auth.log)
busiest=$(grep "Failed password" auth.log | grep -oE '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' | sort | uniq -c | sort -rn | head -n 1 | tr -s ' ' | cut -d' ' -f3)
readable=$(find clinic -type f -perm /004 | wc -l)
writable=$(find clinic -type f -perm /002 | wc -l)

echo "SECURITY CHECK"
echo "Failed logins: $failed"
echo "Busiest address: $busiest"
echo "Files others can read: $readable"
echo "Files others can change: $writable"
