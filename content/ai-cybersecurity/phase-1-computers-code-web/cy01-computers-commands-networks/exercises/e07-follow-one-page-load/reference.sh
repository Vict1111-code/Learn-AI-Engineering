echo "address: $(grep 'IPv4:' pageload.txt | cut -d' ' -f3)" > summary.txt
echo "tls: $(grep -oE 'TLSv[0-9.]+' pageload.txt | head -n 1)" >> summary.txt
echo "status: $(grep '^< HTTP' pageload.txt | cut -d' ' -f3)" >> summary.txt
echo "cookies: $(grep -c '^< Set-Cookie' pageload.txt)" >> summary.txt
