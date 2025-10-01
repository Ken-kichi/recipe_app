
variable "registry_name" {
  type        = string
  description = "container registry name"
}

variable "resource_group_name" {
  type        = string
  description = "resource group name"
}

variable "resource_group_location" {
  type        = string
  description = "resource group location"
}

variable "subscription_id" {
  type        = string
  description = "subscription id"
}

variable "frontend_container_app_name" {
  type        = string
  description = "frontend container app name"
}

variable "backend_container_app_name" {
  type        = string
  description = "backend container app name"
}

variable "frontend_container_app_image" {
  type        = string
  description = "frontend container app image"
}

variable "backend_container_app_image" {
  type        = string
  description = "backend container app image"
}

variable "administrator_password" {
  type        = string
  description = "administrator password"
}

variable "coordinator_storage_quota_in_mb" {
  type        = number
  description = "coordinator storage quota in mb"
}
