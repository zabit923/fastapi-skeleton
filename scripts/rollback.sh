#!/usr/bin/env bash
set -Eeuo pipefail
set -x

# --- Load .env if exists ---
if [ -f .env ]; then
  set -a
  . .env
  set +a
fi

: "${STACK_NAME:?STACK_NAME required}"
: "${SWARM_FILE:?SWARM_FILE required}"
: "${CI_REGISTRY_IMAGE:?CI_REGISTRY_IMAGE required}"
: "${BACKEND_TAG:?BACKEND_TAG required}"
: "${IMAGE_TAG:=latest}"

registry_host="${CI_REGISTRY:-${CI_REGISTRY_IMAGE%%/*}}"

echo ">>> Deploy stack: $STACK_NAME"
echo ">>> Image: $CI_REGISTRY_IMAGE:$IMAGE_TAG"

# --- Docker login ---
if [ -n "${CI_REGISTRY_USER:-}" ] && [ -n "${CI_JOB_TOKEN:-}" ]; then
  printf '%s\n' "$CI_JOB_TOKEN" | docker login "$registry_host" -u "$CI_REGISTRY_USER" --password-stdin
fi

# --- Navigate to deploy path ---
if [ -n "${DEPLOY_PATH:-}" ]; then
  cd "$DEPLOY_PATH"
fi

echo ">>> Pulling image..."
docker pull "$CI_REGISTRY_IMAGE:$IMAGE_TAG"

# --- Deploy stack ---
echo ">>> Deploying stack..."
docker stack deploy \
  -c "$SWARM_FILE" \
  "$STACK_NAME" \
  --with-registry-auth \
  --resolve-image always

# --- Save SHA for rollback ---
if [ -n "${SAVE_ROLLBACK_SHA:-}" ]; then
  echo "$IMAGE_TAG" >.last_deploy_sha
fi

echo ">>> Deploy command sent to Swarm"

# --- Minimal verification (wait for Swarm to start processing) ---
echo ">>> Waiting 10s for Swarm to process update..."
sleep 10

# Check for immediate failures (образ не найден, синтаксис ошибки и т.д.)
failed=$(docker service ps ${STACK_NAME}_${BACKEND_TAG} \
  --filter "desired-state=shutdown" \
  --format "{{.CurrentState}}" |
  grep -E "Failed.*seconds ago" || true)

if [ -n "$failed" ]; then
  echo "ERROR: Immediate deployment failure detected"
  docker service ps ${STACK_NAME}_${BACKEND_TAG} --no-trunc
  exit 1
fi
