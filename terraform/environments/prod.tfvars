# Production Environment Configuration
# Usage: terraform apply -var-file=environments/prod.tfvars

environment     = "prod"
resource_prefix = "gamepulse"
catalog_name    = "gamepulse"

# Databricks workspace (set via environment variables or uncomment below)
# databricks_host = "https://adb-xxxxxxxxx.xx.azuredatabricks.net"

# NEVER force destroy in production
force_destroy = false

# Isolated catalog for production security
catalog_isolation_mode = "ISOLATED"

# Production grants (uncomment and configure as needed)
# schema_grants = {
#   bronze = [
#     {
#       principal  = "data-engineers"
#       privileges = ["USE_SCHEMA", "CREATE_TABLE", "MODIFY"]
#     }
#   ]
#   silver = [
#     {
#       principal  = "data-engineers"
#       privileges = ["USE_SCHEMA", "CREATE_TABLE", "MODIFY"]
#     },
#     {
#       principal  = "data-analysts"
#       privileges = ["USE_SCHEMA", "SELECT"]
#     }
#   ]
#   gold = [
#     {
#       principal  = "data-engineers"
#       privileges = ["USE_SCHEMA", "CREATE_TABLE", "MODIFY"]
#     },
#     {
#       principal  = "data-analysts"
#       privileges = ["USE_SCHEMA", "SELECT"]
#     },
#     {
#       principal  = "app-service-principal"
#       privileges = ["USE_SCHEMA", "SELECT"]
#     }
#   ]
# }

# Tags
tags = {
  project     = "gamepulse"
  environment = "prod"
  managed_by  = "terraform"
  team        = "data-engineering"
  cost_center = "sports-analytics"
}
