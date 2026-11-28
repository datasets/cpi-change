import csv
import io
import re

import requests

PAGE = "https://www.ers.usda.gov/data-products/food-price-outlook"
BASE = "https://www.ers.usda.gov"
HEADERS = {"User-Agent": "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"}
# The file name carries the year range (e.g. ...-1974-through-2025.csv), so find the current link on the page.
LINK = re.compile(r'href="(/media/\d+/annual-percent-changes-in-selected-consumer-price-indexes-1974-through-\d{4}\.csv)[^"]*"')


def process():
    page = requests.get(PAGE, headers=HEADERS, timeout=60)
    page.raise_for_status()
    match = LINK.search(page.text)
    if not match:
        raise SystemExit("annual CPI CSV link not found on " + PAGE)
    response = requests.get(BASE + match.group(1), headers=HEADERS, timeout=60)
    response.raise_for_status()
    rows = list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))
    rows = [r for r in rows if any(c.strip() for c in r)]
    assert rows[0] == ["Consumer Price Index item", "Year", "Percent change"], rows[0]
    assert len(rows) > 1000, len(rows)
    with open("data/data.csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


if __name__ == "__main__":
    process()
