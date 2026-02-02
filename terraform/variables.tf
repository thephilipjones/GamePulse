# GamePulse Terraform Variables
# Following Databricks SRA best practices (2026)

# ----------------------------------------------------------------------------
# Environment Configuration
# ----------------------------------------------------------------------------
variable "environment" {
  type        = string
  description = "Deployment environment (dev, staging, prod)"
  default     = "dev"

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be one of: dev, staging, prod."
  }
}

variable "resource_prefix" {
  type        = string
  description = "Prefix for all resource names"
  default     = "gamepulse"
}

# ----------------------------------------------------------------------------
# Databricks Workspace Configuration
# ----------------------------------------------------------------------------
variable "databricks_host" {
  type        = string
  description = "Databricks workspace URL (e.g., https://adb-xxx.azuredatabricks.net)"
}

variable "databricks_token" {
  type        = string
  description = "Databricks PAT or OAuth token for authentication"
  sensitive   = true
  default     = null
}

# ----------------------------------------------------------------------------
# Unity Catalog Configuration
# ----------------------------------------------------------------------------
variable "catalog_name" {
  type        = string
  description = "Name of the Unity Catalog to create"
  default     = "gamepulse"
}

variable "catalog_comment" {
  type        = string
  description = "Description for the catalog"
  default     = "GamePulse sports analytics platform - NCAA basketball excitement tracking"
}

variable "catalog_isolation_mode" {
  type        = string
  description = "Isolation mode for catalog (ISOLATED or OPEN)"
  default     = "OPEN"
}

variable "force_destroy" {
  type        = bool
  description = "Allow destroying catalog with contents (use with caution in prod)"
  default     = false
}

# ----------------------------------------------------------------------------
# Schema Configuration
# ----------------------------------------------------------------------------
variable "schemas" {
  type = map(object({
    comment = string
  }))
  description = "Map of schema names to their configuration"
  default = {
    bronze = {
      comment = "Raw ingested data from external sources (NCAA API, Reddit, Bluesky)"
    }
    silver = {
      comment = "Cleaned and transformed data (dimensional model)"
    }
    gold = {
      comment = "Aggregated data optimized for dashboard consumption"
    }
  }
}

# ----------------------------------------------------------------------------
# Data Access & Permissions
# ----------------------------------------------------------------------------
variable "catalog_owner" {
  type        = string
  description = "Principal (user/group/service principal) to own the catalog"
  default     = null
}

variable "schema_grants" {
  type = map(list(object({
    principal  = string
    privileges = list(string)
  })))
  description = "Map of schema name to list of grants"
  default     = {}
}

# ----------------------------------------------------------------------------
# Tags
# ----------------------------------------------------------------------------
variable "tags" {
  type        = map(string)
  description = "Tags to apply to resources"
  default = {
    project     = "gamepulse"
    managed_by  = "terraform"
    environment = "dev"
  }
}
