mkdir -p case/evidence case/notes case/report
cp from-clinic/* case/evidence
echo "Case opened: Hope Clinic" > case/notes/timeline.txt
echo "Evidence copied, originals untouched" >> case/notes/timeline.txt
