# Databricks notebook source
# MAGIC %md
# MAGIC # Dimensional Tables Pipeline
# MAGIC
# MAGIC This Spark Declarative Pipeline creates and maintains dimensional tables
# MAGIC for the GamePulse medallion architecture:
# MAGIC
# MAGIC - **dim_team**: NCAA basketball teams with colors, aliases for matching
# MAGIC - **dim_date**: Calendar dimension with NCAA tournament metadata

# COMMAND ----------

from pyspark import pipelines as dp
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, BooleanType, ArrayType, DateType
from datetime import datetime, timedelta

# COMMAND ----------

# MAGIC %md
# MAGIC ## dim_team: Team Dimension
# MAGIC
# MAGIC Contains NCAA Men's Basketball teams with:
# MAGIC - Team identifiers and names
# MAGIC - Conference affiliations
# MAGIC - Primary/secondary colors for UI
# MAGIC - Aliases for fuzzy matching social posts

# COMMAND ----------

def get_ncaa_teams():
    """
    Return NCAA Men's Basketball teams data.

    In production, this could be fetched from an API or external source.
    For MVP, we seed the top teams manually with accurate data.
    """
    teams = [
        # ACC
        {"team_id": "ncaam_150", "team_name": "Duke", "team_abbr": "DUKE", "conference_id": "acc", "conference_name": "ACC", "primary_color": "#003087", "secondary_color": "#FFFFFF", "aliases": ["Duke", "Blue Devils", "Duke Blue Devils"]},
        {"team_id": "ncaam_153", "team_name": "North Carolina", "team_abbr": "UNC", "conference_id": "acc", "conference_name": "ACC", "primary_color": "#7BAFD4", "secondary_color": "#FFFFFF", "aliases": ["UNC", "North Carolina", "Tar Heels", "Carolina"]},
        {"team_id": "ncaam_234", "team_name": "Wake Forest", "team_abbr": "WAKE", "conference_id": "acc", "conference_name": "ACC", "primary_color": "#9E7E38", "secondary_color": "#000000", "aliases": ["Wake Forest", "Wake", "Demon Deacons"]},
        {"team_id": "ncaam_228", "team_name": "Virginia", "team_abbr": "UVA", "conference_id": "acc", "conference_name": "ACC", "primary_color": "#232D4B", "secondary_color": "#F84C1E", "aliases": ["Virginia", "UVA", "Cavaliers", "Wahoos"]},
        {"team_id": "ncaam_59", "team_name": "Clemson", "team_abbr": "CLEM", "conference_id": "acc", "conference_name": "ACC", "primary_color": "#F56600", "secondary_color": "#522D80", "aliases": ["Clemson", "Tigers"]},

        # Big Ten
        {"team_id": "ncaam_127", "team_name": "Michigan State", "team_abbr": "MSU", "conference_id": "big_ten", "conference_name": "Big Ten", "primary_color": "#18453B", "secondary_color": "#FFFFFF", "aliases": ["Michigan State", "MSU", "Spartans"]},
        {"team_id": "ncaam_130", "team_name": "Michigan", "team_abbr": "MICH", "conference_id": "big_ten", "conference_name": "Big Ten", "primary_color": "#00274C", "secondary_color": "#FFCB05", "aliases": ["Michigan", "Wolverines"]},
        {"team_id": "ncaam_194", "team_name": "Purdue", "team_abbr": "PUR", "conference_id": "big_ten", "conference_name": "Big Ten", "primary_color": "#CEB888", "secondary_color": "#000000", "aliases": ["Purdue", "Boilermakers"]},
        {"team_id": "ncaam_84", "team_name": "Illinois", "team_abbr": "ILL", "conference_id": "big_ten", "conference_name": "Big Ten", "primary_color": "#E84A27", "secondary_color": "#13294B", "aliases": ["Illinois", "Fighting Illini", "Illini"]},
        {"team_id": "ncaam_87", "team_name": "Indiana", "team_abbr": "IND", "conference_id": "big_ten", "conference_name": "Big Ten", "primary_color": "#990000", "secondary_color": "#FFFFFF", "aliases": ["Indiana", "Hoosiers", "IU"]},
        {"team_id": "ncaam_275", "team_name": "Wisconsin", "team_abbr": "WIS", "conference_id": "big_ten", "conference_name": "Big Ten", "primary_color": "#C5050C", "secondary_color": "#FFFFFF", "aliases": ["Wisconsin", "Badgers"]},
        {"team_id": "ncaam_171", "team_name": "Ohio State", "team_abbr": "OSU", "conference_id": "big_ten", "conference_name": "Big Ten", "primary_color": "#BB0000", "secondary_color": "#666666", "aliases": ["Ohio State", "OSU", "Buckeyes"]},

        # SEC
        {"team_id": "ncaam_96", "team_name": "Kentucky", "team_abbr": "UK", "conference_id": "sec", "conference_name": "SEC", "primary_color": "#0033A0", "secondary_color": "#FFFFFF", "aliases": ["Kentucky", "UK", "Wildcats", "Cats"]},
        {"team_id": "ncaam_8", "team_name": "Auburn", "team_abbr": "AUB", "conference_id": "sec", "conference_name": "SEC", "primary_color": "#0C2340", "secondary_color": "#E87722", "aliases": ["Auburn", "Tigers", "War Eagle"]},
        {"team_id": "ncaam_2", "team_name": "Alabama", "team_abbr": "ALA", "conference_id": "sec", "conference_name": "SEC", "primary_color": "#9E1B32", "secondary_color": "#FFFFFF", "aliases": ["Alabama", "Bama", "Crimson Tide", "Tide"]},
        {"team_id": "ncaam_213", "team_name": "Tennessee", "team_abbr": "TENN", "conference_id": "sec", "conference_name": "SEC", "primary_color": "#FF8200", "secondary_color": "#FFFFFF", "aliases": ["Tennessee", "Vols", "Volunteers"]},
        {"team_id": "ncaam_21", "team_name": "Arkansas", "team_abbr": "ARK", "conference_id": "sec", "conference_name": "SEC", "primary_color": "#9D2235", "secondary_color": "#FFFFFF", "aliases": ["Arkansas", "Razorbacks", "Hogs"]},
        {"team_id": "ncaam_57", "team_name": "Florida", "team_abbr": "FLA", "conference_id": "sec", "conference_name": "SEC", "primary_color": "#0021A5", "secondary_color": "#FA4616", "aliases": ["Florida", "Gators", "UF"]},
        {"team_id": "ncaam_251", "team_name": "Texas", "team_abbr": "TEX", "conference_id": "sec", "conference_name": "SEC", "primary_color": "#BF5700", "secondary_color": "#FFFFFF", "aliases": ["Texas", "Longhorns", "UT"]},
        {"team_id": "ncaam_201", "team_name": "Texas A&M", "team_abbr": "TAMU", "conference_id": "sec", "conference_name": "SEC", "primary_color": "#500000", "secondary_color": "#FFFFFF", "aliases": ["Texas A&M", "TAMU", "Aggies"]},

        # Big 12
        {"team_id": "ncaam_2305", "team_name": "Houston", "team_abbr": "HOU", "conference_id": "big_12", "conference_name": "Big 12", "primary_color": "#C8102E", "secondary_color": "#FFFFFF", "aliases": ["Houston", "Cougars", "Coogs"]},
        {"team_id": "ncaam_2306", "team_name": "Kansas", "team_abbr": "KU", "conference_id": "big_12", "conference_name": "Big 12", "primary_color": "#0051BA", "secondary_color": "#E8000D", "aliases": ["Kansas", "Jayhawks", "KU", "Rock Chalk"]},
        {"team_id": "ncaam_66", "team_name": "Baylor", "team_abbr": "BAY", "conference_id": "big_12", "conference_name": "Big 12", "primary_color": "#003015", "secondary_color": "#FFB81C", "aliases": ["Baylor", "Bears"]},
        {"team_id": "ncaam_239", "team_name": "Iowa State", "team_abbr": "ISU", "conference_id": "big_12", "conference_name": "Big 12", "primary_color": "#C8102E", "secondary_color": "#F1BE48", "aliases": ["Iowa State", "ISU", "Cyclones"]},
        {"team_id": "ncaam_2641", "team_name": "Cincinnati", "team_abbr": "CIN", "conference_id": "big_12", "conference_name": "Big 12", "primary_color": "#E00122", "secondary_color": "#000000", "aliases": ["Cincinnati", "Cincy", "Bearcats"]},
        {"team_id": "ncaam_2628", "team_name": "BYU", "team_abbr": "BYU", "conference_id": "big_12", "conference_name": "Big 12", "primary_color": "#002E5D", "secondary_color": "#FFFFFF", "aliases": ["BYU", "Brigham Young", "Cougars"]},
        {"team_id": "ncaam_2641", "team_name": "UCF", "team_abbr": "UCF", "conference_id": "big_12", "conference_name": "Big 12", "primary_color": "#BA9B37", "secondary_color": "#000000", "aliases": ["UCF", "Central Florida", "Knights"]},
        {"team_id": "ncaam_2636", "team_name": "Arizona", "team_abbr": "ARIZ", "conference_id": "big_12", "conference_name": "Big 12", "primary_color": "#CC0033", "secondary_color": "#003366", "aliases": ["Arizona", "Wildcats"]},
        {"team_id": "ncaam_2632", "team_name": "Arizona State", "team_abbr": "ASU", "conference_id": "big_12", "conference_name": "Big 12", "primary_color": "#8C1D40", "secondary_color": "#FFC627", "aliases": ["Arizona State", "ASU", "Sun Devils"]},
        {"team_id": "ncaam_2633", "team_name": "Colorado", "team_abbr": "COL", "conference_id": "big_12", "conference_name": "Big 12", "primary_color": "#CFB87C", "secondary_color": "#000000", "aliases": ["Colorado", "Buffaloes", "Buffs", "CU"]},

        # Big East
        {"team_id": "ncaam_156", "team_name": "UConn", "team_abbr": "CONN", "conference_id": "big_east", "conference_name": "Big East", "primary_color": "#000E2F", "secondary_color": "#FFFFFF", "aliases": ["UConn", "Connecticut", "Huskies"]},
        {"team_id": "ncaam_112", "team_name": "Marquette", "team_abbr": "MARQ", "conference_id": "big_east", "conference_name": "Big East", "primary_color": "#003366", "secondary_color": "#FFCC00", "aliases": ["Marquette", "Golden Eagles"]},
        {"team_id": "ncaam_2507", "team_name": "Creighton", "team_abbr": "CREI", "conference_id": "big_east", "conference_name": "Big East", "primary_color": "#005CA9", "secondary_color": "#FFFFFF", "aliases": ["Creighton", "Bluejays"]},
        {"team_id": "ncaam_222", "team_name": "Villanova", "team_abbr": "NOVA", "conference_id": "big_east", "conference_name": "Big East", "primary_color": "#003366", "secondary_color": "#FFFFFF", "aliases": ["Villanova", "Nova", "Wildcats"]},
        {"team_id": "ncaam_2550", "team_name": "Xavier", "team_abbr": "XAV", "conference_id": "big_east", "conference_name": "Big East", "primary_color": "#0C2340", "secondary_color": "#9EA2A2", "aliases": ["Xavier", "Musketeers"]},

        # Pac-12 (remaining after realignment)
        {"team_id": "ncaam_24", "team_name": "UCLA", "team_abbr": "UCLA", "conference_id": "big_ten", "conference_name": "Big Ten", "primary_color": "#2D68C4", "secondary_color": "#F2A900", "aliases": ["UCLA", "Bruins"]},
        {"team_id": "ncaam_30", "team_name": "USC", "team_abbr": "USC", "conference_id": "big_ten", "conference_name": "Big Ten", "primary_color": "#990000", "secondary_color": "#FFC72C", "aliases": ["USC", "Trojans", "Southern Cal"]},
        {"team_id": "ncaam_183", "team_name": "Oregon", "team_abbr": "ORE", "conference_id": "big_ten", "conference_name": "Big Ten", "primary_color": "#154733", "secondary_color": "#FEE123", "aliases": ["Oregon", "Ducks"]},
        {"team_id": "ncaam_264", "team_name": "Washington", "team_abbr": "WASH", "conference_id": "big_ten", "conference_name": "Big Ten", "primary_color": "#4B2E83", "secondary_color": "#B7A57A", "aliases": ["Washington", "Huskies", "UW"]},

        # Other notable teams
        {"team_id": "ncaam_2390", "team_name": "Gonzaga", "team_abbr": "GONZ", "conference_id": "wcc", "conference_name": "WCC", "primary_color": "#002967", "secondary_color": "#C8102E", "aliases": ["Gonzaga", "Zags", "Bulldogs"]},
        {"team_id": "ncaam_2393", "team_name": "Saint Mary's", "team_abbr": "SMC", "conference_id": "wcc", "conference_name": "WCC", "primary_color": "#003DA5", "secondary_color": "#BA0C2F", "aliases": ["Saint Mary's", "St. Mary's", "Gaels"]},
        {"team_id": "ncaam_2429", "team_name": "San Diego State", "team_abbr": "SDSU", "conference_id": "mwc", "conference_name": "Mountain West", "primary_color": "#A6192E", "secondary_color": "#000000", "aliases": ["San Diego State", "SDSU", "Aztecs"]},
        {"team_id": "ncaam_2440", "team_name": "Memphis", "team_abbr": "MEM", "conference_id": "aac", "conference_name": "AAC", "primary_color": "#003087", "secondary_color": "#898D8D", "aliases": ["Memphis", "Tigers"]},
    ]
    return teams


