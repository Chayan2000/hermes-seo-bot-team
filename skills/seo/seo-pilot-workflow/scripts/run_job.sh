#!/bin/bash
# usage: run_job.sh <workdir> <jobname> [timeout_s] < code   -- prints <jobname>.out or TIMEOUT
D="$1/jobs"; n=$2; T=${3:-180}
rm -f "$D/$n.out"
cat > "$D/$n.tmp"; mv "$D/$n.tmp" "$D/$n.py"
for i in $(seq 1 $T); do [ -f "$D/$n.out" ] && { cat "$D/$n.out"; exit 0; }; sleep 1; done
echo TIMEOUT
