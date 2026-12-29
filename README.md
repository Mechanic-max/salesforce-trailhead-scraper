# Salesforce Trailhead Scraper

A four-stage Python data collection pipeline for indexing Salesforce Trailhead trails, extracting module/project hierarchies and unit links, scraping full unit text content into structured folders, and merging the resulting text corpus into a single document.

> **Archived Project Notice:** This repository is an archived portfolio project. Target website DOM structures, GraphQL schemas, or API endpoints on Salesforce Trailhead may have changed since this code was written.

## Features & Workflow

1. **Stage 1 — Trail Discovery (`01_fetch_trails.py`)**: Queries the Trailhead GraphQL API (`LxIndexPage`) using cursor-based pagination to collect trail titles and URLs into `learning_data.csv`.
2. **Stage 2 — Trail Details Extraction (`02_scrape_trail_details.py`)**: Visits each trail page with Selenium and parses XPath selectors with Scrapy `Selector` to extract trail descriptions, points, estimated read times, modules/projects, and unit sub-heading URLs into `trailhead_details_trails_data.xlsx`.
3. **Stage 3 — Unit Content Extraction (`03_scrape_unit_content.py`)**: Iterates over the scraped unit URLs, extracts text from `#th-unit-content`, writes individual `.txt` files under `project/<Trail>/<Module>/`, and updates the Excel workbook with a `Scraped Text` column.
4. **Stage 4 — Corpus Merging (`04_merge_corpus.py`)**: Recursively walks the `project/` folder tree and concatenates all `.txt` files into a single `output.txt` text corpus.

## Project Structure

```text
salesforce-trailhead-scraper/
├── 01_fetch_trails.py
├── 02_scrape_trail_details.py
├── 03_scrape_unit_content.py
├── 04_merge_corpus.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Tech Stack

- **Python 3**
- **Requests** (GraphQL API pagination)
- **Selenium** & **chromedriver-binary** (browser automation)
- **Scrapy Selector** (XPath HTML parsing)
- **Pandas** & **OpenPyXL** (Excel export)

## Setup & Usage

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Run the pipeline stages sequentially:

```bash
# 1. Fetch trail titles and URLs into learning_data.csv
python 01_fetch_trails.py

# Copy or rename learning_data.csv to all_url_from_trail.csv (without header, or adjust input_csv)
# 2. Scrape trail, module, and unit metadata into trailhead_details_trails_data.xlsx
python 02_scrape_trail_details.py

# 3. Scrape unit content into project/ and update Excel
python 03_scrape_unit_content.py

# 4. Merge all scraped unit text files into output.txt
python 04_merge_corpus.py
```

## Disclaimer

This code is provided for educational and portfolio demonstration purposes only. Always review and comply with a website's Terms of Service and `robots.txt` before running automated data collection.
