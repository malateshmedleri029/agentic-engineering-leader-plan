terraform {
  required_providers { aws = { source = "hashicorp/aws" } }
}

provider "aws" {
  region = "us-east-1"
  default_tags { tags = { project = "claims-agents" } }
}

data "aws_caller_identity" "me" {}

locals {
  agents = {
    communication = { table = "claims-messages", actions = ["dynamodb:PutItem", "dynamodb:GetItem"] }
    payments      = { table = "claims-payments", actions = ["dynamodb:PutItem", "dynamodb:GetItem", "dynamodb:Query"] }
  }
}

resource "aws_dynamodb_table" "store" {
  for_each     = local.agents
  name         = each.value.table
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"
  attribute {
    name = "id"
    type = "S"
  }
}

resource "aws_iam_role" "agent" {
  for_each             = local.agents
  name                 = "agent-${each.key}"
  max_session_duration = 3600
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { AWS = data.aws_caller_identity.me.account_id } }]
  })
}

resource "aws_iam_role_policy" "agent" {
  for_each = local.agents
  role     = aws_iam_role.agent[each.key].id
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = each.value.actions, Resource = aws_dynamodb_table.store[each.key].arn }]
  })
}
