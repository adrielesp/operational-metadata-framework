terraform {
  required_version = ">= 1.6, < 2.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

variable "organization" { type = string }
variable "environment" { type = string }
variable "manifest_path" {
  type        = string
  description = "Explicit path relative to examples/terraform/multi-environment (the identity module)."
}

module "identity" {
  source        = "../terraform/multi-environment"
  organization  = var.organization
  environment   = var.environment
  manifest_path = var.manifest_path
}

locals {
  tags = module.identity.tags
  otel = {
    "service.name"               = local.tags["${var.organization}:workload:service"]
    "service.namespace"          = local.tags["${var.organization}:workload:application"]
    "deployment.environment.name" = local.tags["${var.organization}:deployment:environment"]
    "${var.organization}.workload.owner" = local.tags["${var.organization}:workload:owner"]
    "${var.organization}.cost.cost-center" = local.tags["${var.organization}:cost:cost-center"]
  }
  resource_attributes = join(",", [for k, v in local.otel : "${k}=${v}"])
}

# Offline planning configuration. Never use this provider configuration to deploy.
provider "aws" {
  region                      = "us-east-1"
  access_key                  = "offline-example"
  secret_key                  = "offline-example"
  skip_credentials_validation = true
  skip_requesting_account_id  = true
  skip_metadata_api_check     = true
  endpoints {
    s3          = "http://127.0.0.1:1"
    ec2         = "http://127.0.0.1:1"
    autoscaling = "http://127.0.0.1:1"
    lambda      = "http://127.0.0.1:1"
    sts         = "http://127.0.0.1:1"
  }
  default_tags { tags = local.tags }
}

resource "aws_s3_bucket" "records" {
  bucket_prefix = "omd-example-"
  tags          = { Purpose = "records" }
}

resource "aws_autoscaling_group" "workers" {
  min_size           = 0
  max_size           = 1
  desired_capacity   = 0
  availability_zones = ["us-east-1a"]
  launch_template {
    id      = "lt-0123456789abcdef0"
    version = "1"
  }
  dynamic "tag" {
    for_each = merge(local.tags, { Purpose = "workers" })
    content {
      key                 = tag.key
      value               = tag.value
      propagate_at_launch = true
    }
  }
}

resource "aws_lambda_function" "worker" {
  function_name = "omd-example-worker"
  role          = "arn:aws:iam::123456789012:role/example-only"
  runtime       = "python3.12"
  handler       = "handler.handler"
  s3_bucket     = "omd-example-artifacts"
  s3_key        = "worker.zip"
  tags          = { Purpose = "worker" }
  environment {
    variables = { OTEL_RESOURCE_ATTRIBUTES = local.resource_attributes }
  }
}

output "expected_tags" { value = local.tags }
