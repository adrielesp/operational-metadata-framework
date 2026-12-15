data "external" "omd" {
  program = ["python3", "${path.module}/scripts/terraform-tags.py"]

  query = {
    manifest     = "${path.module}/omd.yaml"
    organization = var.organization
    environment  = var.environment
  }
}

data "aws_subnet" "pilot" {
  id = var.subnet_id
}

data "aws_ssm_parameter" "amazon_linux" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
}

locals {
  tags = tomap(jsondecode(data.external.omd.result.tags))
}

resource "aws_security_group" "pilot" {
  name_prefix = var.name_prefix
  description = "OMD pilot instance with no ingress or egress rules"
  vpc_id      = data.aws_subnet.pilot.vpc_id
  tags        = local.tags
}

module "asg" {
  source = "./modules/asg"

  name_prefix       = var.name_prefix
  subnet_ids        = [var.subnet_id]
  security_group_id = aws_security_group.pilot.id
  image_id          = nonsensitive(data.aws_ssm_parameter.amazon_linux.value)
  instance_count    = var.instance_count
  tags              = local.tags
}

output "asg_name" {
  value = module.asg.name
}

output "launch_template_id" {
  value = module.asg.launch_template_id
}

output "expected_tags" {
  value = local.tags
}

output "region" {
  value = var.region
}

output "account_id" {
  value = var.account_id
}
