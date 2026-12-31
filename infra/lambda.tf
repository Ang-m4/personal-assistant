locals {
  api_key_parameter = "/personal-assistant/api-key"
}

data "aws_caller_identity" "current" {}

data "aws_region" "current" {}

data "aws_ecr_image" "latest" {
  repository_name = aws_ecr_repository.server.name
  most_recent     = true
}

resource "aws_lambda_function" "server" {
  function_name = "personal-assistant"
  role          = aws_iam_role.server.arn
  package_type  = "Image"
  image_uri     = data.aws_ecr_image.latest.image_uri
  architectures = ["arm64"]
  memory_size   = 1769
  timeout       = 30

  environment {
    variables = {
      API_KEY_PARAMETER                   = local.api_key_parameter
      DATABASE_URL                        = sensitive("auroradsql+psycopg://admin@${aws_dsql_cluster.main.identifier}.dsql.${data.aws_region.current.region}.on.aws/postgres")
      FASTMCP_ENABLE_SUBSCRIPTIONS_LISTEN = "false"
      TIME_ZONE                           = var.time_zone
    }
  }

  logging_config {
    log_format = "Text"
    log_group  = aws_cloudwatch_log_group.server.name
  }

  lifecycle {
    ignore_changes = [image_uri]
  }
}

resource "aws_cloudwatch_log_group" "server" {
  name              = "/aws/lambda/personal-assistant"
  retention_in_days = 30
}

data "aws_iam_policy_document" "server_trust" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "server" {
  name               = "personal-assistant-server"
  assume_role_policy = data.aws_iam_policy_document.server_trust.json
}

data "aws_iam_policy_document" "server_permissions" {
  statement {
    sid       = "ConnectToDatabase"
    actions   = ["dsql:DbConnectAdmin"]
    resources = [aws_dsql_cluster.main.arn]
  }

  statement {
    sid       = "ReadApiKey"
    actions   = ["ssm:GetParameter"]
    resources = ["arn:aws:ssm:${data.aws_region.current.region}:${data.aws_caller_identity.current.account_id}:parameter${local.api_key_parameter}"]
  }

  statement {
    sid       = "WriteLogs"
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${aws_cloudwatch_log_group.server.arn}:*"]
  }
}

resource "aws_iam_role_policy" "server" {
  name   = "server-permissions"
  role   = aws_iam_role.server.id
  policy = data.aws_iam_policy_document.server_permissions.json
}