@dp.materialized_view(
    name="silver.dim_team",
    comment="NCAA basketball teams dimension with colors and aliases for matching"
)
def silver_dim_team():
    """
    Dimension table for NCAA basketball teams.

    Includes team identifiers, conference affiliations, colors for UI,
    and aliases for fuzzy matching social media posts to games.
    """
    teams = get_ncaa_teams()

    # Create DataFrame with proper schema
    df = spark.createDataFrame(teams)

    # Add surrogate key and metadata
    return df.select(
        F.monotonically_increasing_id().alias("team_key"),
        F.col("team_id"),
        F.col("team_name"),
        F.col("team_abbr"),
        F.col("conference_id"),
        F.col("conference_name"),
        F.col("primary_color"),
        F.col("secondary_color"),
        F.col("aliases").cast("array<string>"),  # Use aliases from source data
        F.lit(True).alias("is_current"),
        F.current_timestamp().alias("valid_from"),
        F.lit(None).cast("timestamp").alias("valid_to"),
        F.current_timestamp().alias("created_at"),
        F.current_timestamp().alias("updated_at")
    )

# COMMAND ----------

# MAGIC %md
# MAGIC ## dim_date: Date Dimension
# MAGIC
# MAGIC Calendar dimension with:
# MAGIC - Standard date attributes (year, month, day, day of week)
# MAGIC - NCAA tournament metadata (tournament_round, is_march_madness)
# MAGIC - Sports-specific attributes (is_weekend, is_rivalry_week)

