# GamePulse Terraform Infrastructure

This Terraform configuration creates the Unity Catalog infrastructure for GamePulse, following [Databricks Security Reference Architecture (SRA)](https://github.com/databricks/terraform-databricks-sra) best practices.

## What This Creates

- **Unity Catalog**: `gamepulse` (or `gamepulse_dev` in dev environment)
- **Medallion Schemas**:
  - `bronze` - Raw ingested data from external sources
  - `silver` - Cleaned and transformed dimensional model
  - `gold` - Aggregated data for dashboard consumption

## Prerequisites

1. **Databricks CLI** installed and configured
2. **Terraform** >= 1.6.0
3. **Databricks workspace** with Unity Catalog enabled
4. **Authentication** configured (see below)

## Authentication

Set environment variables for authentication:

```bash
export DATABRICKS_HOST="https://adb-xxxxxxxxx.xx.azuredatabricks.net"
export DATABRICKS_TOKEN="dapi..."  # PAT token

# Or use Azure CLI authentication
export ARM_USE_CLI=true
```

For production, prefer service principal authentication:

```bash
export DATABRICKS_HOST="https://adb-xxxxxxxxx.xx.azuredatabricks.net"
export DATABRICKS_CLIENT_ID="your-service-principal-id"
export DATABRICKS_CLIENT_SECRET="your-service-principal-secret"
```

## Usage

### Development Environment

```bash
cd terraform

# Initialize Terraform
terraform init

# Preview changes
terraform plan -var-file=environments/dev.tfvars

# Apply changes
terraform apply -var-file=environments/dev.tfvars
```

### Production Environment

```bash
cd terraform

# Initialize with remote backend (recommended for prod)
terraform init -backend-config=backends/prod.hcl

# Preview changes
terraform plan -var-file=environments/prod.tfvars

# Apply changes (requires approval)
terraform apply -var-file=environments/prod.tfvars
```

## After Terraform Apply

Once infrastructure is created, deploy the Databricks Asset Bundle:

```bash
# From project root
databricks bundle validate
databricks bundle deploy -t dev

# Run the first pipeline
databricks bundle run ncaa_games_refresh -t dev
```

## File Structure

```
terraform/
├── main.tf              # Unity Catalog and schema resources
├── variables.tf         # Input variables
├── outputs.tf           # Output values
├── providers.tf         # Provider configuration
├── versions.tf          # Version constraints
├── environments/
│   ├── dev.tfvars       # Development configuration
│   └── prod.tfvars      # Production configuration
└── README.md            # This file
```

## Outputs

After applying, Terraform outputs useful values:

| Output | Description |
|--------|-------------|
| `catalog_name` | Full catalog name (e.g., `gamepulse_dev`) |
| `bronze_schema` | Bronze schema path (e.g., `gamepulse_dev.bronze`) |
| `silver_schema` | Silver schema path |
| `gold_schema` | Gold schema path |
| `bundle_variables` | Variables for databricks.yml |

## Integration with Databricks Asset Bundle

The `bundle_variables` output provides values that match the bundle configuration:

```yaml
# databricks.yml
variables:
  catalog:
    default: gamepulse_dev  # From terraform output
```

## Security Best Practices (from SRA)

1. **Isolation Mode**: Production uses `ISOLATED` mode for catalog
2. **Least Privilege**: Grant only necessary permissions per schema
3. **Force Destroy**: Never enabled in production
4. **Service Principals**: Use for CI/CD and production deployments
5. **Tagging**: All resources tagged for cost tracking and governance

## Troubleshooting

### "Catalog already exists"

If the catalog was created manually, import it:

```bash
terraform import databricks_catalog.gamepulse "gamepulse_dev"
```

### "Permission denied"

Ensure your token has `ALL_PRIVILEGES` on the metastore, or ask a workspace admin.

### Schema creation fails

Verify the catalog exists and you have `CREATE_SCHEMA` privilege on it.
