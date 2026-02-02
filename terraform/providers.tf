# Databricks Provider Configuration
# Following Databricks SRA best practices (2026)

provider "databricks" {
  host = var.databricks_host

  # Token-based authentication (for local development)
  # In production, prefer service principal or OAuth
  token = var.databricks_token
}

# Alternative: Use environment variables for authentication
# export DATABRICKS_HOST=https://adb-xxx.azuredatabricks.net
# export DATABRICKS_TOKEN=dapi...