# COMMAND ----------

def generate_date_range(start_year=2024, end_year=2027):
    """
    Generate date dimension data for specified year range.
    Includes NCAA tournament metadata.
    """
    from datetime import date

    dates = []
    start_date = date(start_year, 1, 1)
    end_date = date(end_year, 12, 31)

    current_date = start_date
    while current_date <= end_date:
        # NCAA Tournament typically runs mid-March to early April
        month = current_date.month
        day = current_date.day

        # Determine tournament round (approximate dates)
        tournament_round = None
        is_march_madness = False

        if month == 3:
            if 14 <= day <= 15:
                tournament_round = "First Four"
                is_march_madness = True
            elif 16 <= day <= 17:
                tournament_round = "Round of 64"
                is_march_madness = True
            elif 18 <= day <= 19:
                tournament_round = "Round of 32"
                is_march_madness = True
            elif 23 <= day <= 24:
                tournament_round = "Sweet 16"
                is_march_madness = True
            elif 25 <= day <= 26:
                tournament_round = "Elite 8"
                is_march_madness = True
            elif 29 <= day <= 30:
                tournament_round = "Final Four"
                is_march_madness = True
        elif month == 4 and day <= 3:
            tournament_round = "Championship"
            is_march_madness = True

        dates.append({
            "date_key": int(current_date.strftime("%Y%m%d")),
            "full_date": current_date.isoformat(),
            "year": current_date.year,
            "month": current_date.month,
            "day": current_date.day,
            "day_of_week": current_date.weekday(),  # 0=Monday, 6=Sunday
            "day_name": current_date.strftime("%A"),
            "month_name": current_date.strftime("%B"),
            "quarter": (current_date.month - 1) // 3 + 1,
            "is_weekend": current_date.weekday() >= 5,
            "is_march_madness": is_march_madness,
            "tournament_round": tournament_round,
            "ncaa_season": f"{current_date.year - 1}-{str(current_date.year)[2:]}" if current_date.month <= 6 else f"{current_date.year}-{str(current_date.year + 1)[2:]}"
        })

        current_date += timedelta(days=1)

    return dates


@dp.materialized_view(
    name="silver.dim_date",
    comment="Calendar dimension with NCAA tournament metadata"
)
def silver_dim_date():
    """
    Date dimension table for temporal analysis.

    Includes standard calendar attributes plus NCAA-specific metadata
    like tournament rounds and March Madness indicators.
    """
    dates = generate_date_range(2024, 2027)

    df = spark.createDataFrame(dates)

    return df.select(
        F.col("date_key"),
        F.to_date(F.col("full_date")).alias("full_date"),
        F.col("year"),
        F.col("month"),
        F.col("day"),
        F.col("day_of_week"),
        F.col("day_name"),
        F.col("month_name"),
        F.col("quarter"),
        F.col("is_weekend"),
        F.col("is_march_madness"),
        F.col("tournament_round"),
        F.col("ncaa_season"),
        F.current_timestamp().alias("created_at")
    )
