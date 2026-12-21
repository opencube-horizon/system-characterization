#!/usr/bin/env bash

function bits_to_gbits {
	"$(python3 -c "print(f'{$1 / 1e9:.12f}')")"
}

function help() {
  local binary="$1"
  __usage="
Usage: $(basename "$binary") [OPTIONS]

Options:
  --hosts       <host-list>   List of hosts to test against, comma-delimited
  --outpath     <path>        Path to output base folder
  --server-args <args>        Arguments for server
  --client-args <args>        Arguments for client
  --tests       <test-list>   List of tests, comma-delimited
  --iterations  <N>           Number of iterations per test
  --help
"
  echo "$__usage"
}


ITERATIONS=10
NODES=(cn01 cn02)
HOSTNAME=$(cat /etc/hostname)
CXI_BASEPATH='/usr/bin'

CXI_TESTS=(cxi_read_bw cxi_write_bw cxi_send_bw
	         cxi_read_lat cxi_write_lat cxi_send_lat)

CXI_SERVER_ARGS=
CXI_CLIENT_ARGS="--size=1:4194304"
CXI_CLIENT_ARGS_BW="--size=1:524288"
BASEDIR="measurements_$HOSTNAME""_$(date +%y-%m-%dT%H%M)"
OUTDIR="$(pwd)"
NUMACTL="/usr/bin/numactl"
PROFILE=""


# option parsing code adapted from Robert Siemer, https://stackoverflow.com/a/29754866, CC BY-SA 4.0
! getopt --test > /dev/null
if [[ ${PIPESTATUS[0]} -ne 4 ]]; then
    exit 1
fi

LONGOPTS=hosts:,outpath:,server-args:,client-args:,client-args-bw:,tests:,iterations:,help,numactl:,profile:
OPTIONS=
! PARSED=$(getopt --options=$OPTIONS --longoptions=$LONGOPTS --name "$0" -- "$@")
if [[ ${PIPESTATUS[0]} -ne 0 ]]; then
    exit 1
fi

eval set -- "$PARSED"
while true; do
    case "$1" in
      --outpath)
        OUTDIR="$2"
        shift 2 ;;
      --hosts)
        IFS="," read -ra NODES <<< "$2"
        shift 2 ;;
      --server-args)
        CXI_SERVER_ARGS="$CXI_SERVER_ARGS $2"
        shift 2 ;;
      --client-args)
        CXI_CLIENT_ARGS="$CXI_CLIENT_ARGS $2"
        shift 2 ;;
      --client-args-bw)
        CXI_CLIENT_ARGS_BW="$CXI_CLIENT_ARGS_BW $2"
        shift 2 ;;
      --tests)
        IFS="," read -ra CXI_TESTS <<< "$2"
        shift 2 ;;
      --profile)
        PROFILE="$2"
        shift 2 ;;
      --numactl)
        NUMACTL="$2"
        shift 2 ;;
      --iterations)
        ITERATIONS="$2"
        shift 2 ;;
      --help)
        help "$0"
        exit 1
        ;;
      --)
        shift
        break
        ;;
      *)
				echo "$@"
	      echo "Programming error"
	      help "$0"
	      exit 3
	      ;;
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
mkdir --parents "$BASEPATH"

SCRIPT_CONTENT=$(xz --compress --keep --to-stdout "${BASH_SOURCE[0]}" | base64)
BINARY_VERSION=$(ssh "${NODES[0]}" "$CXI_BASEPATH/${CXI_TESTS[0]}" --version)
read -r -d '' meta_info << EOF
Measurement Start Timestamp: \`$(date +%c) ($(date +%s))\`
Server Arguments: \`$CXI_SERVER_ARGS\`
Client Arguments: \`$CXI_CLIENT_ARGS\`
Nodes: $(printf '%s,' "${NODES[@]}")
Iterations: $ITERATIONS
Measurement tools: $(printf '%s,' "${CXI_TESTS[@]}") (Version: \`$BINARY_VERSION\`)
Measurement script (xz + base64):
---
$SCRIPT_CONTENT
---
EOF

echo "$meta_info" > "$BASEPATH/meta.md"

if [[ ! -z "$PROFILE" ]]; then
  source "$PROFILE"
else
  NUMACTL_ARGS="-C 4"
fi

server_node_idx=0
client_node_idx=1

echo "Writing output data to $BASEPATH"

for test_idx in "${!CXI_TESTS[@]} "
do
  outfolder="$BASEPATH/${CXI_TESTS[$test_idx]}"
  mkdir --parents "$outfolder"

	executable="$CXI_BASEPATH/${CXI_TESTS[$test_idx]}"

  args="$CXI_CLIENT_ARGS"
  if [[ "${CXI_TESTS[$test_idx]}" == *bw ]]; then
    args="$CXI_CLIENT_ARGS_BW"
  fi

  for i in $(seq 1 "$ITERATIONS"); do
	  printf "\r[$((test_idx+1))/${#CXI_TESTS[@]} - %-2s/$ITERATIONS] %-50s" "$i" "${CXI_TESTS[$test_idx]}"
    ssh -f "${NODES[$server_node_idx]}" "$NUMACTL" "$NUMACTL_ARGS" "timeout 180" "$executable $CXI_SERVER_ARGS" >/dev/null 2>&1
    sleep 3
    ssh "${NODES[$client_node_idx]}" "$NUMACTL" "$NUMACTL_ARGS" "timeout 180" "$executable $args ${NODES[$server_node_idx]}" \
      >> "$outfolder/measurement_$i.dat"
  done
done
echo ""
