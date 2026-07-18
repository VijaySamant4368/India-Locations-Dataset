import json
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://igod.gov.in"
STATES_URL = f"{BASE}/sg/district/states"

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0"
})
headers = {
    "Referer": "https://igod.gov.in/",
    "X-Requested-With": "XMLHttpRequest",
}

def get_soup(url):
    r = session.get(url, timeout=30)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")

def get_states():
    soup = get_soup(STATES_URL)

    states = []

    state_box = soup.select_one("div.cat-box.state")
    if not state_box:
        raise Exception("Could not find states list.")

    for a in state_box.select("li a"):
        states.append({
            "name": a.get_text(strip=True),
            "url": a["href"]
        })

    return states


def get_sub_districts(url):
    print(url)

    if not url:
        return []

    soup = get_soup(url)

    target = int(soup.select("div.search-meta")[0].get_text(" ", strip=True).split(" ")[0])
    TARGET = target
    count = 0

    subdistricts = []

    for row in soup.select("div.search-result-row"):
        title = row.select_one("div.search-title")

        if title:
            name = title.get_text(" ", strip=True)
            if name:
                subdistricts.append(name)
                count+=1

    target-=count
    while target>0:
        next_tar = min(5, target)
        next_url = f"{url}_more/{count}/{next_tar}"
        r = session.get(
            next_url,
            headers=headers,
            allow_redirects=False,
        )
        soup = BeautifulSoup(r.text, "html.parser")
        rows = soup.select("div.search-title")
        for row in rows:
            name = row.get_text(" ", strip=True)
            if not name:
                continue
            subdistricts.append(name)
            count+=1
        target-=next_tar

    print(f"\t\t\tFound {count=} districts, Had {TARGET=} districts")
    if (TARGET != count):
        print("================EROROROOROROROROROOROROR================")
    return subdistricts

def get_districts(state_url):
    soup = get_soup(state_url)
    target = int(soup.select("div.search-meta")[0].get_text(" ", strip=True).split(" ")[0])
    count = 0
    
    print(state_url)

    districts = []

    for row in soup.select("div.search-result-row"):
        count+=1

        title = row.select_one("a.search-title")
        if not title:
            continue

        district_name = title.get_text(" ", strip=True)
        district_website = title.get("href")

        subdistrict_url = None
        blocks_url = None

        for btn in row.select("a.btn-detail"):
            text = btn.get_text(strip=True).lower()

            if "sub district" in text:
                subdistrict_url = urljoin(BASE, btn["href"])

            elif "block" in text:
                blocks_url = urljoin(BASE, btn["href"])

        print(f"      Fetching subdistricts for {district_name}...")

        try:
            subdistricts = get_sub_districts(subdistrict_url)
        except Exception as e:
            print(f"        Failed: {e}")
            subdistricts = []

        districts.append({
            "name": district_name,
            "website": district_website,
            "sub_districts": subdistricts,
            "blocks_url": blocks_url
        })

        time.sleep(0.25)

    target-=count
    while target>0:
        next_tar = min(target, 5)
        next_url = f"{state_url}_more/{count}/{next_tar}"
        r = session.get(
            next_url,
            headers=headers,
            allow_redirects=False,
        )
        soup = BeautifulSoup(r.text, "html.parser")
        rows = soup.select("div.search-result-row")
        for row in rows:
            title = row.select_one("a.search-title")
            if not title:
                continue
            count+=1

            district_name = title.get_text(" ", strip=True)
            district_website = title.get("href")
            print(district_name, district_website)

            subdistrict_url = None
            blocks_url = None

            for btn in row.select("a.btn-detail"):
                text = btn.get_text(strip=True).lower()

                if "sub district" in text:
                    subdistrict_url = urljoin(BASE, btn["href"])

                elif "block" in text:
                    blocks_url = urljoin(BASE, btn["href"])

            print(f"      Fetching subdistricts for {district_name}...")

            try:
                subdistricts = get_sub_districts(subdistrict_url)
            except Exception as e:
                print(f"        Failed: {e}")
                subdistricts = []

            districts.append({
                "name": district_name,
                "website": district_website,
                "sub_districts": subdistricts,
                "blocks_url": blocks_url
            })

            time.sleep(0.25)

        target-=next_tar

    return districts


def scrape():
    states = get_states()

    data = []

    print(f"Found {len(states)} States/UTs\n")

    for i, state in enumerate(states, start=1):
        # print(state)
        # if (state["name"] !="Uttar Pradesh"):    continue
        print(f"[{i}/{len(states)}] {state['name']}")

        try:
            districts = get_districts(state["url"])

            data.append({
                "state": state["name"],
                "districts": districts
            })

        except Exception as e:
            print(f"  Failed: {e}")
        time.sleep(0.5)

    return data


if __name__ == "__main__":
    result = scrape()

    with open("india_locations.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print("\nSaved to india_locations.json")