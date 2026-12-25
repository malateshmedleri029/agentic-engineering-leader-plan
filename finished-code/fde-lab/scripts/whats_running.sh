#!/usr/bin/env bash
set -euo pipefail
echo "== ECS services"
for cluster in $(aws ecs list-clusters --query "clusterArns[]" --output text); do
  aws ecs list-services --cluster "$cluster" --query "serviceArns[]" --output text
done
echo "== Load balancers"
aws elbv2 describe-load-balancers --query "LoadBalancers[].LoadBalancerName" --output text
echo "== Databases"
aws rds describe-db-instances --query "DBInstances[].DBInstanceIdentifier" --output text
echo "== Lambda functions"
aws lambda list-functions --query "Functions[].FunctionName" --output text
echo "== Buckets"
aws s3 ls
