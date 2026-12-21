#!/usr/bin/bash

function bits_to_gbits {
	echo $(python3 -c "print(f'{$1 / 1e9:.12f}')")
}


# option parsing code adapted from Robert Siemer, https://stackoverflow.com/a/29754866, CC BY-SA 4.0
! getopt --test > /dev/null 
if [[ ${PIPESTATUS[0]} -ne 4 ]]; then
    exit 1
fi

LONGOPTS=hosts:,netperf:,outpath:
OPTIONS=
! PARSED=$(getopt --options=$OPTIONS --longoptions=$LONGOPTS --name "$0" -- "$@")
if [[ ${PIPESTATUS[0]} -ne 0 ]]; then
    exit 1
fi

ITERATIONS=10
HOSTNAME=$(cat /etc/hostname)
BASEDIR="measurements_netperf_$HOSTNAME""_$(date +%y-%m-%dT%H%M)"
OUTDIR=$(pwd)
HOSTS=(cn09 cn10)
NETPERF=/usr/bin

eval set -- "$PARSED"
while true; do
    case "$1" in
      --outpath)
        OUTDIR="$2"
        shift 2 ;;
      --hosts)
        IFS="," read -ra HOSTS <<< "$2"
        shift 2 ;;
      --netperf)
        NETPERF="$2"
        
        shift 2 ;;
      --)
        shift
        break ;;
      *)
		echo "$@"
	    echo "Programming error"
	    exit 3
    esac
done

# if $OUTDIR/$BASEDIR exists, try $OUTDIR/$BASEDIR-$i until not exists
_basedir="$BASEDIR"
i=1
while true; do
  if [[ -d "$OUTDIR/$_basedir" ]]; then
        _basedir="$BASEDIR-$i"
    i=$((i+1))
  else break
  fi
done
BASEDIR="$_basedir"
BASEPATH="$OUTDIR/$BASEDIR"
echo "Writing output data to $BASEPATH"

mkdir --parents "$BASEPATH"


NETPERF_SERVER_ARGS=
NETPERF_CLIENT_ARGS="-t TCP_RR -l 10 -- -o min_latency,mean_latency,max_latency,stddev_latency"

TIMEOUT="timeout -k 180 120" # Note: make sure timeout values (-k for KILL, last for normal) are large enough for iperf3 to finish!

OUTFILE=$BASEPATH/out.csv
echo "server;client;min_latency;mean_latency;max_latency;stddev_latency" >> $OUTFILE

SCRIPT_CONTENT=$(xz -z -c -k "${BASH_SOURCE[0]}" | base64)
read -r -d '' meta_info << EOF
Measurement Start Timestamp: \`$(date +%c) ($(date +%s))\`
Server Arguments: \`$NETPERF_SERVER_ARGS\`
Client Arguments: \`$NETPERF_CLIENT_ARGS\`
Measurement tool: \`$NETPERF\` (Version: \`$(ssh ${HOSTS[0]} $NETPERF/netperf -V)\`)
Measurement script (xz + base64):
---
$SCRIPT_CONTENT
---
EOF

echo "$meta_info" > "$BASEPATH/meta.md"

for server in "${HOSTS[@]}"
do
	ssh -f "$server" "$TIMEOUT" "$NETPERF/netserver $NETPERF_SERVER_ARGS" >/dev/null 2>&1
	sleep 1s
	for client in "${HOSTS[@]}"
	do
		if [[ "$server" == "$client" ]]; then continue
		fi

		printf "$server -> $client"

		client_out=$(ssh "$client" "$TIMEOUT" "$NETPERF/netperf -H $server $NETPERF_CLIENT_ARGS")
		printf "$client_out" >> "$BASEPATH/netperf_$server""_$client.txt"

		latency=$(printf "$client_out"|tail -n 1|sed 's/,/;/g') # floats and comma as separator doesn't match - fix netperf output

		echo "$server;$client;$latency" >> "$OUTFILE"
		echo ": $latency"
	done
	ssh -f "$server" "$TIMEOUT" "pkill netserver" # netserver doesn't have an "exit after test" option, so do it manually

	echo ""
done
