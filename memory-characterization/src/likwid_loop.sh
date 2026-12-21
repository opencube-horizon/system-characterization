#!/usr/bin/env bash
set -e

function benchmark() {
    if (( "${#LIKWID_ARGS[@]}" != 0 )); then
        for i in "${!LIKWID_ARGS[@]}"; do 
            printf "\r%i/%i" "$i" "${#LIKWID_ARGS[@]}"
            "$LIKWID" -t "$LIKWID_BENCH" ${LIKWID_ARGS[$i]} \
                >"$BASEPATH/$i.dat" 2>"$BASEPATH/$i.err"
        done
    else
        for num_cpu in "${CPUS[@]}"; do
            if [[ $num_cpu == "0" ]]; then
                continue
            fi
            printf "\r%i" "$num_cpu"
            "$LIKWID" -t "$LIKWID_BENCH" \
              -w "M0:$SIZE:$num_cpu" \
              -w "M1:$SIZE:$num_cpu" \
              -w "M2:$SIZE:$num_cpu" \
              -w "M3:$SIZE:$num_cpu" \
                >"$BASEPATH/$num_cpu.dat" 2>"$BASEPATH/$num_cpu.err"
        done
    fi
    
    echo ""
}

function show_help() {
  cat << EOF
Run libfabric fi_mon_sampler benchmark

Options:
 --basedir          <path>    Path to base directory for storing benchmark results
 --help             

EOF
}

# shellcheck disable=SC2251
! getopt --test > /dev/null
if [[ ${PIPESTATUS[0]} -ne 4 ]]; then
    echo "'getopt --test' failed in this environment."
    exit 1
fi

LONGOPTS="help,basedir:,likwid:,likwid-benchmark:,likwid-args:,cpus:,size:"
OPTIONS=
# shellcheck disable=SC2251
! PARSED=$(getopt --options="$OPTIONS" --longoptions="$LONGOPTS" --name "$0" -- "$@")
if [[ ${PIPESTATUS[0]} -ne 0 ]]; then
    # e.g. return value is 1
    #  then getopt has complained about wrong arguments to stdout
    exit 2
fi



HOSTNAME=$(uname -n)
BASE_PWD="$PWD/data"
NUM_CPUS=$(lscpu -e=CPU|wc -l)
NUM_CPUS=$(( NUM_CPUS-1 ))
SIZE="4GB"
readarray -t CPUS < <(seq 1 $NUM_CPUS )

LIKWID_ARGS=()

eval set -- "$PARSED"
while true; do
    case "$1" in
    --help)
        show_help
        exit 0 ;;
    --basedir)
        BASE_PWD="$2"
        shift 2 ;;
    --size)
        SIZE="$2"
        shift 2 ;;
    --likwid)
        LIKWID="$2"
        shift 2 ;;
    --likwid-benchmark)
        LIKWID_BENCH="$2"
        shift 2 ;;
    --likwid-args)
        LIKWID_ARGS+=("$2")
        shift 2 ;;
    --cpus)
        if [[ "$2" =~ ":" ]]; then
            readarray -t CPUS < <(seq 0 "${2:1}" $(( NUM_CPUS )) )
        else
            readarray -d , -t CPUS < <(echo -n "$2") # use echo to strip newline
        fi
        shift 2 ;;
    --)
      shift 
      break 
      ;;
    *)
      echo "Programming error, remaining args: $*"
      show_help
      exit 3
      ;;
    esac
done

BASEDIR="measurements_$HOSTNAME""_$(date +%y-%m-%dT%H%M)"
OUTDIR="$BASE_PWD"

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

echo "Will write to: $BASEPATH"
mkdir --parent "$BASEPATH"

echo "Running benchmark"
benchmark

VARIABLES=(
  HOSTNAME
  NUM_CPUS
  CPUS
  LIKWID_ARGS
  LIKWID
  LIKWID_BENCH
)
for var in "${VARIABLES[@]}"; do
    echo "$var: ${!var}" >> "$BASEPATH/meta.md"
done

SCRIPT_CONTENT=$(xz --compress --keep --to-stdout "${BASH_SOURCE[0]}" | base64)
cat >> "$BASEPATH/meta.md" << EOL

Measurement script (xz + base64):
---
$SCRIPT_CONTENT
---
EOL