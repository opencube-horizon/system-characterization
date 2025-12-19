#!/usr/bin/bash

# option parsing code adapted from Robert Siemer, https://stackoverflow.com/a/29754866, CC BY-SA 4.0
! getopt --test > /dev/null 
if [[ ${PIPESTATUS[0]} -ne 4 ]]; then
    exit 1
fi

LONGOPTS=hosts:,mpi:,osu:,outpath:
OPTIONS=
! PARSED=$(getopt --options=$OPTIONS --longoptions=$LONGOPTS --name "$0" -- "$@")
if [[ ${PIPESTATUS[0]} -ne 0 ]]; then
    exit 1
fi

OSU_TESTS_PT2PT=(pt2pt/standard/osu_bw
				 			   pt2pt/standard/osu_bibw
				 				 pt2pt/standard/osu_latency)
OSU_TESTS_COLLECTIVES=(
					     collective/blocking/osu_gather
				       collective/blocking/osu_allgather
					     collective/blocking/osu_reduce
				       collective/blocking/osu_allreduce
				       collective/blocking/osu_alltoall
				       collective/blocking/osu_bcast
				       )

ITERATIONS=10
HOSTNAME=$(cat /etc/hostname)
BASEDIR="measurements_osu_$HOSTNAME""_$(date +%y-%m-%dT%H%M)"
OUTDIR=$(pwd)
HOSTS=(cn06 cn07 cn05)

OSU_GLOBAL_ARGS="--tail-lat --message-size :4194304"
OSU_GLOBAL_ARGS_BW="--tail-lat --message-size :524288"

MPI_ARGS=""
eval set -- "$PARSED"
while true; do
    case "$1" in
      --outpath)
        OUTDIR="$2"
        shift 2 ;;
      --hosts)
        IFS="," read -ra HOSTS <<< "$2"
        shift 2 ;;
      --mpi)
        if [[ $(basename $2) == "mpirun" ]]; then
          MPIRUN="$2"
        else
          MPIRUN="$2/bin/mpirun"
        fi
        shift 2 ;;
      --osu)
        OSU_BASEPATH="$2"
        shift 2 ;;
      --)
        shift
        break
        ;;	
      *)
				echo "$@"
	      echo "Programming error"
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
echo "Writing output data to $BASEPATH"

mkdir --parents "$BASEPATH"

OSU_VERSION=$(ssh "${HOSTS[1]}" "$OSU_BASEPATH/pt2pt/standard/osu_bw --version")
MPI_VERSION=$($MPIRUN --version 2>/dev/null)
SCRIPT_CONTENT=$(xz -z -c -k "${BASH_SOURCE[0]}" | base64)
read -r -d '' meta_info << EOF
Measurement Start Timestamp: \`$(date +%c) ($(date +%s))\`
mpirun: \`$MPIRUN\`
Nodes: \`${HOSTS[@]}\`
Measurement tool: \`$MPIRUN\` (Version: \`$MPI_VERSION\`)
OSU version: \`$OSU_VERSION\`
Measurement script (xz + base64):
---
$SCRIPT_CONTENT
---
EOF

echo "$meta_info" > "$BASEPATH/meta.md"

echo ""
echo "Point-to-Point tests"

for test_idx in "${!OSU_TESTS_PT2PT[@]}"
do
	test=${OSU_TESTS_PT2PT[test_idx]}
	test_fn=$(basename $test)
  outfolder="$BASEPATH/$test_fn"
  mkdir --parents "$outfolder"

  args="$OSU_GLOBAL_ARGS"
  if [[ "$test_fn" == *bw ]]; then
    args="$OSU_GLOBAL_ARGS_BW"
  fi

	for i in $(seq 1 "$ITERATIONS"); do
  	printf "\r[$((test_idx+1))/${#OSU_TESTS_PT2PT[@]} - %-2s/$ITERATIONS] %-50s" "$i" "$test"
    $MPIRUN $MPI_ARGS --host "${HOSTS[0]},${HOSTS[1]}" "$OSU_BASEPATH/$test" $args \
      >> "$outfolder/measurement_$i.dat"
  done
done
echo ""


echo ""
echo "Collective tests"

HOST_ALL=$(echo "${HOSTS[@]}" | tr ' ' ',')
for test_idx in "${!OSU_TESTS_COLLECTIVES[@]}"
do
	test=${OSU_TESTS_COLLECTIVES[test_idx]}
	test_fn=$(basename $test)
  outfolder="$BASEPATH/$test_fn"
  mkdir --parents "$outfolder"

  args="$OSU_GLOBAL_ARGS"
  if [[ "$test_fn" == *bw ]]; then
    args="$OSU_GLOBAL_ARGS_BW"
  fi

  for i in $(seq 1 "$ITERATIONS"); do
    printf "\r[$((test_idx+1))/${#OSU_TESTS_COLLECTIVES[@]} - %-2s/$ITERATIONS] %-50s" "$i" "$test"
    $MPIRUN $MPI_ARGS --host "$HOST_ALL" $OSU_BASEPATH/$test $args \
     >> "$outfolder/measurement_$i.dat"
  done
done
echo ""