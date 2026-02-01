# Sprint Change Proposal: Databricks-Native Transformation

**Date:** 2026-01-31
**Author:** Philip + SM Agent (Bob)
**Status:** Draft - Pending Approval
**Scope:** Major Architectural Pivot

---

## Executive Summary

Transform GamePulse from its current AWS/FastAPI/Dagster architecture to a **Databricks-native portfolio showcase** that demonstrates mastery of the Databricks ecosystem for a Field Engineering role.

**Timeline:** 60 hours over ~4 weeks (before March Madness 2026)
**Approach:** Fork repository, delete obsolete code, rebuild with Databricks best practices
**Outcome:** Live demo, video walkthrough, GitHub repo, AI-friendly documentation

---

## 1. Issue Summary

### Trigger
Strategic career pivot requiring the portfolio project to showcase Databricks-specific expertise rather than general AWS cloud engineering patterns.

### Problem Statement
The current GamePulse implementation (FastAPI + PostgreSQL/TimescaleDB + Dagster + AWS EC2) demonstrates solid data engineering fundamentals but does not showcase Databricks-specific capabilities. For a Field Engineering role focused on Databricks, the portfolio needs to demonstrate:

- Spark Declarative Pipelines (formerly DLT)
- Delta Lake + Unity Catalog
- Databricks Workflows
- Databricks Apps
- Medallion architecture patterns

### Evidence
- Current tech stack: FastAPI, SQLModel, PostgreSQL, TimescaleDB, Dagster, AWS EC2, React
- Target environment: Internal FE Databricks workspace (full features available)
- Domain knowledge and UX patterns are transferable
- 60-hour budget requires focused, efficient implementation

---

## 2. Impact Analysis

### 2.1 Epic Impact

| Epic | Current Status | Impact | Action |
|------|---------------|--------|--------|
| Epic 1: Foundation | ✅ Done | **Obsolete** | Delete - Replace with Databricks Foundation |
| Epic 2: Game Ingestion | ✅ Done | **Rewrite** | Spark Declarative Pipeline |
| Epic 3: API + Dashboard | ✅ Done | **Rewrite** | Databricks App |
| Epic 4: Social ELT | ✅ 90% Done | **Rewrite** | Spark Declarative Pipeline |
| Epic 5: Excitement | 📋 Backlog | **Redesign** | Delta Lake aggregations |
| Epic 6: Betting Odds | 📋 Backlog | **Defer** | Post-MVP streaming |
| Epic 7-10 | 📋 Backlog | **Redesign** | Adapt for Databricks |

### 2.2 Artifact Conflicts

| Artifact | Conflict Level | Required Changes |
|----------|---------------|------------------|
| `docs/PRD.md` | **High** | Add Databricks Architecture section, update tech stack |
| `docs/architecture.md` | **High** | Complete rewrite for Databricks patterns |
| `docs/epics.md` | **High** | New epic structure for Databricks |
| `backend/` | **Obsolete** | Delete entire directory |
| `frontend/` | **Partial** | Delete, but reference for Databricks App UX |
| `terraform/` | **Obsolete** | Delete entire directory |
| `.github/workflows/` | **Obsolete** | Replace with DABs deployment |
| `docker-compose.yml` | **Obsolete** | Delete |
| `CLAUDE.md` | **High** | Rewrite for Databricks patterns |

### 2.3 What's Preserved (Concepts Only)

| Concept | How It's Preserved |
|---------|-------------------|
| NCAA API integration | Rewrite ingestion logic in Spark |
| Reddit/Bluesky ingestion | Rewrite as Spark Declarative Pipeline |
| Game matching logic | Port to Spark UDF or Python module |
| Sentiment analysis (VADER) | Port to Spark UDF |
| Dashboard UX patterns | Reimplement in Databricks App |
| Dimensional modeling concepts | Adapt for Delta Lake |
| Excitement scoring algorithm | Implement as Gold layer aggregation |

---

## 3. Recommended Approach

### Selected Path: Fork & Rebuild

**Rationale:**
1. **Clean slate advantage** - Databricks best practices from ground up
2. **Time efficiency** - 60 hours is tight; avoid legacy code friction
3. **Portfolio clarity** - Pure Databricks showcase without mixed patterns
4. **Reuse opportunity** - Domain knowledge, data model concepts, UX patterns carry over
5. **Preservation** - Original AWS version remains in `main` branch as reference

