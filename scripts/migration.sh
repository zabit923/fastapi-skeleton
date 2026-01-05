#!/usr/bin/env bash
set -Eeuo pipefail
set -x

: "${STACK_NAME:?STACK_NAME required}"
: "${BACKEND_TAG:?BACKEND_TAG required}"

BACKEND_SERVICE="${STACK_NAME}_${BACKEND_TAG}"

# --- Wait for backend to be healthy ---
echo ">>> Waiting for backend to become healthy..."
MAX_WAIT=120
for i in $(seq 1 $MAX_WAIT); do
  RUNNING=$(docker service ps "$BACKEND_SERVICE" \
    --filter "desired-state=running" \
    --format "{{.CurrentState}}" | grep -c "Running" || echo "0")

  if [ "$RUNNING" -ge 2 ]; then
    echo ">>> Backend is running, waiting for healthcheck..."
    sleep 15

    HEALTHY=$(docker service ps "$BACKEND_SERVICE" \
      --filter "desired-state=running" \
      --format "{{.CurrentState}}" | grep -c "Running" || echo "0")

    if [ "$HEALTHY" -ge 2 ]; then
      echo "✓ Backend is healthy"
      break
    fi
  fi

  sleep 1
  if [ "$i" -eq "$MAX_WAIT" ]; then
    echo "ERROR: Backend failed to become healthy"
    exit 1
  fi
done

# --- Run migrations через backend контейнер ---
echo ">>> Running database migrations via backend container..."

# Получаем ID одного из running tasks бэкенда
BACKEND_TASK=$(docker service ps "$BACKEND_SERVICE" \
  --filter "desired-state=running" \
  --format "{{.Name}}.{{.ID}}" \
  --no-trunc | head -n1)

if [ -z "$BACKEND_TASK" ]; then
  echo "ERROR: No running backend tasks found"
  exit 1
fi

echo ">>> Using task: $BACKEND_TASK"

# Получаем имя контейнера
CONTAINER_NAME=$(docker ps --filter "name=${BACKEND_TASK}" --format "{{.Names}}" | head -n1)

if [ -z "$CONTAINER_NAME" ]; then
  echo "ERROR: Backend container not found"
  exit 1
fi

echo ">>> Container: $CONTAINER_NAME"

# Запускаем миграцию
echo ">>> Executing alembic upgrade head..."
if docker exec "$CONTAINER_NAME" alembic upgrade head; then
  echo "✓ Migration completed successfully"
  exit 0
else
  echo "✗ Migration FAILED! Rolling back deployment..."
  docker service update --rollback "$BACKEND_SERVICE"
  exit 1
fi
