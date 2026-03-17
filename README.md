\# YC AI Startup Directory Full Collector



A full data collection project for the public Y Combinator AI startup directory.



This project starts from homepage HTML analysis, then moves to browser network inspection, session reproduction, CSRF handling, paginated JSON collection, data normalization, deduplication, and CSV export.



The final output contains \*\*1,461\*\* YC AI startup records.



\---



\## Project Overview



The Y Combinator AI directory page is publicly accessible, but its data loading behavior is not purely static:



\- the homepage HTML only contains the first visible batch of startup cards

\- additional companies are loaded dynamically while scrolling

\- the frontend behaves like infinite scroll

\- the backend data is organized in paginated JSON responses



Because of that, a simple HTML-only scraper is not enough to collect the full dataset.



This project solves that by combining:



\- homepage HTML parsing for the first batch

\- browser DevTools network analysis

\- session and CSRF handling

\- JSON pagination for the remaining records



\---



\## Final Result



\- Total records collected: \*\*1,461\*\*

\- Output format: \*\*CSV\*\*

\- Output file: `outputs/yc\_ai\_startups\_full.csv`



Main fields include:



\- `id`

\- `slug`

\- `company\_name`

\- `yc\_batch`

\- `status`

\- `team\_size`

\- `location`

\- `city`

\- `country`

\- `year\_founded`

\- `one\_liner`

\- `long\_description`

\- `tags`

\- `website`

\- `small\_logo\_url`

\- `logo\_url`

\- `linkedin\_url`

\- `twitter\_url`

\- `github\_url`

\- `profile\_url`

\- `source\_page`



\---



\## Why This Project Is Interesting



This is not just a basic HTML scraping exercise.



The project demonstrates how to:



\- recognize that homepage HTML does not contain the full dataset

\- inspect frontend data loading behavior with browser DevTools

\- distinguish real data requests from unrelated requests

\- reproduce browser-like session behavior in Python

\- handle cookies, CSRF token, and XHR-style requests

\- collect a full public directory dataset in a structured way



This is much closer to a real-world scraping task than simply parsing static HTML.



\---



\## Key Challenges



\### 1. Homepage HTML was incomplete

Using only `requests + BeautifulSoup` could extract the first visible startup cards, but not the full dataset.



\### 2. The page used infinite scrolling

From a user perspective, the page keeps loading more companies while scrolling instead of using a traditional "next page" button.



\### 3. Browser requests and plain script requests returned different results

The same URL could return JSON in browser XHR requests, but HTML in plain Python requests.



\### 4. Frontend request context mattered

To successfully reproduce the JSON responses, the scraper needed to handle:



\- session cookies

\- CSRF token

\- XHR request headers

\- browser-like request context



\---



\## Solution



\### Step 1: Request homepage HTML

The scraper first requests the homepage HTML:



\- extracts the first batch of visible company cards

\- extracts the CSRF token from the page source



\### Step 2: Inspect browser network requests

Using browser DevTools, the project identifies the requests triggered while scrolling.



This reveals that:



\- the frontend uses infinite scroll

\- the backend returns paginated JSON for later batches



\### Step 3: Reproduce browser session behavior

The scraper uses `requests.Session()` to maintain cookies and session state.



It then sends JSON requests with the required headers, including:



\- `Accept: application/json`

\- `X-Requested-With: XMLHttpRequest`

\- `X-CSRF-Token`

\- `Referer`



\### Step 4: Collect paginated JSON data

The scraper loops through the remaining pages using the pagination metadata returned by the JSON responses:



\- `currentPage`

\- `totalPages`

\- `hasMore`



\### Step 5: Normalize and export data

Finally, the scraper:



\- normalizes HTML and JSON records into a consistent schema

\- joins tag lists

\- completes profile URLs

\- removes duplicates

\- exports the final dataset as CSV



\---



\## Tech Stack



\- Python

\- requests

\- requests.Session

\- BeautifulSoup4

\- pandas

\- logging

\- Browser DevTools (Network / XHR / Headers analysis)



\---



\## Project Structure



```text

yc\_startup\_directory\_scraper/

├─ src/

│  ├─ config.py

│  ├─ client.py

│  ├─ parser.py

│  ├─ exporter.py

│  ├─ logger.py

│  └─ main.py

├─ outputs/

├─ logs/

├─ requirements.txt

└─ README.md

Installation
pip install -r requirements.txt
Requirements

Example requirements.txt:

requests
beautifulsoup4
pandas
Usage

Run the project from the root directory:

python src/main.py
Example Log Output
2026-03-15 15:45:19 | INFO | page=30 获取到 11 条
2026-03-15 15:45:19 | INFO | Step 4: 保存 CSV...
2026-03-15 15:45:19 | INFO | ===== Run Summary =====
2026-03-15 15:45:19 | INFO | Total rows before dedupe: 1461
2026-03-15 15:45:19 | INFO | CSV file: outputs\yc_ai_startups_full.csv
2026-03-15 15:45:19 | INFO | Log file: logs\app.log
Example Output

Example records:

{
    "id": "",
    "slug": "scale-ai",
    "company_name": "Scale AI",
    "yc_batch": "S2016",
    "status": "Active",
    "team_size": "500 employees",
    "location": "San Francisco, CA, USA",
    "city": "",
    "country": "",
    "year_founded": "",
    "one_liner": "",
    "long_description": "Scale accelerates the development of AI within organizations of any size...",
    "tags": "artificial-intelligence|machine-learning",
    "website": "",
    "small_logo_url": "",
    "logo_url": "",
    "linkedin_url": "",
    "twitter_url": "",
    "github_url": "",
    "profile_url": "https://www.ycombinator.com/companies/scale-ai",
    "source_page": "https://www.ycombinator.com/companies/industry/ai"
}
{
    "id": "",
    "slug": "ontora",
    "company_name": "Ontora",
    "yc_batch": "P2026",
    "status": "Active",
    "team_size": "3 employees",
    "location": "San Francisco, CA, USA",
    "city": "",
    "country": "",
    "year_founded": "",
    "one_liner": "",
    "long_description": "Ontora unlocks real-time operational knowledge across the company...",
    "tags": "ai|feedback|robotic-process-automation",
    "website": "",
    "small_logo_url": "",
    "logo_url": "",
    "linkedin_url": "",
    "twitter_url": "",
    "github_url": "",
    "profile_url": "https://www.ycombinator.com/companies/ontora",
    "source_page": "https://www.ycombinator.com/companies/industry/ai"
}
What I Learned

Through this project, I improved my ability to:

parse structured information from public webpages

identify whether HTML contains complete or partial data

inspect frontend network requests in browser DevTools

distinguish real data requests from monitoring / script / translation requests

reproduce browser request context in Python

handle sessions, cookies, and CSRF tokens

organize scraping code into a modular and maintainable structure

Portfolio Highlights

This project shows that I can:

go beyond static HTML scraping

analyze frontend data loading behavior

reproduce browser-driven requests

collect full public datasets instead of only visible records

export clean and structured deliverables for downstream use

Notes

This project targets a public directory page and uses a reasonable request frequency.

The collection strategy focuses on:

public data

structured extraction

minimal request overhead

maintainable code organization

Future Improvements

Possible next steps:

add retry logic for failed pages

add progress summary by page

add CLI arguments for other YC industries

support exporting JSON in addition to CSV

normalize homepage HTML fields more closely to JSON fields

improve validation for missing fields

