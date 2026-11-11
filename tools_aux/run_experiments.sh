#!/bin/bash
# Uso: ./run_experiments.sh <carpeta_escenarios> [timeout_s]
# Requiere el entorno cargado (source /opt/ros/jazzy/setup.bash && source install/setup.bash).

DEBUG=0
args=()
for a in "$@"; do
    case "$a" in
        --debug) DEBUG=1 ;;
        *)       args+=("$a") ;;
    esac
done
set -- "${args[@]}"

SCEN_DIR=$(realpath "${1:?Uso: $0 <carpeta_escenarios> [timeout_s]}")
TIMEOUT=${2:-300}                        # timeout por escenario (s)

PKG="matask_bringup"
LAUNCH="matask.launch.py"
SCEN_ARG="scenario"              
SCRIPT_DIR="$(dirname "$(realpath "$0")")"
SRC_DIR="$(dirname "$SCRIPT_DIR")"                 # .../ros2_ws/src
LOG_DIR=${LOG_DIR:-$SRC_DIR/logs}
RES_DIR=${RES_DIR:-$SRC_DIR/tools_aux/results}
ANALYZER="$SCRIPT_DIR/analyze_logs.py"

WS_DIR="$(dirname "$SRC_DIR")"                      # .../ros2_ws
set +u
source /opt/ros/jazzy/setup.bash
source "$WS_DIR/install/setup.bash" || { echo "Falta compilar: $WS_DIR/install"; exit 1; }

STAMP=$(date +%Y%m%d_%H%M%S)
GROUP=$(basename "$SCEN_DIR")
BATCH="$RES_DIR/${STAMP}_${GROUP}"

shopt -s nullglob
scenarios=("$SCEN_DIR"/*.yaml)
[ ${#scenarios[@]} -eq 0 ] && { echo "No hay .yaml en $SCEN_DIR"; exit 1; }

mkdir -p "$BATCH/logs" "$BATCH/scenarios"
cp "${scenarios[@]}" "$BATCH/scenarios/"
git -C "$WS_DIR" rev-parse --short HEAD > "$BATCH/git_commit.txt" 2>/dev/null
echo "scenario,exit_code" > "$BATCH/exit_status.csv"

ABORT=0
trap 'ABORT=1; echo; echo ">>> Interrumpido: cerrando el experimento actual..."; pkill -INT -f "ros2 launch"' INT TERM

# --- 1. Ejecutar cada escenario ---
i=0
for scen in "${scenarios[@]}"; do
    [ "$ABORT" -eq 1 ] && break
    i=$((i+1))
    name=$(basename "$scen" .yaml)
    log="$BATCH/logs/$name.log"
    export ROS_DOMAIN_ID=$((10 + i % 80))      # aísla cada ejecución en DDS
    echo ">>> [$name] (dominio $ROS_DOMAIN_ID) ejecutando..."

    PYTHONUNBUFFERED=1 timeout -s INT "$TIMEOUT" \
        ros2 launch "$PKG" "$LAUNCH" "$SCEN_ARG:=$scen" 2>&1 \
        | sed -u 's/\x1b\[[0-9;]*m//g' \
        | { if [ "$DEBUG" -eq 1 ]; then tee "$log"; else cat > "$log"; fi; }
    status=${PIPESTATUS[0]}                    # justo tras el pipeline
    echo "$name,$status" >> "$BATCH/exit_status.csv"
    [ "$status" -eq 124 ] && echo "    AVISO: [$name] agotó el timeout de ${TIMEOUT}s"
    sleep 2
done

# --- 2. Analizar ---
echo ">>> Analizando $(ls "$BATCH"/logs/*.log | wc -l) logs..."
python "$ANALYZER" "$BATCH"/logs/*.log --out "$BATCH"

echo ">>> Hecho. Todo en: $BATCH"