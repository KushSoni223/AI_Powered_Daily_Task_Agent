#!/usr/bin/env bash

set -Eeuo pipefail

# ==========================================
# AI Daily Task Agent - GHCR Deployment
# ==========================================

BACKEND_IMAGE="ghcr.io/kushsoni223/ai-powered-daily-task-agent-backend:latest"
FRONTEND_IMAGE="ghcr.io/kushsoni223/ai-powered-daily-task-agent-frontend:latest"

BACKEND_CONTAINER="daily-task-agent-backend-ghcr-test"
FRONTEND_CONTAINER="daily-task-agent-frontend-ghcr-test"

NETWORK="ai_powered_daily_task_agent_default"
ENV_FILE="/tmp/ai-daily-task-agent-ghcr.env"

PROXY_CONTAINER="task-agent-proxy"

BACKUP_SUFFIX="backup-$(date +%Y%m%d-%H%M%S)"

BACKEND_BACKUP="${BACKEND_CONTAINER}-${BACKUP_SUFFIX}"
FRONTEND_BACKUP="${FRONTEND_CONTAINER}-${BACKUP_SUFFIX}"

BACKEND_HEALTH_URL="http://localhost:8004/health"
FRONTEND_HEALTH_URL="http://localhost:3001"
PROXY_HEALTH_URL="http://localhost:8003"

BACKEND_RENAMED=0
FRONTEND_RENAMED=0
DEPLOYMENT_COMPLETE=0
ROLLBACK_IN_PROGRESS=0

echo "=========================================="
echo "AI Daily Task Agent - GHCR Deployment"
echo "=========================================="

# ------------------------------------------
# Rollback function
# ------------------------------------------

rollback() {
    if [[ "$ROLLBACK_IN_PROGRESS" -eq 1 ]]; then
        return
    fi

    ROLLBACK_IN_PROGRESS=1

    echo
    echo "=========================================="
    echo "Starting deployment rollback..."
    echo "=========================================="

    set +e

    # Restore backend
    if [[ "$BACKEND_RENAMED" -eq 1 ]]; then
        docker rm -f "$BACKEND_CONTAINER" >/dev/null 2>&1

        if docker inspect "$BACKEND_BACKUP" >/dev/null 2>&1; then
            docker rename "$BACKEND_BACKUP" "$BACKEND_CONTAINER"
        fi
    fi

    # Restore frontend
    if [[ "$FRONTEND_RENAMED" -eq 1 ]]; then
        docker rm -f "$FRONTEND_CONTAINER" >/dev/null 2>&1

        if docker inspect "$FRONTEND_BACKUP" >/dev/null 2>&1; then
            docker rename "$FRONTEND_BACKUP" "$FRONTEND_CONTAINER"
        fi
    fi

    # Start original containers if they exist
    if docker inspect "$BACKEND_CONTAINER" >/dev/null 2>&1; then
        docker start "$BACKEND_CONTAINER"
    fi

    if docker inspect "$FRONTEND_CONTAINER" >/dev/null 2>&1; then
        docker start "$FRONTEND_CONTAINER"
    fi

    # Refresh Nginx upstream connections
    if docker inspect "$PROXY_CONTAINER" >/dev/null 2>&1; then
        docker exec "$PROXY_CONTAINER" nginx -t &&
        docker exec "$PROXY_CONTAINER" nginx -s reload
    fi

    set -e

    echo "Rollback procedure finished."
}

# ------------------------------------------
# Handle unexpected errors
# ------------------------------------------

on_error() {
    local exit_code="$1"
    local line_number="$2"

    if [[ "$DEPLOYMENT_COMPLETE" -eq 0 ]]; then
        echo
        echo "ERROR: Deployment failed at line ${line_number}."
        rollback
    fi

    exit "$exit_code"
}

trap 'on_error "$?" "$LINENO"' ERR

# ------------------------------------------
# 1. Validate prerequisites
# ------------------------------------------

echo
echo "Step 1: Checking prerequisites..."

for command in docker curl; do
    command -v "$command" >/dev/null 2>&1 || {
        echo "ERROR: Missing command: $command"
        exit 1
    }
done

[[ -f "$ENV_FILE" ]] || {
    echo "ERROR: Backend environment file is missing."
    exit 1
}

docker network inspect "$NETWORK" >/dev/null

