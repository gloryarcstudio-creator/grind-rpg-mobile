# bash fall333.sh ПРЕФИКС [кадры] [Q]
cd /root/ember/tools; P=$1; T=${2:-20,34,50,66,84,110}
run(){ PORT=$1 timeout 130 node c333d.js $P $2 $T 2>&1 | grep -E "FAIL|Err"; }
(run 8791 golem; run 8791 king)& (run 8792 frost; run 8792 necro)& (run 8793 dragon; run 8793 bear)& wait
cd /tmp/shots; for s in "1 bear golem frost" "2 king dragon necro"; do set -- $s; n=$1; shift; python3 /tmp/mos.py ${P}_m$n 6 320 $(for b in $@; do for t in ${T//,/ }; do printf "${P}_${b}_%03d " $((10#$t)); done; done); done