### Databricks Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Unity Catalog                            │
│                    gamepulse.{bronze|silver|gold}               │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐
│     BRONZE      │   │     SILVER      │   │      GOLD       │
│  (Raw Ingested) │ → │  (Cleaned/      │ → │  (Aggregated/   │
│                 │   │   Transformed)  │   │   App-Ready)    │
└─────────────────┘   └─────────────────┘   └─────────────────┘
│ raw_ncaa_games  │   │ dim_team        │   │ game_excitement │
│ raw_reddit_posts│   │ dim_date        │   │ daily_summary   │
│ raw_bluesky     │   │ fact_game       │   │ team_rankings   │
│                 │   │ stg_social_posts│   │                 │
│                 │   │ fact_social_post│   │                 │
└─────────────────┘   └─────────────────┘   └─────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│              Spark Declarative Pipelines (DLT)                  │
│  Ingest Bronze → Transform Silver → Aggregate Gold             │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                   Databricks Workflows                          │
│  Scheduled triggers: 1-min during games, 15-min otherwise      │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                     Databricks App                              │
│  React Frontend → SQL Warehouse → Game Dashboard                │
└─────────────────────────────────────────────────────────────────┘
```

### Technology Mapping

| Current (AWS) | Databricks Replacement |
|---------------|------------------------|
| Dagster `@asset` | `@dlt.table()` in Spark Declarative Pipelines |
| PostgreSQL/TimescaleDB | Delta Lake tables in Unity Catalog |
| Alembic migrations | Delta Lake schema evolution |
| SQLModel ORM | Spark DataFrames + SQL |
| FastAPI endpoints | Databricks SQL endpoints |
| React + Chakra UI | Databricks App (React-based) |
| GitHub Actions CI/CD | Databricks Asset Bundles (DABs) |
| AWS EC2 + Terraform | Databricks workspace (existing) |
| APScheduler/cron | Databricks Workflows + triggers |
| httpx async client | `requests` in Spark driver |

---

## 4. New Epic Structure

### Epic Overview

| Epic | Name | Description | Est. Hours |
|------|------|-------------|------------|
| **E0** | Databricks Foundation | Unity Catalog, DAB structure, workspace setup | 8-10 |
| **E1** | NCAA Data Pipeline | Bronze→Silver for game data | 10-12 |
| **E2** | Social Media Pipeline | Bronze→Silver for Reddit/Bluesky | 10-12 |
| **E3** | Gold Layer & Analytics | Aggregations, excitement scoring | 8-10 |
| **E4** | Databricks App | Frontend dashboard | 12-15 |
| **E5** | Demo & Documentation | Video, polish, AI docs | 6-8 |
| | **Total** | | **54-67 hrs** |

---

### Epic 0: Databricks Foundation (8-10 hours)

**Goal:** Establish Unity Catalog structure, DAB project, and development patterns.

**Stories:**
1. **E0-1: Create Unity Catalog Structure**
   - Create catalog: `gamepulse`
   - Create schemas: `bronze`, `silver`, `gold`
   - Configure access permissions

2. **E0-2: Initialize DAB Project**
   - Set up `databricks.yml` configuration
   - Create bundle structure for pipelines and workflows
   - Configure CI/CD integration

3. **E0-3: Seed Dimensional Data**
   - Port `dim_team` data (NCAA teams with colors, aliases)
   - Port `dim_date` data (2024-2026 calendar)
   - Load as Delta tables in `silver` schema

4. **E0-4: Update Project Documentation**
   - Rewrite `CLAUDE.md` for Databricks patterns
   - Update `README.md` with new architecture
   - Create development setup guide

**Deliverables:**
- Unity Catalog with 3 schemas
- DAB project structure
- Dimensional tables loaded
- Updated documentation

---

### Epic 1: NCAA Data Pipeline (10-12 hours)

**Goal:** Ingest NCAA basketball games via Spark Declarative Pipeline.

**Stories:**
1. **E1-1: Create Bronze Ingestion Pipeline**
   - Spark Declarative Pipeline: `bronze_ncaa_games`
   - Python UDF to call NCAA API (henrygd/ncaa-api)
   - Store raw JSON in Delta table
   - Incremental ingestion pattern

2. **E1-2: Create Silver Transform**
   - Spark Declarative Pipeline: `silver_fact_game`
   - Parse raw JSON → structured columns
   - Join to `dim_team` for team resolution
   - Handle game status transitions

3. **E1-3: Configure Workflow Scheduling**
   - Databricks Workflow for pipeline orchestration
   - 1-minute schedule during game hours
   - 15-minute schedule otherwise
   - Error handling and retries

4. **E1-4: Add Data Quality Checks**
   - DLT expectations for data validation
   - Quarantine invalid records
   - Monitoring dashboard

**Deliverables:**
- `bronze.raw_ncaa_games` Delta table
- `silver.fact_game` Delta table
- Scheduled workflow (1-min polling)
- Data quality rules

---

### Epic 2: Social Media Pipeline (10-12 hours)

**Goal:** Ingest and process Reddit/Bluesky posts with game matching.

**Stories:**
1. **E2-1: Create Reddit Bronze Pipeline**
   - Spark Declarative Pipeline: `bronze_reddit_posts`
   - Python UDF for Reddit JSON endpoint
   - Rate limiting and incremental extraction
   - Store raw JSONB

2. **E2-2: Create Bluesky Bronze Pipeline**
   - Spark Declarative Pipeline: `bronze_bluesky_posts`
   - AT Protocol integration
   - Hashtag-based extraction
   - Store raw JSONB

3. **E2-3: Implement Game Matching Transform**
   - Port `GameMatcher` logic to Spark
   - Fuzzy team name matching
   - Date-based game resolution
   - Confidence scoring

4. **E2-4: Create Sentiment Analysis Transform**
   - VADER sentiment as Spark UDF
   - Process post titles
   - Score: -1 to +1 compound sentiment

5. **E2-5: Create Silver Social Posts Table**
   - Unified `silver.fact_social_post` table
   - Platform-agnostic schema
   - Matched to games with confidence

**Deliverables:**
- `bronze.raw_reddit_posts` Delta table
- `bronze.raw_bluesky_posts` Delta table
- `silver.fact_social_post` Delta table
- Sentiment scores populated

---

### Epic 3: Gold Layer & Analytics (8-10 hours)

**Goal:** Create aggregated tables for dashboard consumption.

**Stories:**
1. **E3-1: Create Game Excitement Score**
   - Aggregation: posts per game, avg sentiment, velocity
   - Multi-factor scoring algorithm
   - `gold.game_excitement` table

2. **E3-2: Create Daily Summary View**
   - Today's games ranked by excitement
   - Include team colors, scores, social counts
   - `gold.daily_game_summary` table/view

3. **E3-3: Create Social Feed Per Game**
   - Top posts per game sorted by engagement
   - Include sentiment, platform, timestamp
   - `gold.game_social_feed` table/view

4. **E3-4: Add Materialized Views**
   - Optimize for dashboard query patterns
   - Consider streaming tables if refresh needed

**Deliverables:**
- `gold.game_excitement` table
- `gold.daily_game_summary` view
- `gold.game_social_feed` view
- Query performance optimized

---

### Epic 4: Databricks App (12-15 hours)

**Goal:** Build React-based dashboard as Databricks App.

**Stories:**
1. **E4-1: Initialize Databricks App Project**
   - Create app structure per Databricks Apps SDK
   - Configure SQL warehouse connection
   - Set up development workflow

2. **E4-2: Build Game List Component**
   - Query `gold.daily_game_summary`
   - Display game cards with team colors
   - Sort by excitement score
   - Show game status (live/final/scheduled)

3. **E4-3: Build Social Feed Component**
   - Query `gold.game_social_feed` for selected game
   - Display posts with sentiment indicators
   - Platform badges (Reddit/Bluesky)
   - Link to original posts

4. **E4-4: Implement Auto-Refresh**
   - Polling mechanism for live updates
   - "Last updated" timestamp
   - Loading states and error handling

5. **E4-5: Apply Dark Theme & Polish**
   - Dark mode styling
   - Team color accents
   - Mobile-responsive layout
   - Accessibility basics

**Deliverables:**
- Deployed Databricks App
- Game dashboard with excitement ranking
- Social posts feed per game
- Auto-refresh functionality
- Dark theme, mobile-responsive

---

### Epic 5: Demo & Documentation (6-8 hours)

**Goal:** Create portfolio-ready presentation materials.

**Stories:**
1. **E5-1: Record Demo Video**
   - Walkthrough of data pipeline in Databricks UI
   - Show lineage in Unity Catalog
   - Demonstrate Databricks App
   - Explain architectural decisions

2. **E5-2: Create AI-Friendly Documentation**
   - Update CLAUDE.md with Databricks patterns
   - Document common commands and workflows
   - Create troubleshooting guide

3. **E5-3: Polish GitHub Repository**
   - Clean README with architecture diagram
   - Setup instructions for Databricks
   - Code organization and comments

**Deliverables:**
- 5-10 minute demo video
- Updated documentation
- Clean, professional repository

---

## 5. MVP Definition

### Minimum Viable Demo (Target: 45-50 hours)

**Must Have:**
- [ ] Unity Catalog with `gamepulse.{bronze,silver,gold}` schemas
- [ ] NCAA games pipeline: Bronze → Silver → Gold
- [ ] At least one social source (Reddit) pipeline
- [ ] Game matching and sentiment analysis
- [ ] `gold.daily_game_summary` with excitement ranking
- [ ] Basic Databricks App showing game list
- [ ] 1-minute refresh during game hours

**Should Have:**
- [ ] Both Reddit and Bluesky sources
- [ ] Social posts feed in app
- [ ] Team colors and status grouping in UI
- [ ] Dark theme

**Could Have (Post-MVP):**
- [ ] Streaming betting odds integration
- [ ] Advanced moment detection
- [ ] Win probability models
- [ ] Extensive video/demo polish

---

## 6. Implementation Plan

### Phase 1: Foundation (Week 1, ~15 hours)
- Fork repo, delete obsolete code
- Set up Unity Catalog structure
- Initialize DAB project
- Seed dimensional data
- Update documentation

### Phase 2: Data Pipelines (Week 2, ~20 hours)
- NCAA Bronze → Silver pipeline
- Reddit Bronze → Silver pipeline
- Game matching transform
- Sentiment analysis
- Configure workflows

### Phase 3: Gold Layer & App (Week 3, ~15 hours)
- Gold layer aggregations
- Databricks App scaffold
- Game list component
- Basic styling

### Phase 4: Polish (Week 4, ~10 hours)
- Social feed integration
- UI polish and dark theme
- Demo video
- Documentation cleanup

---

## 7. Handoff Plan

### Scope Classification: **Major**

This is a fundamental architectural change requiring complete reimplementation.

### Responsibilities

| Role | Responsibility |
|------|---------------|
| **Philip (Dev)** | Implementation of all epics, Databricks workspace setup |
| **AI Assistant** | Story drafting, code generation, documentation, reviews |
| **SM Agent (Bob)** | Sprint tracking, story validation, retrospectives |

### Immediate Next Steps

1. **Create `databricks-native` branch**
   ```bash
   git checkout -b databricks-native
   ```

2. **Delete obsolete directories**
   - `backend/` (except reference files)
   - `frontend/` (except reference files)
   - `terraform/`
   - `infrastructure/`
   - `docker-compose*.yml`
   - `.github/workflows/`

3. **Create new structure**
   ```
   gamepulse/
   ├── databricks.yml           # DAB configuration
   ├── src/
   │   ├── pipelines/           # Spark Declarative Pipelines
   │   │   ├── ncaa_games.py
   │   │   ├── reddit_posts.py
   │   │   └── transforms.py
   │   ├── workflows/           # Databricks Workflows
   │   └── app/                 # Databricks App
   ├── tests/
   ├── docs/
   │   ├── PRD.md              # Updated for Databricks
   │   ├── architecture.md     # New Databricks architecture
   │   └── stories/
   └── CLAUDE.md               # Updated for Databricks patterns
   ```

4. **Update PRD with Databricks section**
   - Add new "Databricks Architecture" section
   - Update technology stack
   - Revise epic structure

---

## 8. Success Criteria

### Technical Success
- [ ] Unity Catalog properly configured with lineage visible
- [ ] Spark Declarative Pipelines running on schedule
- [ ] Delta tables with proper schema evolution
- [ ] Databricks App deployed and functional
- [ ] Data refreshes within 2 minutes during games

### Portfolio Success
- [ ] Clean, professional codebase
- [ ] Clear demonstration of Databricks expertise
- [ ] Live demo runs smoothly
- [ ] Video walkthrough complete
- [ ] Documentation AI-friendly

### Timeline Success
- [ ] MVP functional by end of Week 3
- [ ] Polish complete by March Madness 2026
- [ ] Total effort within 60-hour budget

---

## 9. Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Databricks App learning curve | Medium | Medium | Start with simple components, iterate |
| NCAA API rate limits | Low | Low | Existing rate limiting logic transfers |
| Time overrun on UI | Medium | Medium | Prioritize data pipeline, simplify UI if needed |
| Workspace permissions | Low | High | Validate early in E0 |

---

## Approval

**Proposal Status:** Awaiting approval

To proceed with this Sprint Change Proposal, please confirm:

1. ✅ Fork repo approach (create `databricks-native` branch)
2. ✅ Delete obsolete AWS/FastAPI/Dagster code
3. ✅ New epic structure (E0-E5) as defined above
4. ✅ MVP scope (NCAA + Reddit + basic App)
5. ✅ 60-hour timeline targeting March Madness

**Your response:** Please confirm approval or request revisions.

---

*Generated by correct-course workflow*
*Sprint Change Proposal v1.0*
