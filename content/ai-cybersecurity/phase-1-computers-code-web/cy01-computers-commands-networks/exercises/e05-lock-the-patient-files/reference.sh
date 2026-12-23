chmod 600 clinic/patients/*
chmod 700 clinic/patients
chmod 700 clinic/scripts/nightly-backup.sh
find clinic -type f -perm /004 | sort
