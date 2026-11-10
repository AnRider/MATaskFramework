#!/bin/bash
# Uso: ./run_experiments.sh <carpeta_escenarios> [timeout_s]
# Requiere el entorno cargado (source /opt/ros/jazzy/setup.bash && source install/setup.bash).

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

STAMP=$(date +%Y%m%d_%H%M%S)             # mismo sello para toda la tanda
mkdir -p "$LOG_DIR" "$RES_DIR"

shopt -s nullglob
scenarios=("$SCEN_DIR"/*.yaml)
[ ${#scenarios[@]} -eq 0 ] && { echo "No hay .yaml en $SCEN_DIR"; exit 1; }
GROUP=$(basename "$SCEN_DIR")
mkdir -p "$LOG_DIR" "$RES_DIR/$GROUP"

# --- 1. Ejecutar cada escenario ---
for scen in "${scenarios[@]}"; do
    name="$(basename "$scen" .yaml)_$STAMP"
    log="$LOG_DIR/$name.log"
    echo ">>> [$name] ejecutando..."

    PYTHONUNBUFFERED=1 timeout -s INT "$TIMEOUT" \
        ros2 launch "$PKG" "$LAUNCH" "$SCEN_ARG:=$scen" 2>&1 \
        | sed -u 's/\x1b\[[0-9;]*m//g' > "$log"
    [ "${PIPESTATUS[0]}" -eq 124 ] && echo "    AVISO: [$name] agotó el timeout de ${TIMEOUT}s"
    sleep 2                              # deja que DDS libere los nodos
done

# --- 2. Analizar los logs de esta tanda (los que llevan el sello) ---
logs=("$LOG_DIR"/*_"$STAMP".log)
echo ">>> Analizando ${#logs[@]} logs..."
for log in "${logs[@]}"; do
    python "$ANALYZER" "$log" --out "$RES_DIR/$GROUP" \
        || echo "    ERROR analizando $log (¿falta MISSION_ENDING?)"
done

echo ">>> Hecho. Logs: $LOG_DIR | Resultados: $RES_DIR/$GROUP/<escenario>_$STAMP/"