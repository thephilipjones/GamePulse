# Terraform and provider version constraints
# Following Databricks SRA best practices (2026)

terraform {
  required_version = ">= 1.6.0"

  required_providers {
    databricks = {
      source  = "databricks/databricks"
      version = ">= 1.60.0"
    }
  }
}
