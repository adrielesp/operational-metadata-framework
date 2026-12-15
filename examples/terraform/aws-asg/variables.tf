variable "region" {
  type = string
}

variable "account_id" {
  description = "Expected AWS sandbox account ID."
  type        = string
}

variable "subnet_id" {
  description = "Existing sandbox subnet in the selected account and region."
  type        = string
}

variable "organization" {
  description = "Organization prefix from trusted deployment configuration."
  type        = string
}

variable "environment" {
  description = "Expected deployment environment, supplied independently of the manifest."
  type        = string
}

variable "name_prefix" {
  description = "Prefix for the disposable AWS resources."
  type        = string
  default     = "omd-asg-pilot-"
}

variable "instance_count" {
  description = "Set to zero and apply to empty the group before testing relaunch."
  type        = number
  default     = 1

  validation {
    condition     = contains([0, 1], var.instance_count)
    error_message = "The pilot supports zero or one instance."
  }
}
