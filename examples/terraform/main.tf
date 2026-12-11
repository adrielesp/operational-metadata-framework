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
  default     = "../minimal/omd.yaml"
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
}
