# GamePulse 🏀

**Real-time NCAA basketball excitement tracking powered by Databricks**

GamePulse surfaces the most exciting college basketball games during March Madness by combining live game data with social media signals from Reddit and Bluesky.

## The Magic

> "It's Saturday during March Madness. 50 games are happening. Which ones should I watch?"

GamePulse answers this in seconds with an **excitement score** (0-100) for each game, calculated from:
- 📊 **Game context**: Score margin, time remaining, upset potential
- 💬 **Social velocity**: How fast are fans posting about this game?
- 😊 **Sentiment analysis**: Is the community hyped or disappointed?
- 🎲 **Odds volatility**: Are betting markets reacting to something big?

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Unity Catalog                            │
│                    gamepulse.{bronze|silver|gold}               │
└─────────────────────────────────────────────────────────────────┘
         │                    │                    │
    ┌────▼────┐          ┌────▼────┐          ┌────▼────┐
    │ BRONZE  │    →     │ SILVER  │    →     │  GOLD   │
    │  Raw    │          │ Cleaned │          │Aggregated│
    └─────────┘          └─────────┘          └─────────┘

┌─────────────────────────────────────────────────────────────────┐
│              Spark Declarative Pipelines (DLT)                  │
│         NCAA Games → Social Posts → Transform → Aggregate       │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Databricks App                              │
│              Game Dashboard with Excitement Rankings            │
└─────────────────────────────────────────────────────────────────┘
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| **Platform** | Databricks |
| **Storage** | Delta Lake + Unity Catalog |
| **ETL** | Spark Declarative Pipelines |
| **Orchestration** | Databricks Workflows |
| **Frontend** | Databricks App (React) |
| **Data Sources** | NCAA API, Reddit, Bluesky |
| **Deployment** | Databricks Asset Bundles |

## Quick Start

### Prerequisites

- Databricks workspace with Unity Catalog enabled
- Databricks CLI installed and configured
- Python 3.10+

### Deploy

```bash
# Clone the repository
git clone https://github.com/thephilipjones/GamePulse.git
cd GamePulse

# Validate the bundle
databricks bundle validate

# Deploy to development
databricks bundle deploy -t dev

# Run the NCAA games pipeline
databricks bundle run ncaa_games_refresh -t dev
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
```

## Project Structure

```
gamepulse/
├── databricks.yml          # DAB configuration
├── resources/              # Pipeline and workflow YAML
├── src/
│   ├── pipelines/          # Spark Declarative Pipelines
│   ├── lib/                # Shared Python modules
│   └── app/                # Databricks App
├── tests/
└── docs/
```

## Data Flow

1. **Bronze Layer**: Raw ingestion from NCAA API and social platforms
2. **Silver Layer**: Cleaned, typed, and matched data
3. **Gold Layer**: Aggregated excitement scores for dashboard

## Roadmap

- [x] Project foundation and Unity Catalog setup
- [x] NCAA games pipeline (Bronze → Silver → Gold)
- [ ] Reddit social pipeline
- [ ] Bluesky social pipeline  
- [ ] Excitement scoring algorithm
- [ ] Databricks App dashboard
- [ ] Demo video and documentation

## Portfolio Context

This project demonstrates Databricks expertise for data engineering roles:

- **Spark Declarative Pipelines**: Declarative ETL with data quality expectations
- **Unity Catalog**: Centralized governance and lineage tracking
- **Delta Lake**: ACID transactions, time travel, schema evolution
- **Databricks Workflows**: Orchestration with scheduled triggers
- **Databricks Apps**: Full-stack data applications

## License

MIT License - See [LICENSE](LICENSE)

---

*Built with ❤️ for March Madness 2026*
