terraform {
  required_version = ">= 1.6.0, < 2.0.0"
}

variable "organization" {
  description = "Trusted organization prefix, supplied outside the manifest."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]*[a-z0-9])?$", var.organization))
    error_message = "Use lowercase letters, digits or hyphens, starting and ending with a letter or digit."
  }
}

variable "manifest_path" {
  description = "Path to a validated OMD v1 manifest, relative to this module."
  type        = string
  nullable    = false

  validation {
    condition     = length(trimspace(var.manifest_path)) > 0
    error_message = "Select a non-empty manifest path explicitly."
  }
}

variable "environment" {
  description = "Expected deployment environment from trusted configuration."
  type        = string
  nullable    = false

  validation {
    condition     = contains(["sandbox", "dev", "test", "stage", "prod"], var.environment)
    error_message = "Expected a valid OMD deployment environment."
  }
}

locals {
  metadata = yamldecode(file("${path.module}/${var.manifest_path}")).metadata
  tags = tomap(merge([
    for namespace, attributes in local.metadata : {
      for attribute, value in attributes :
      "${var.organization}:${namespace}:${attribute}" => value
    }
  ]...))
}

output "tags" {
  description = "Derived OMD tags. No infrastructure is created."
  value       = local.tags

  precondition {
    condition     = local.metadata.deployment.environment == var.environment
    error_message = "Selected manifest environment does not match the deployment target."
  }
}
