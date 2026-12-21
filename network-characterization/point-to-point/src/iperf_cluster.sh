#!/usr/bin/bash

function bits_to_gbits {
	echo $(python3 -c "print(f'{$1 / 1e9:.12f}')")
}


# option parsing code adapted from Robert Siemer, https://stackoverflow.com/a/29754866, CC BY-SA 4.0
! getopt --test > /dev/null 
if [[ ${PIPESTATUS[0]} -ne 4 ]]; then
    exit 1
fi

LONGOPTS=hosts:,iperf:,outpath:
OPTIONS=
! PARSED=$(getopt --options=$OPTIONS --longoptions=$LONGOPTS --name "$0" -- "$@")
if [[ ${PIPESTATUS[0]} -ne 0 ]]; then
    exit 1
fi

ITERATIONS=10
HOSTNAME=$(cat /etc/hostname)
BASEDIR="measurements_iperf_$HOSTNAME""_$(date +%y-%m-%dT%H%M)"
OUTDIR=$(pwd)
HOSTS=(cn09 cn10)
IPERF=iperf3

eval set -- "$PARSED"
while true; do
    case "$1" in
      --outpath)
        OUTDIR="$2"
        shift 2 ;;
      --hosts)
        IFS="," read -ra HOSTS <<< "$2"
        shift 2 ;;
      --iperf)
        if [[ $(basename $2) == "iperf3" ]]; then
          IPERF="$2"
        else
          IPERF="$2/bin/iperf3"
        fi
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


IPERF_SERVER_ARGS=
IPERF_CLIENT_ARGS="--parallel 8 --time 10 --omit 10 --json --zerocopy"

TIMEOUT="timeout -k 120 90" # Note: make sure timeout values (-k for KILL, last for normal) are large enough for iperf3 to finish!
OUTFILE="$BASEPATH/out.csv"

SCRIPT_CONTENT=$(xz -z -c -k "${BASH_SOURCE[0]}" | base64)
read -r -d '' meta_info << EOF
Measurement Start Timestamp: \`$(date +%c) ($(date +%s))\`
Server Arguments: \`$IPERF_SERVER_ARGS\`
Client Arguments: \`$IPERF_CLIENT_ARGS\`
Measurement tool: \`$IPERF\` (Version: \`$(ssh ${HOSTS[0]} $IPERF --version)\`)
Measurement script (xz + base64):
---
$SCRIPT_CONTENT
---
EOF

echo "$meta_info" > "$BASEPATH/meta.md"


echo "from;to;sent_gbits;received_gbits" >> $OUTFILE

myuid=$(ssh "${HOSTS[0]}" "id -u")
for server in "${HOSTS[@]}"
do
	for client in "${HOSTS[@]}"
	do
		
		if [[ "$server" == "$client" ]]; then
			continue
		fi

		ssh "$server" "pkill --uid $myuid iperf3"
		ssh "$client" "pkill --uid $myuid iperf3"

		echo "$server -> $client"
		
		ssh -f "$server" "$TIMEOUT" "$IPERF -s -1 $IPERF_SERVER_ARGS" >/dev/null 2>&1
		sleep 1s
		
		client_out=$(ssh "$client" "$TIMEOUT" "$IPERF -c $server $IPERF_CLIENT_ARGS")
		
		client_sent=$(printf "$client_out"|jq '.end.sum_sent.bits_per_second')
		client_received=$(printf "$client_out"|jq '.end.sum_received.bits_per_second')

		
		printf "$client_out" >> "$BASEPATH/iperf_$server""_$client.json"
		echo "$server;$client;$(bits_to_gbits "$client_sent");$(bits_to_gbits "$client_received")" >> "$OUTFILE"
	done
	echo ""
done