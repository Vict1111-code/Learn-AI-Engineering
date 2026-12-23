grep LISTEN ports.txt | tr -s ' ' | cut -d' ' -f4 | grep '^0\.0\.0\.0:' | cut -d: -f2 | grep -vxFf expected.txt | sort -n
