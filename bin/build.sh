#!/bin/bash
set -euo pipefail
IFS=$'\n\t'

HASH=$(git rev-parse --short HEAD)
BRANCH=$(git rev-parse --abbrev-ref HEAD)

function build {
  (
    APP_NAME=$1
    REPO_NAME=$ORG_NAME/$APP_NAME
    IMAGE_NAME=$ORG_NAME/$APP_NAME:$BRANCH
    REGISTRY_IMAGE_NAME=$REGISTRY_URL/$GOOGLE_PROJECT_ID/$APP_NAME
    docker build \
      --build-arg COMMIT_REF=${HASH} \
      --build-arg BUILD_DATE=`date -u +”%Y-%m-%dT%H:%M:%SZ”` \
      --cache-from=$IMAGE_NAME \
      --rm=false -t $IMAGE_NAME .
    docker tag $IMAGE_NAME $REGISTRY_IMAGE_NAME:$BRANCH-$HASH
    docker tag $IMAGE_NAME $REGISTRY_IMAGE_NAME:$BRANCH-latest
  )
}

build $1

