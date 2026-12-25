terraform {
  required_providers { aws = { source = "hashicorp/aws" } }
}
provider "aws" { region = "us-east-1" }

resource "aws_cognito_user_pool" "people" {
  name = "fde-lab"
  admin_create_user_config { allow_admin_create_user_only = true }
}

resource "aws_cognito_user_pool_client" "lab" {
  name                          = "lab"
  user_pool_id                  = aws_cognito_user_pool.people.id
  explicit_auth_flows           = ["ALLOW_USER_PASSWORD_AUTH", "ALLOW_REFRESH_TOKEN_AUTH"]
  prevent_user_existence_errors = "ENABLED"
  access_token_validity         = 5
  token_validity_units { access_token = "minutes" }
}

resource "aws_cognito_user" "person" {
  for_each       = toset(["ana", "ben"])
  user_pool_id   = aws_cognito_user_pool.people.id
  username       = each.key
  message_action = "SUPPRESS"
}

output "pool_id" { value = aws_cognito_user_pool.people.id }
output "client_id" { value = aws_cognito_user_pool_client.lab.id }
