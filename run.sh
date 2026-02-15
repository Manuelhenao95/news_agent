#!/bin/bash
# ============================================================
# The Architect – Runner Script
# Usage:
#   Manual:  ./run.sh
#   Cron:    Automatically called by the scheduled cron job
# ============================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_PATH="/tmp/architect_venv"
LOG_DIR="$SCRIPT_DIR/logs"
LOG_FILE="$LOG_DIR/run_$(date +%Y-%m-%d_%H%M%S).log"

# Create logs directory
mkdir -p "$LOG_DIR"

echo "🏗️  The Architect – $(date '+%Y-%m-%d %H:%M:%S %Z')" | tee "$LOG_FILE"
echo "=================================================" | tee -a "$LOG_FILE"

# Activate virtualenv
source "$VENV_PATH/bin/activate"

# Run the pipeline
export PYTHONPATH="$SCRIPT_DIR"
python3 "$SCRIPT_DIR/run_pipeline.py" 2>&1 | tee -a "$LOG_FILE"

EXIT_CODE=${PIPESTATUS[0]}

echo "" | tee -a "$LOG_FILE"
echo "Exit code: $EXIT_CODE" | tee -a "$LOG_FILE"
echo "Log saved: $LOG_FILE"

# Keep only the last 30 log files
ls -1t "$LOG_DIR"/run_*.log 2>/dev/null | tail -n +31 | xargs rm -f 2>/dev/null || true

exit $EXIT_CODE
