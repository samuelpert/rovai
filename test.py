import html
import json
import re
import sys
import urllib.request

import truststore

truststore.inject_into_ssl()

URL = "https://cadataapi.state.gov/api/TravelAdvisories"


def fetch():
    request = urllib.request.Request(URL, headers={"User-Agent": "rovai-test/0.1"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def clean(markup):
    text = re.sub(r"</?(p|li|ul|ol|h\d|div)\b[^>]*>|<br\s*/?>", "\n", markup)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())


def parse(record):
    title = record["Title"]
    level = re.search(r"Level (\d)", title)
    return {
        "country": re.split(r"\s[-–—]\s", title)[0].strip(),
        "level": int(level.group(1)) if level else None,
        "url": record["Link"],
        "updated": record["Updated"],
        "summary": clean(record["Summary"]),
    }


def main():
    query = " ".join(sys.argv[1:]) or "Colombia"
    advisories = [parse(record) for record in fetch()]
    print(f"{len(advisories)} advisories, {sum(a['level'] is None for a in advisories)} without a level")
    matches = [a for a in advisories if query.lower() in a["country"].lower()]
    if not matches:
        sys.exit(f"No advisory found for {query}")
    for a in matches:
        print(f"\n{a['country']} | Level {a['level']} | {a['updated'][:10]}\n{a['url']}\n\n{a['summary']}")


if __name__ == "__main__":
    main()
