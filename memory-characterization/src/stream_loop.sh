#!/usr/bin/env bash
set -e

function benchmark() {
    if [[ ! -z "$PROFILE" ]]; then
        # shellcheck disable=SC1090
        source "$PROFILE"
        for idx in "${IDXS[@]}"; do
            for i in $(seq 1 "$NUM_ITER"); do
            printf "\r%i/%i, %i/%i" "$i" "$NUM_ITER" "$idx" "${IDXS[-1]}"
            OMP_NUM_THREADS="$idx" OMP_PROC_BIND=true \
                "$NUMACTL" \
                --physcpubind "${GET_PINNING[${idx}]}" \
                --membind "$MEMBIND" "$STREAM"\
                    >"$BASEPATH/$idx""_$i.dat" 2>"$BASEPATH/$idx""_$i.err"
                if [[ ! -s "$BASEPATH/$idx""_$i.err" ]]; then
                    rm -f "$BASEPATH/$idx""_$i.err"
                fi
            done
        done

    else
        for num_cpu in "${CPUS[@]}"; do
            if [[ $num_cpu == "0" ]]; then
                continue
            fi

            for i in $(seq 0 "$NUM_ITER"); do
            printf "\r%i/%i" "$num_cpu" "$i"
                OMP_NUM_THREADS="$num_cpu" OMP_PLACES="close" "$STREAM" \
                    >"$BASEPATH/$num_cpu""_$i.dat" 2>"$BASEPATH/$num_cpu""_$i.err"
                if [[ ! -s "$BASEPATH/$num_cpu""_$i.err" ]]; then
                    rm -f "$BASEPATH/$num_cpu""_$i.err"
                fi
            done
        done
        echo ""
    fi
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

LONGOPTS="help,basedir:,stream:,cpus:,iter:,profile:,numactl:"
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
readarray -t CPUS < <(seq 1 $NUM_CPUS )
NUM_ITER=10
NUMACTL="/usr/bin/numactl"

eval set -- "$PARSED"
while true; do
    case "$1" in
    --help)
        show_help
        exit 0 ;;
    --basedir)
        BASE_PWD="$2"
        shift 2 ;;
    --profile)
        PROFILE="$2"
        shift 2 ;;
    --stream)
        STREAM="$2"
        shift 2 ;;
    --iter)
        NUM_ITER="$2"
        shift 2;;
    --numactl)
        NUMACTL="$2"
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
  STREAM
  NUM_ITER
  PROFILE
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