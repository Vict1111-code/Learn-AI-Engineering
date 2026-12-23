failed=$(grep -c "Failed password" auth.log)

echo "SECURITY CHECK"
echo "Failed logins: $failed"
