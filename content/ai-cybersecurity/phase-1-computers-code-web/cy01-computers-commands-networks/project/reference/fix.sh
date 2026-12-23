#!/usr/bin/env bash
# Usage: bash fix.sh evidence-main
set -eu
cd "$1"
chmod 600 clinic/patients/* clinic/staff/salaries.csv
chmod 700 clinic/patients clinic/scripts/nightly-backup.sh
chmod 644 clinic/public/* 
echo "Others can still read:"
find clinic -type f -perm /004 | sort
echo "Others can still change:"
find clinic -type f -perm /002 | sort
