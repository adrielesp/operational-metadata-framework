terraform {
  required_providers {
    aws = {
      source = "hashicorp/aws"
    }
  }
}

resource "aws_launch_template" "pilot" {
  name_prefix   = var.name_prefix
  image_id      = var.image_id
  instance_type = "t3.micro"
  tags          = var.tags

  credit_specification {
    cpu_credits = "standard"
  }

  metadata_options {
    http_tokens = "required"
  }

  network_interfaces {
    device_index                = 0
    associate_public_ip_address = false
    security_groups             = [var.security_group_id]
  }

  # Auto Scaling propagates group tags to instances. EC2 tags EBS volumes
  # at launch using this separate specification.
  tag_specifications {
    resource_type = "volume"
    tags          = var.tags
  }
}

resource "aws_autoscaling_group" "pilot" {
  name_prefix         = var.name_prefix
  vpc_zone_identifier = var.subnet_ids
  min_size            = 0
  max_size            = 1
  desired_capacity    = var.instance_count
  health_check_type   = "EC2"

  launch_template {
    id      = aws_launch_template.pilot.id
    version = aws_launch_template.pilot.latest_version
  }

  dynamic "tag" {
    for_each = var.tags
    content {
      key                 = tag.key
      value               = tag.value
      propagate_at_launch = true
    }
  }
}

output "name" {
  value = aws_autoscaling_group.pilot.name
}

output "launch_template_id" {
  value = aws_launch_template.pilot.id
}
