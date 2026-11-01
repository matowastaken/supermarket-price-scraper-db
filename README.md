# Supermarket Price Scraper & Database

> Database Systems coursework — team project
>
> *Originally developed in 2024; consolidated on GitHub in 2026.*

The original project was an end-to-end data engineering pipeline that scrapes product prices from three major Spanish supermarkets (**Carrefour**, **Mercadona**, **Eroski**), processes the raw data through a fixed ETL pipeline, populates a relational database designed from scratch, and enables cross-supermarket price comparison via SQL queries. In this repository we only include the web scrapers.

---

## Architecture

```
Scrapers (parallel)          ETL Pipeline           Relational DB
─────────────────            ────────────           ─────────────
carrefour_scraper_1.py  ─┐
carrefour_scraper_2.py  ─┤
carrefour_scraper_N.py  ─┤
                          ├──► data_pipeline.py ──► PostgreSQL / SQLite
mercadona_scraper_1.py  ─┤         │
mercadona_scraper_2.py  ─┤    (cleaning,             (ER diagram → schema)
                          │   normalisation,
eroski_scraper_1.py     ─┤    deduplication)
eroski_scraper_2.py     ─┘
```

---

## Key design decisions

**Parallel scraping**
Each supermarket is scraped by multiple identical scripts, each assigned a different subset of URLs. This distributes the workload across processes and significantly reduces total execution time.

**Fixed ETL pipeline**
Raw scraped data passes through a standardised processing pipeline before DB insertion: field normalisation, category mapping, price parsing, and deduplication.

**Entity-Relationship design**
The database schema was designed from scratch via an ER diagram, covering entities such as `Product`, `Category`, `Supermarket`, `Price`, and `Snapshot` (to track prices over time).

**SQL analysis**
Complex queries are used to answer questions such as:
- Price comparison per product across the three supermarkets
- Cheapest supermarket per product category
- Price variance per category

---

## Repository Structure

```
supermarket-price-scraper-db/
├── carrefour/
│   └── carrefour_webscraper.py
├── eroski/
│   └── eroski_webscraper.py
├── mercadona/
│   └── mercadona_webscraper.py
└── README.md
```

---

## Stack

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup4-darkgreen?style=flat)
![Selenium](https://img.shields.io/badge/Selenium-43B02A?style=flat&logo=selenium&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-4479A1?style=flat&logo=postgresql&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat&logo=pandas&logoColor=white)
