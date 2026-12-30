
#!/bin/bash

PROJECT_DIR="/Users/techtic/Kush/Python/Porhhect Pratice Roadmap Latest Dec 2026/AI_Powered_Daily_Task_Agent"

PYTHON="$PROJECT_DIR/mlops-venv/bin/python3"

LOG_DIR="$PROJECT_DIR/logs"

mkdir -p "$LOG_DIR"

cd "$PROJECT_DIR" || exit 1

echo "========================================"
echo "MLOps Monitoring Started: $(date)"
echo "========================================"

"$PYTHON" -m mlops.monitoring.automated_monitor \
    >> "$LOG_DIR/mlops-monitor.log" 2>&1

EXIT_CODE=$?

echo "Monitoring Exit Code: $EXIT_CODE"
echo "MLOps Monitoring Finished: $(date)"
echo "========================================"

exit "$EXIT_CODE"