docker inspect "$PROXY_CONTAINER" >/dev/null

docker inspect "$BACKEND_CONTAINER" >/dev/null
docker inspect "$FRONTEND_CONTAINER" >/dev/null

[[ "$(docker inspect -f '{{.State.Running}}' "$BACKEND_CONTAINER")" == "true" ]] || {
    echo "ERROR: Existing backend container is not running."
    exit 1
}

[[ "$(docker inspect -f '{{.State.Running}}' "$FRONTEND_CONTAINER")" == "true" ]] || {
    echo "ERROR: Existing frontend container is not running."
    exit 1
}

echo "Prerequisites validated."

# ------------------------------------------
# 2. Pull latest images
# ------------------------------------------

echo
echo "Step 2: Pulling latest GHCR images..."

docker pull "$BACKEND_IMAGE"
docker pull "$FRONTEND_IMAGE"

echo "Both images pulled successfully."

# ------------------------------------------
# 3. Preserve existing containers
# ------------------------------------------

echo
echo "Step 3: Preserving existing containers..."

docker stop "$BACKEND_CONTAINER"
docker rename "$BACKEND_CONTAINER" "$BACKEND_BACKUP"
BACKEND_RENAMED=1

docker stop "$FRONTEND_CONTAINER"
docker rename "$FRONTEND_CONTAINER" "$FRONTEND_BACKUP"
FRONTEND_RENAMED=1

echo "Existing containers preserved."

# ------------------------------------------
# 4. Start updated backend
# ------------------------------------------

echo
echo "Step 4: Starting updated backend..."

docker run -d \
    --name "$BACKEND_CONTAINER" \
    --network "$NETWORK" \
    --restart unless-stopped \
    -p 127.0.0.1:8004:8000 \
    --env-file "$ENV_FILE" \
    "$BACKEND_IMAGE"

# ------------------------------------------
# 5. Start updated frontend
# ------------------------------------------

echo
echo "Step 5: Starting updated frontend..."

docker run -d \
    --name "$FRONTEND_CONTAINER" \
    --network "$NETWORK" \
    --restart unless-stopped \
    -p 127.0.0.1:3001:3000 \
    "$FRONTEND_IMAGE"


# ------------------------------------------
# 6. Verify backend and frontend
# ------------------------------------------

wait_for_url() {
    local url="$1"
    local service_name="$2"
    local max_attempts=30

    echo
    echo "Waiting for ${service_name}..."

    for ((attempt=1; attempt<=max_attempts; attempt++)); do
        if curl --fail --silent "$url" >/dev/null 2>&1; then
            echo "${service_name} is healthy."
            return 0
        fi

        echo "Attempt ${attempt}/${max_attempts}: ${service_name} not ready yet."
        sleep 2
    done

    echo "ERROR: ${service_name} did not become healthy."
    return 1
}

echo
echo "Step 6: Checking backend health..."

wait_for_url "$BACKEND_HEALTH_URL" "Backend"

echo
echo "Checking frontend health..."

wait_for_url "$FRONTEND_HEALTH_URL" "Frontend"

echo "Backend and frontend health checks passed."
# ------------------------------------------
# 7. Validate and reload Nginx
# ------------------------------------------

echo
echo "Step 7: Validating Nginx..."

docker exec "$PROXY_CONTAINER" nginx -t
docker exec "$PROXY_CONTAINER" nginx -s reload

echo "Nginx reloaded successfully."


# ------------------------------------------
# 8. Verify through Nginx
# ------------------------------------------

echo
echo "Step 8: Testing complete application..."

wait_for_url "$PROXY_HEALTH_URL/api/health" "Backend through Nginx"

wait_for_url "$PROXY_HEALTH_URL/" "Frontend through Nginx"

echo "Complete application is healthy."

# ------------------------------------------
# 9. Deployment completed
# ------------------------------------------

DEPLOYMENT_COMPLETE=1

echo
echo "=========================================="
echo "DEPLOYMENT SUCCESSFUL"
echo "=========================================="

echo "Frontend: http://localhost:8003"
echo "Backend:  http://localhost:8003/api/health"

echo
echo "Previous containers retained:"
echo "$BACKEND_BACKUP"
echo "$FRONTEND_BACKUP"

echo
echo "PostgreSQL was not modified."
