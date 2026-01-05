#!/usr/bin/env bash set -Eeuo pipefail
set -x

: "${CI_REGISTRY_IMAGE:?CI_REGISTRY_IMAGE required}"
: "${KEEP_VERSIONS:=5}"

echo ">>> Cleaning up old images for: $CI_REGISTRY_IMAGE"
echo ">>> Keeping last $KEEP_VERSIONS versions"

# --- Получаем список используемых образов ---
USED_IMAGES=$(docker ps -a --format "{{.Image}}" | grep "$CI_REGISTRY_IMAGE" || true)

if [ -n "$USED_IMAGES" ]; then
  echo ">>> Currently used images:"
  echo "$USED_IMAGES"
fi

# --- Получаем все теги, сортируем по времени создания ---
ALL_TAGS=$(docker images "$CI_REGISTRY_IMAGE" \
  --format "{{.CreatedAt}}\t{{.Tag}}" |
  sort -r |
  awk '{print $NF}')

TOTAL_TAGS=$(echo "$ALL_TAGS" | wc -l)
echo ">>> Total versions found: $TOTAL_TAGS"

if [ "$TOTAL_TAGS" -le "$KEEP_VERSIONS" ]; then
  echo ">>> Nothing to remove (have $TOTAL_TAGS, keeping $KEEP_VERSIONS)"
else
  # --- Получаем старые теги (пропускаем первые KEEP_VERSIONS) ---
  OLD_TAGS=$(echo "$ALL_TAGS" | tail -n +$((KEEP_VERSIONS + 1)))

  echo ">>> Tags to check for removal:"
  echo "$OLD_TAGS"

  # --- Удаляем старые теги если они не используются ---
  for tag in $OLD_TAGS; do
    FULL_IMAGE="${CI_REGISTRY_IMAGE}:${tag}"

    # Проверяем используется ли образ
    if echo "$USED_IMAGES" | grep -q "$tag"; then
      echo ">>> Skipping $tag (in use)"
      continue
    fi

    echo ">>> Removing $FULL_IMAGE"
    docker rmi "$FULL_IMAGE" 2>/dev/null || echo ">>> Failed to remove (may have dependencies)"
  done
fi

# --- Удаляем dangling образы ---
echo ">>> Removing dangling images..."
docker image prune -f

echo ">>> Cleanup complete"
