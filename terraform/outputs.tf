# GamePulse Terraform Outputs
# Following Databricks SRA best practices (2026)

# ----------------------------------------------------------------------------
# Catalog Outputs
# ----------------------------------------------------------------------------
output "catalog_name" {
  description = "Name of the created Unity Catalog"
  value       = databricks_catalog.gamepulse.name
}

output "catalog_id" {
  description = "ID of the created Unity Catalog"
  value       = databricks_catalog.gamepulse.id
}

# ----------------------------------------------------------------------------
# Schema Outputs
# ----------------------------------------------------------------------------
output "schema_names" {
  description = "Map of schema layer to fully qualified schema name"
  value = {
    for key, schema in databricks_schema.medallion :
    key => "${databricks_catalog.gamepulse.name}.${schema.name}"
  }
}

output "bronze_schema" {
  description = "Fully qualified name of the bronze schema"
  value       = "${databricks_catalog.gamepulse.name}.bronze"
}

output "silver_schema" {
  description = "Fully qualified name of the silver schema"
  value       = "${databricks_catalog.gamepulse.name}.silver"
}

output "gold_schema" {
  description = "Fully qualified name of the gold schema"
  value       = "${databricks_catalog.gamepulse.name}.gold"
}

# ----------------------------------------------------------------------------
# Configuration for Databricks Asset Bundle
# ----------------------------------------------------------------------------
output "bundle_variables" {
  description = "Variables to use in databricks.yml bundle configuration"
  value = {
    catalog      = databricks_catalog.gamepulse.name
    bronze_schema = "bronze"
    silver_schema = "silver"
    gold_schema   = "gold"
  }
}
