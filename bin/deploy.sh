#!/bin/bash
set -euo pipefail
IFS=$'\n\t'

HASH=$(git rev-parse --short HEAD)
BRANCH=$(git rev-parse --abbrev-ref HEAD)
NAMESPACE=$([ "$BRANCH" = "master" ] && echo "production" || echo "default")
REPLICAS=1

function deploy {
  (
    APP_NAME=$1
    IMAGE_NAME=dukketta/$APP_NAME:$BRANCH
    REGISTRY_IMAGE_NAME=$REGISTRY_URL/$GOOGLE_PROJECT_ID/$APP_NAME

    gcloud auth print-access-token | docker login -u oauth2accesstoken --password-stdin https://$REGISTRY_URL
    docker push $REGISTRY_IMAGE_NAME

    # Create namespace if it doesn't exist
    kubectl get ns $NAMESPACE || kubectl create ns $NAMESPACE

    # Push to Kubernetes
    cat k8s/deployment.yaml | sed "s#__REPLICA__#${REPLICAS}#g" | sed "s#__DOCKER_IMAGE__#$REGISTRY_IMAGE_NAME:$BRANCH-$HASH#g" > k8s/deployment.new.yaml
    cat k8s/deployment.new.yaml
    kubectl --namespace=$NAMESPACE apply -f k8s/deployment.new.yaml
    kubectl --namespace=$NAMESPACE apply -f k8s/service.yaml
    kubectl --namespace=$NAMESPACE rollout status deployment/${APP_NAME}

    rm k8s/deployment.new.yaml
  )
}

deploy $1
