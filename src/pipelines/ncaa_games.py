# Databricks notebook source
# MAGIC %md
# MAGIC # NCAA Games Pipeline
# MAGIC
# MAGIC This Spark Declarative Pipeline (formerly DLT) ingests NCAA basketball game data
# MAGIC and transforms it through the medallion architecture:
# MAGIC
# MAGIC - **Bronze**: Raw API responses stored as JSON
# MAGIC - **Silver**: Cleaned and structured game data with team joins
# MAGIC - **Gold**: Aggregated views for dashboard consumption

# COMMAND ----------

from pyspark import pipelines as dp
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, TimestampType, MapType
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

@dp.materialized_view(
    name="bronze.raw_ncaa_games",
    comment="Raw NCAA basketball game data from API"
)
def bronze_ncaa_games():
    """
    Bronze layer: Ingest raw NCAA game data.

    This table stores the raw API response with minimal transformation.
    We add ingestion metadata for lineage tracking.
    """
    import json

    # Fetch today's and yesterday's games (for social post matching)
    today = datetime.now()
    yesterday = today - timedelta(days=1)

    games = []
    for date in [yesterday, today]:
        date_str = date.strftime("%Y/%m/%d")
        data = fetch_ncaa_scoreboard(date_str)

        for game in data.get("games", []):
            # Store the full game object as JSON string
            games.append({
                "raw_json": json.dumps(game),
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

# JSON schema for parsing the NCAA API response
GAME_SCHEMA = StructType([
    StructField("game", StructType([
        StructField("gameID", StringType(), True),
        StructField("gameState", StringType(), True),
        StructField("startDate", StringType(), True),
        StructField("startTime", StringType(), True),
        StructField("startTimeEpoch", StringType(), True),
        StructField("currentPeriod", StringType(), True),
        StructField("contestClock", StringType(), True),
        StructField("finalMessage", StringType(), True),
    ])),
    StructField("home", StructType([
        StructField("score", StringType(), True),
        StructField("names", StructType([
            StructField("char6", StringType(), True),
            StructField("short", StringType(), True),
            StructField("seo", StringType(), True),
            StructField("full", StringType(), True),
        ])),
        StructField("seed", StringType(), True),
        StructField("description", StringType(), True),
    ])),
    StructField("away", StructType([
        StructField("score", StringType(), True),
        StructField("names", StructType([
            StructField("char6", StringType(), True),
            StructField("short", StringType(), True),
            StructField("seo", StringType(), True),
            StructField("full", StringType(), True),
        ])),
        StructField("seed", StringType(), True),
        StructField("description", StringType(), True),
    ])),
])


@dp.materialized_view(
    name="silver.fact_game",
    comment="Cleaned and structured game data with team information"
)
def silver_fact_game():
    """
    Silver layer: Parse and clean game data.

    Transforms raw JSON into structured columns with proper typing.
    Joins to dim_team for team resolution (when available).
    """
    # Read from bronze schema using fully qualified name
    bronze_df = spark.read.table("bronze.raw_ncaa_games")

    # Parse JSON into structured columns
    parsed_df = bronze_df.withColumn(
        "parsed",
        F.from_json(F.col("raw_json"), GAME_SCHEMA)
    )

    # Extract game fields
    games_df = parsed_df.select(
        # Game identifiers
        F.col("game_id"),
        F.col("game_date"),

        # Game state
        F.col("parsed.game.gameState").alias("game_status"),
        F.col("parsed.game.currentPeriod").alias("period"),
        F.col("parsed.game.contestClock").alias("game_clock"),
        F.col("parsed.game.finalMessage").alias("final_message"),

        # Schedule
        F.col("parsed.game.startDate").alias("start_date"),
        F.col("parsed.game.startTime").alias("start_time"),
        F.col("parsed.game.startTimeEpoch").cast("long").alias("start_time_epoch"),

        # Home team
        F.col("parsed.home.names.full").alias("home_team_name"),
        F.col("parsed.home.names.short").alias("home_team_short"),
        F.col("parsed.home.names.char6").alias("home_team_abbr"),
        F.coalesce(F.col("parsed.home.score").cast("int"), F.lit(0)).alias("home_score"),
        F.col("parsed.home.seed").alias("home_seed"),

        # Away team
        F.col("parsed.away.names.full").alias("away_team_name"),
        F.col("parsed.away.names.short").alias("away_team_short"),
        F.col("parsed.away.names.char6").alias("away_team_abbr"),
        F.coalesce(F.col("parsed.away.score").cast("int"), F.lit(0)).alias("away_score"),
        F.col("parsed.away.seed").alias("away_seed"),

        # Metadata
        F.col("ingested_at"),
        F.current_timestamp().alias("updated_at")
    )

    # Add derived columns
    result_df = games_df.withColumn(
        "score_differential",
        F.abs(F.col("home_score") - F.col("away_score"))
    ).withColumn(
        "total_score",
        F.col("home_score") + F.col("away_score")
    ).withColumn(
        "is_close_game",
        F.col("score_differential") <= 5
    ).withColumn(
        "game_date_key",
        F.regexp_replace(F.col("game_date"), "/", "").cast("int")
    )

    return result_df

# COMMAND ----------

# MAGIC %md
# MAGIC ## Gold Layer: Aggregated for Dashboard

# COMMAND ----------

@dp.materialized_view(
    name="gold.daily_game_summary",
    comment="Daily game summary for dashboard - games ranked for display"
)
def gold_daily_summary():
    """
    Gold layer: Dashboard-ready game summary.

    Provides games sorted by interest factors for the dashboard.
    Excitement scoring will be enhanced when social data is available (E2/E3).
    """
    games_df = spark.read.table("silver.fact_game")

    # Calculate a preliminary excitement score based on game factors
    # This will be enhanced with social data in Epic 2/3
    summary_df = games_df.select(
        "game_id",
        "game_date",
        "game_date_key",
        "game_status",
        "period",
        "game_clock",
        "final_message",
        "start_time",

        # Home team
        "home_team_name",
        "home_team_short",
        "home_team_abbr",
        "home_score",
        "home_seed",

        # Away team
        "away_team_name",
        "away_team_short",
        "away_team_abbr",
        "away_score",
        "away_seed",

        # Game metrics
        "score_differential",
        "total_score",
        "is_close_game",

        # Preliminary excitement score (game factors only)
        # Will be enhanced with social signals in E3
        F.when(F.col("game_status") == "live",
            # Live games get boost
            F.lit(50.0) +
            # Close games are more exciting
            F.when(F.col("score_differential") <= 3, F.lit(30.0))
             .when(F.col("score_differential") <= 7, F.lit(20.0))
             .when(F.col("score_differential") <= 10, F.lit(10.0))
             .otherwise(F.lit(0.0)) +
            # High scoring games
            F.when(F.col("total_score") > 120, F.lit(10.0))
             .otherwise(F.lit(0.0))
        ).when(F.col("game_status") == "final",
            # Final games scored by how close they were
            F.lit(30.0) +
            F.when(F.col("score_differential") <= 3, F.lit(40.0))
             .when(F.col("score_differential") <= 7, F.lit(25.0))
             .when(F.col("score_differential") <= 10, F.lit(10.0))
             .otherwise(F.lit(0.0))
        ).otherwise(
            # Scheduled games - neutral score
            F.lit(25.0)
        ).alias("excitement_score"),

        # Placeholder for social metrics (E2/E3)
        F.lit(0).alias("social_post_count"),
        F.lit(0.0).alias("avg_sentiment"),

        "ingested_at",
        "updated_at"
    )

    return summary_df

# COMMAND ----------

# MAGIC %md
# MAGIC ## Next Steps
# MAGIC
# MAGIC 1. **E0-3 Complete**: dim_team and dim_date seeded ✓
# MAGIC 2. **E1 Complete**: NCAA Bronze → Silver → Gold ✓
# MAGIC 3. **E2**: Add Reddit/Bluesky social media pipelines
# MAGIC 4. **E3**: Integrate social signals into excitement scoring
# MAGIC 5. **E4**: Build Databricks App dashboard
