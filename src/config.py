from pathlib import Path

BASE_URL = "https://www.ycombinator.com/companies/industry/ai"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

OUTPUT_DIR = Path("outputs")
OUTPUT_FILE = OUTPUT_DIR / "yc_ai_startups_full.csv"

LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "app.log"

REQUEST_TIMEOUT = 60
REQUEST_SLEEP_SECONDS = 0.5