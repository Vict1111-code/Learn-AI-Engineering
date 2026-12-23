find clinic -type f -perm /004 | sort > report/readable.txt
find clinic -type f -perm /002 | sort > report/writable.txt
