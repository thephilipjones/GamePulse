# Databricks notebook source
# MAGIC %md
# MAGIC # NCAA Games Pipeline
# MAGIC
# MAGIC This Spark Declarative Pipeline (formerly DLT) ingests NCAA basketball game data
# MAGIC and transforms it through the medallion architecture:
# MAGIC
# MAGIC - **Bronze**: Raw API responses stored as JSON
# MAGIC - **Silver**: Cleaned and structured game data
# MAGIC - **Gold**: Aggregated views for dashboard consumption

# COMMAND ----------

import dlt
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, TimestampType, ArrayType
import requests
from datetime import datetime, timedelta

# COMMAND ----------

# MAGIC %md
# MAGIC ## Configuration

# COMMAND ----------

# NCAA API configuration
NCAA_API_BASE_URL = "https://ncaa-api.henrygd.me"  # henrygd/ncaa-api
SPORT = "basketball-men"
DIVISION = "d1"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Bronze Layer: Raw Ingestion

# COMMAND ----------

def fetch_ncaa_scoreboard(game_date: str = None) -> dict:
    """
    Fetch NCAA scoreboard data from the API.

    Args:
        game_date: Date in YYYY/MM/DD format. Defaults to today.

    Returns:
        Raw API response as dictionary
    """
    if game_date is None:
        today = datetime.now()
        game_date = today.strftime("%Y/%m/%d")

    url = f"{NCAA_API_BASE_URL}/scoreboard/{SPORT}/{DIVISION}/{game_date}"

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching NCAA data: {e}")
        return {"games": [], "error": str(e)}

# COMMAND ----------

@dlt.table(
    name="raw_ncaa_games",
    comment="Raw NCAA basketball game data from API",
    table_properties={
        "quality": "bronze",
        "pipelines.autoOptimize.managed": "true"
    }
)
def bronze_ncaa_games():
    """
    Bronze layer: Ingest raw NCAA game data.

    This table stores the raw API response with minimal transformation.
    We add ingestion metadata for lineage tracking.
    """
    # Fetch today's and yesterday's games (for social post matching)
    today = datetime.now()
    yesterday = today - timedelta(days=1)

    games = []
    for date in [yesterday, today]:
        date_str = date.strftime("%Y/%m/%d")
        data = fetch_ncaa_scoreboard(date_str)

        for game in data.get("games", []):
            games.append({
                "raw_json": str(game),  # Store as string for flexibility
                "game_id": game.get("game", {}).get("gameID"),
                "game_date": date_str,
                "ingested_at": datetime.now().isoformat(),
                "api_source": "ncaa-api"
            })

    # Convert to DataFrame
    if games:
        return spark.createDataFrame(games)
    else:
        # Return empty DataFrame with schema if no games
        schema = StructType([
            StructField("raw_json", StringType(), True),
            StructField("game_id", StringType(), True),
            StructField("game_date", StringType(), True),
            StructField("ingested_at", StringType(), True),
            StructField("api_source", StringType(), True)
        ])
        return spark.createDataFrame([], schema)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Silver Layer: Cleaned & Transformed

# COMMAND ----------

@dlt.table(
    name="fact_game",
    comment="Cleaned and structured game data",
    table_properties={
        "quality": "silver",
        "pipelines.autoOptimize.managed": "true"
    }
)
@dlt.expect_or_drop("valid_game_id", "game_id IS NOT NULL")
@dlt.expect("valid_scores", "home_score >= 0 AND away_score >= 0")
def silver_fact_game():
    """
    Silver layer: Parse and clean game data.

    Transforms raw JSON into structured columns with proper typing.
    Includes data quality expectations.
    """
    import json

    # Read from bronze
    bronze_df = dlt.read("raw_ncaa_games")

    # Parse JSON and extract fields
    # Note: In production, use from_json with proper schema
    parsed_df = bronze_df.selectExpr(
        "game_id",
        "game_date",
        "ingested_at",
        # TODO: Parse raw_json properly using from_json
        # For now, keeping game_id from bronze extraction
        "raw_json"
    )

    return parsed_df

# COMMAND ----------

# MAGIC %md
# MAGIC ## Gold Layer: Aggregated for Dashboard

# COMMAND ----------

@dlt.table(
    name="daily_game_summary",
    comment="Daily game summary for dashboard",
    table_properties={
        "quality": "gold",
        "pipelines.autoOptimize.managed": "true"
    }
)
def gold_daily_summary():
    """
    Gold layer: Aggregated view for the dashboard.

    Combines game data with excitement scores and social metrics.
    Optimized for dashboard query patterns.
    """
    games_df = dlt.read("fact_game")

    # For MVP, just pass through the silver data
    # TODO: Join with social posts and calculate excitement scores
    return games_df.select(
        "game_id",
        "game_date",
        F.lit(0.0).alias("excitement_score"),  # Placeholder
        F.lit(0).alias("social_post_count"),   # Placeholder
        "ingested_at"
    )

# COMMAND ----------

# MAGIC %md
# MAGIC ## Next Steps
# MAGIC
# MAGIC 1. **E1-2**: Properly parse raw JSON into structured columns
# MAGIC 2. **E1-3**: Add team dimension join for colors/names
# MAGIC 3. **E2**: Add social media pipeline integration
# MAGIC 4. **E3**: Implement excitement scoring algorithm
