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
  description = "Path to a validated OMD manifest, relative to this module."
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
  manifest = yamldecode(file("${path.module}/${var.manifest_path}"))
  metadata = local.manifest.metadata
  governed = tomap(merge([
    for namespace, attributes in local.metadata : {
      for attribute, value in attributes :
      "${var.organization}:${namespace}:${attribute}" => value
    }
  ]...))
  custom = {
    for key, value in try(local.manifest["custom-tags"], {}) :
    "${var.organization}:custom:${key}" => value
  }
  tags = tomap(merge(local.governed, local.custom))
}

output "tags" {
  description = "Derived OMD tags. No infrastructure is created."
  value       = local.tags

  precondition {
    condition = (
      contains(["2.0", "1.1"], local.manifest["schema-version"]) ||
      (local.manifest["schema-version"] == "1.0" && !can(local.manifest["custom-tags"]))
    )
    error_message = "Use OMD 2.0, 1.1 or 1.0; custom-tags requires 2.0 or 1.1."
  }

  precondition {
    condition     = local.metadata.deployment.environment == var.environment
    error_message = "Selected manifest environment does not match the deployment target."
  }
}
