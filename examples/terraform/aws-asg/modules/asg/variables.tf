variable "name_prefix" {
  type = string
}

variable "subnet_ids" {
  type = list(string)
}

variable "security_group_id" {
  type = string
}

variable "image_id" {
  type = string
}

variable "instance_count" {
  type = number

  validation {
    condition     = contains([0, 1], var.instance_count)
    error_message = "The pilot supports zero or one instance."
  }
}

variable "tags" {
  description = "Validated and flattened OMD tags."
  type        = map(string)

  validation {
    condition = length(var.tags) <= 50 && alltrue([
      for key, value in var.tags :
      can(regex("^[a-z0-9-]+:[a-z0-9-]+:[a-z0-9-]+$", key)) &&
      !startswith(key, "aws:") && length(key) <= 128 &&
      value != null && try(length(value) <= 256, false)
    ])
    error_message = "Supply up to 50 OMD tags with valid AWS key and value lengths."
  }
}
