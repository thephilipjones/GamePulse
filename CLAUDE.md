# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

GamePulse is a **Databricks-native** sports analytics platform that surfaces the most exciting NCAA basketball games during March Madness. It combines live game data with social media signals (Reddit, Bluesky) to help fans discover which games matter most.

**Tech Stack:**

- **Platform**: Databricks (Unity Catalog, Spark Declarative Pipelines, Workflows, Apps)
- **Data Storage**: Delta Lake with medallion architecture (Bronze → Silver → Gold)
- **Orchestration**: Databricks Workflows with scheduled triggers
- **Pipelines**: Spark Declarative Pipelines (formerly DLT) for ETL
- **Frontend**: Databricks App (React-based)
- **Data Sources**: NCAA API, Reddit, Bluesky
- **Analytics**: VADER sentiment analysis, excitement scoring algorithm

## Architecture

### Medallion Architecture

```
┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐
│     BRONZE      │   │     SILVER      │   │      GOLD       │
│  (Raw Ingested) │ → │  (Cleaned/      │ → │  (Aggregated/   │
│                 │   │   Transformed)  │   │   App-Ready)    │
└─────────────────┘   └─────────────────┘   └─────────────────┘
│ raw_ncaa_games  │   │ dim_team        │   │ game_excitement │
│ raw_reddit_posts│   │ dim_date        │   │ daily_summary   │
│ raw_bluesky     │   │ fact_game       │   │ game_social_feed│
│                 │   │ fact_social_post│   │                 │
└─────────────────┘   └─────────────────┘   └─────────────────┘
```

### Unity Catalog Structure

```
gamepulse (catalog)
├── bronze (schema)
│   ├── raw_ncaa_games
│   ├── raw_reddit_posts
│   └── raw_bluesky_posts
├── silver (schema)
│   ├── dim_team
│   ├── dim_date
│   ├── fact_game
│   └── fact_social_post
└── gold (schema)
    ├── game_excitement
    ├── daily_game_summary
    └── game_social_feed
```

## Project Structure

```
gamepulse/
├── databricks.yml              # DAB configuration (bundle definition)
├── resources/                  # Workflow and pipeline YAML definitions
│   ├── ncaa_pipeline.yml      # NCAA games pipeline config
│   ├── social_pipeline.yml    # Social media pipeline config
│   └── app.yml                # Databricks App config
├── src/
│   ├── pipelines/             # Spark Declarative Pipeline notebooks
│   │   ├── ncaa_games.py      # NCAA Bronze → Silver → Gold
│   │   ├── reddit_posts.py    # Reddit ingestion pipeline
│   │   ├── bluesky_posts.py   # Bluesky ingestion pipeline
│   │   └── transforms.py      # Shared transformations
│   ├── workflows/             # Databricks Workflow definitions
│   ├── lib/                   # Shared Python modules
│   │   ├── __init__.py
│   │   ├── game_matcher.py    # Match posts to games
│   │   └── sentiment.py       # VADER sentiment analysis
│   └── app/                   # Databricks App source
│       ├── app.py             # Main app entry point
│       └── components/        # React components
├── tests/
│   ├── unit/                  # Unit tests for lib modules
│   └── integration/           # Pipeline integration tests
├── docs/
│   ├── PRD.md                 # Product requirements
│   ├── architecture.md        # Technical architecture
│   └── stories/               # User stories
└── CLAUDE.md                  # This file
```

## Essential Development Commands

### Databricks CLI & Asset Bundles

```bash
# Install Databricks CLI (if not installed)
pip install databricks-cli

# Configure authentication
databricks configure --token

# Validate bundle configuration
databricks bundle validate

# Deploy to development workspace
databricks bundle deploy -t dev

# Run a specific job
databricks bundle run ncaa_games_refresh -t dev

# Deploy to production
databricks bundle deploy -t prod
```

### Local Development

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/

# Format code
black src/ tests/
ruff check src/ tests/

# Type checking
pyright src/
```

### Databricks Workspace Operations

```python
# In a Databricks notebook:

# View pipeline status
display(spark.sql("DESCRIBE PIPELINE 'ncaa_games_pipeline'"))

# Query Bronze data
display(spark.table("gamepulse.bronze.raw_ncaa_games"))

# Query Silver data
display(spark.table("gamepulse.silver.fact_game"))

# Query Gold data
display(spark.table("gamepulse.gold.daily_game_summary"))

# Check table history (Delta Lake time travel)
display(spark.sql("DESCRIBE HISTORY gamepulse.silver.fact_game"))
```

## Key Patterns

### Spark Declarative Pipeline (DLT) Pattern

```python
import dlt
from pyspark.sql import functions as F

@dlt.table(
    name="my_table",
    comment="Description of the table",
    table_properties={"quality": "silver"}
)
@dlt.expect_or_drop("valid_id", "id IS NOT NULL")
def my_table():
    """Transform data from bronze to silver."""
    return dlt.read("bronze_table").select(
        "id",
        F.col("raw_field").alias("clean_field"),
        F.current_timestamp().alias("processed_at")
    )
