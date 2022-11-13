#!/bin/bash
set -euo pipefail
IFS=$'\n\t'

HASH=$(git rev-parse --short HEAD)
BRANCH=$(git rev-parse --abbrev-ref HEAD)
NAMESPACE=$([ "$BRANCH" = "master" ] && echo "production" || echo "default")
DEPLOY_ENV=$([ "$BRANCH" = "master" ] && echo "prod" || echo "dev")

function deploy {
  (
    APP_NAME=$1
    IMAGE_NAME=dukketta/$APP_NAME:$BRANCH
    REGISTRY_IMAGE_NAME=$REGISTRY_URL/$APP_NAME:$BRANCH-$HASH

    gcloud auth print-access-token | docker login -u oauth2accesstoken --password-stdin https://$REGISTRY_URL
    docker push $REGISTRY_IMAGE_NAME --all-tags

    # Create namespace if it doesn't exist
    kubectl get ns $NAMESPACE || kubectl create ns $NAMESPACE

    # Push to Kubernetes
    kubectl kustomize k8s/overlays/$DEPLOY_ENV | sed "s#__APPNAME__#$APP_NAME#g" | sed "s#__DOCKER_IMAGE__#$REGISTRY_IMAGE_NAME#g" > k8s/deployment.new.yaml
    cat k8s/deployment.new.yaml
    kubectl --namespace=$NAMESPACE apply -f k8s/deployment.new.yaml
    kubectl --namespace=$NAMESPACE rollout status deployment/${APP_NAME}

    rm k8s/deployment.new.yaml
  )
}

deploy $1
