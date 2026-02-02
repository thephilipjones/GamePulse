# GamePulse Unity Catalog Infrastructure
# Following Databricks SRA best practices (2026)
#
# This module creates:
# - Unity Catalog (gamepulse)
# - Medallion schemas (bronze, silver, gold)
# - Schema-level permissions

locals {
  # Normalize catalog name (underscores only, no hyphens)
  catalog_name_normalized = replace(var.catalog_name, "-", "_")

  # Environment-specific naming
  full_catalog_name = var.environment == "prod" ? local.catalog_name_normalized : "${local.catalog_name_normalized}_${var.environment}"

  # Common properties for all resources
  common_properties = {
    project     = var.resource_prefix
    environment = var.environment
    managed_by  = "terraform"
  }
}

# ----------------------------------------------------------------------------
# Unity Catalog
# ----------------------------------------------------------------------------
resource "databricks_catalog" "gamepulse" {
  name           = local.full_catalog_name
  comment        = var.catalog_comment
  isolation_mode = var.catalog_isolation_mode
  force_destroy  = var.force_destroy

  properties = local.common_properties

  # Owner assignment (if specified)
  owner = var.catalog_owner
}

# Set as default catalog for the workspace (optional)
resource "databricks_default_namespace_setting" "this" {
  count = var.environment == "dev" ? 1 : 0

  namespace {
    value = databricks_catalog.gamepulse.name
  }
}

# ----------------------------------------------------------------------------
# Medallion Architecture Schemas
# ----------------------------------------------------------------------------
resource "databricks_schema" "medallion" {
  for_each = var.schemas

  catalog_name = databricks_catalog.gamepulse.name
  name         = each.key
  comment      = each.value.comment
  force_destroy = var.force_destroy

  properties = merge(local.common_properties, {
    layer = each.key
  })
}

# ----------------------------------------------------------------------------
# Schema Grants (Data Access Control)
# ----------------------------------------------------------------------------
resource "databricks_grants" "schema_grants" {
  for_each = var.schema_grants

  schema = "${databricks_catalog.gamepulse.name}.${each.key}"

  dynamic "grant" {
    for_each = each.value
    content {
      principal  = grant.value.principal
      privileges = grant.value.privileges
    }
  }

  depends_on = [databricks_schema.medallion]
}