```

### Reading/Writing Delta Tables

```python
# Read
df = spark.table("gamepulse.silver.fact_game")

# Write (append)
df.write.mode("append").saveAsTable("gamepulse.gold.aggregated")

# Write (merge/upsert)
from delta.tables import DeltaTable

target = DeltaTable.forName(spark, "gamepulse.silver.fact_game")
target.alias("target").merge(
    source_df.alias("source"),
    "target.game_id = source.game_id"
).whenMatchedUpdateAll().whenNotMatchedInsertAll().execute()
```

### API Ingestion in Spark

```python
import requests
from pyspark.sql.types import StructType, StructField, StringType

def fetch_api_data():
    """Fetch data from external API (runs on driver)."""
    response = requests.get("https://api.example.com/data")
    return response.json()

@dlt.table(name="raw_api_data")
def bronze_api_data():
    data = fetch_api_data()
    return spark.createDataFrame(data)
```

### Spark UDF Pattern

```python
from pyspark.sql.functions import udf
from pyspark.sql.types import FloatType

@udf(returnType=FloatType())
def calculate_excitement(post_count: int, avg_sentiment: float) -> float:
    """Calculate excitement score from social signals."""
    return min(100.0, post_count * 2 + avg_sentiment * 50)

# Usage in DataFrame
df = df.withColumn("excitement", calculate_excitement("post_count", "avg_sentiment"))
```

## Data Model

### Dimensional Tables (Silver)

- **dim_team**: NCAA teams with names, colors, aliases for matching
- **dim_date**: Calendar dimension with NCAA tournament metadata

### Fact Tables (Silver)

- **fact_game**: Game details, scores, status, timestamps
- **fact_social_post**: Social media posts matched to games

### Aggregated Views (Gold)

- **game_excitement**: Current excitement score per game
- **daily_game_summary**: Today's games ranked by excitement
- **game_social_feed**: Top posts per game for dashboard

## Testing

### Unit Tests (Local)

```bash
# Run all tests
pytest tests/unit/

# Run specific test
pytest tests/unit/test_game_matcher.py -v

# Run with coverage
pytest tests/unit/ --cov=src/lib
```

### Integration Tests (Databricks)

```python
# In a Databricks notebook:
%run ./tests/integration/test_ncaa_pipeline

# Assert table exists and has data
assert spark.table("gamepulse.silver.fact_game").count() > 0
```

## Deployment

### Development Workflow

1. Edit code locally
2. Validate: `databricks bundle validate`
3. Deploy: `databricks bundle deploy -t dev`
4. Test in Databricks workspace
5. Iterate

### Production Deployment

1. Merge to main branch
2. CI/CD validates bundle
3. Deploy: `databricks bundle deploy -t prod`
4. Monitor pipeline runs in Databricks UI

## Troubleshooting

### Pipeline Failures

```sql
-- Check pipeline event log
SELECT * FROM event_log(TABLE(gamepulse.bronze.raw_ncaa_games))
WHERE level = 'ERROR'
ORDER BY timestamp DESC
LIMIT 10;
```

### Data Quality Issues

```python
# Check for nulls in key fields
display(
    spark.table("gamepulse.silver.fact_game")
    .filter(F.col("game_id").isNull())
)

# Check data freshness
display(
    spark.table("gamepulse.bronze.raw_ncaa_games")
    .agg(F.max("ingested_at").alias("latest_ingestion"))
)
```

### Common Issues

| Issue | Solution |
|-------|----------|
| "Table not found" | Check Unity Catalog permissions, verify catalog/schema exists |
| Pipeline stuck | Check cluster logs, verify API endpoints are accessible |
| Slow queries | Check for missing Z-ORDER, consider adding indexes |
| Stale data | Verify workflow schedule, check for failed runs |

## References

- [Databricks Asset Bundles](https://docs.databricks.com/dev-tools/bundles/)
- [Spark Declarative Pipelines](https://docs.databricks.com/delta-live-tables/)
- [Unity Catalog](https://docs.databricks.com/data-governance/unity-catalog/)
- [Databricks Apps](https://docs.databricks.com/dev-tools/databricks-apps/)
- [Delta Lake](https://docs.databricks.com/delta/)

## Version History

- **v2.0.0** (2026-01-31): Databricks-native transformation
  - Migrated from AWS/FastAPI/Dagster to Databricks
  - Implemented Spark Declarative Pipelines
  - Added Unity Catalog structure
  - See: `docs/sprint-change-proposal-2026-01-31.md`

- **v1.0.0** (archived as `v1.0-aws` tag): AWS version
  - FastAPI + PostgreSQL/TimescaleDB + Dagster + React
  - AWS EC2 deployment via Terraform
