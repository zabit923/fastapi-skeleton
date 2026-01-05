#!/usr/bin/env bash
set -Eeuo pipefail
set -x

: "${STACK_NAME:?STACK_NAME required}"
: "${SWARM_FILE:?SWARM_FILE required}"
: "${CI_REGISTRY_IMAGE:?CI_REGISTRY_IMAGE required}"
: "${IMAGE_TAG:=latest}"
: "${DEPLOY_PATH:?DEPLOY_PATH required}"
: "${SERVICE_SUFFIX:?SERVICE_SUFFIX required}"
: "${DEPLOY_TOKEN_USERNAME:?DEPLOY_TOKEN_USERNAME required}"
: "${DEPLOY_TOKEN_PASSWORD:?DEPLOY_TOKEN_PASSWORD required}"

registry_host="${CI_REGISTRY:-${CI_REGISTRY_IMAGE%%/*}}"

echo ">>> Deploy: $STACK_NAME"
echo ">>> Image: $CI_REGISTRY_IMAGE:$IMAGE_TAG"

cd "$DEPLOY_PATH"

if [ ! -f "$SWARM_FILE" ]; then
  echo "ERROR: $SWARM_FILE not found"
  exit 1
fi

if [ -f .env ]; then
  set -a
  . .env
  set +a
fi

export IMAGE_TAG CI_REGISTRY_IMAGE

# Login и pull на manager
printf '%s\n' "$DEPLOY_TOKEN_PASSWORD" | docker login "$registry_host" -u "$DEPLOY_TOKEN_USERNAME" --password-stdin
docker pull "$CI_REGISTRY_IMAGE:$IMAGE_TAG"

# Deploy
echo ">>> Deploying..."
docker stack deploy -c "$SWARM_FILE" "$STACK_NAME" --with-registry-auth --resolve-image always

if [ -n "${SAVE_ROLLBACK_SHA:-}" ]; then
  echo "$IMAGE_TAG" >.last_deploy_sha
fi

# Ждём дольше - pull на worker ноде занимает время
echo ">>> Waiting 60s for image pull on workers..."
sleep 60

# Проверка
SERVICES=$(docker service ls --format "{{.Name}}" | grep "${STACK_NAME}_.*${SERVICE_SUFFIX}$" | grep -v "migration\|db_postgres\|redis" || true)

if [ -z "$SERVICES" ]; then
  echo "WARNING: No services found"
  exit 0
fi

echo ">>> Checking services:"
failed_services=""
for service in $SERVICES; do
  image=$(docker service inspect "$service" --format "{{.Spec.TaskTemplate.ContainerSpec.Image}}" | grep "$CI_REGISTRY_IMAGE" || true)

  if [ -z "$image" ]; then
    continue
  fi

  # Проверяем ошибки
  failed=$(docker service ps "$service" --filter "desired-state=shutdown" --format "{{.CurrentState}}" | grep -E "Failed|Rejected" | grep -E "seconds ago|minute ago" || true)

  if [ -n "$failed" ]; then
    echo "⚠ FAIL: $service"
    docker service ps "$service" --no-trunc | head -3
    failed_services="$failed_services $service"
  else
    replicas=$(docker service ls --filter "name=$service" --format "{{.Replicas}}")
    echo "✓ OK: $service ($replicas)"
  fi
done

if [ -n "$failed_services" ]; then
  echo ""
  echo "ERROR: Failed services:$failed_services"
  echo ""
  echo "Check if worker nodes can access registry:"
  docker node ls
  exit 1
fi

echo "✓ Deploy completed"
