tail -n +2 processes.txt | sort -k4 -rn | head -n 3 | cut -d' ' -f4,5
grep ' /tmp/' processes.txt
