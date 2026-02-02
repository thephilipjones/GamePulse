# Development Environment Configuration
# Usage: terraform apply -var-file=environments/dev.tfvars

environment     = "dev"
resource_prefix = "gamepulse"
catalog_name    = "gamepulse"

# Databricks workspace (set via environment variables or uncomment below)
# databricks_host = "https://adb-xxxxxxxxx.xx.azuredatabricks.net"

# Allow force destroy in dev for easier iteration
force_destroy = true

# Default catalog isolation for dev
catalog_isolation_mode = "OPEN"

# Tags
tags = {
  project     = "gamepulse"
  environment = "dev"
  managed_by  = "terraform"
  team        = "data-engineering"
}
