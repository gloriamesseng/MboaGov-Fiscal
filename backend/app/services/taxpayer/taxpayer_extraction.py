from __future__ import annotations
import os
import re
import asyncio
from datetime import date, datetime
from typing import Optional, List
from core.config import BASE_URL, USER_AGENT, TAXPAYER_OUTPUT_DIR
import httpx
from bs4 import BeautifulSoup
from core.logging import LoggingService
from tqdm import tqdm
logger= LoggingService.get_logger(
    file_name="taxpayer_extraction.log"
)

MONTHS = [
    "janvier",
    "février",
    "mars",
    "avril",
    "mai",
    "juin",
    "juillet",
    "août",
    "septembre",
    "octobre",
    "novembre",
    "décembre",
]


def build_month_label(year: int, month_index: int) -> str:
    return f"{MONTHS[month_index - 1]}_{year}"

def create_client() -> httpx.Client:
    return httpx.Client(
        headers={
            "User-Agent": USER_AGENT,
            "Referer": BASE_URL,
        },
        follow_redirects=True,
        timeout=30.0,
    )
    
def fetch_aspnet_page(client: httpx.Client) -> str:
    """
    Fetch initial ASP.NET page + extract form tokens.
    """

    try:
        logger.info("Fetching ASP.NET page (GET)...")

        response = client.get(BASE_URL)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        viewstate = soup.find("input", {"name": "__VIEWSTATE"})
        eventvalidation = soup.find("input", {"name": "__EVENTVALIDATION"})
        generator = soup.find("input", {"name": "__VIEWSTATEGENERATOR"})

        form_data = {
            "__VIEWSTATE": viewstate["value"] if viewstate else "",
            "__EVENTVALIDATION": eventvalidation["value"] if eventvalidation else "",
            "__VIEWSTATEGENERATOR": generator["value"] if generator else "",
        }

        logger.info("Submitting POST request for dataset generation...")

        payload = {
            **form_data,
            "ctl00$MainContent$btnAfficher": "Afficher",
        }

        post_response = client.post(BASE_URL, data=payload)
        post_response.raise_for_status()

        return post_response.text

    except httpx.HTTPError as e:
        logger.exception(f"HTTP error while fetching ASP.NET page: {e}")
        raise

    except Exception as e:
        logger.exception(f"Unexpected error in fetch_aspnet_page: {e}")
        raise
    
def extract_month_links(html: str, target_year: int) -> List[tuple[str, str]]:
    """
    Extract (month_name, url) from HTML page.
    """

    soup = BeautifulSoup(html, "html.parser")
    links = soup.find_all("a")

    results = []

    for link in links:
        text = link.text.strip().lower()
        href = link.get("href")

        if not href:
            continue

        # match mois + année dynamique
        match = any(month in text for month in MONTHS)

        if match and str(target_year) in text:
            results.append((link.text.strip(), href))

    return results

def download_file(client: httpx.Client, month_name: str, url_suffix: str, year: int) -> Optional[str]:
    """
    Download Excel file safely with progress bar.
    """

    try:
        clean_suffix = url_suffix.replace("/../../..", "")

        if not clean_suffix.startswith("/"):
            clean_suffix = "/" + clean_suffix

        file_url = f"http://fiscalis.dgi.cm{clean_suffix}"
        filename = f"contribuable_{year}_{month_name.lower().replace(' ', '_')}.xlsx"
        file_path = os.path.join(TAXPAYER_OUTPUT_DIR, filename)
        logger.info(f"ABS OUTPUT DIR: {os.path.abspath(TAXPAYER_OUTPUT_DIR)}")
        logger.info(f"FILE WILL BE SAVED TO: {file_path}")
        logger.info(f"Downloading {month_name} -> {file_url}")

        with client.stream("GET", file_url) as response:
            response.raise_for_status()

            total = int(response.headers.get("Content-Length", 0))

            with tqdm(total=total, unit="B", unit_scale=True, desc=month_name) as bar:
                with open(file_path, "wb") as f:
                    for chunk in response.iter_bytes(4096):
                        f.write(chunk)
                        bar.update(len(chunk))

        logger.success(f"Saved: {file_path}")
        return file_path

    except Exception as e:
        logger.exception(f"Failed download {month_name}: {e}")
        return None
        
def run_extraction(start_year: int = 2026):
    """
    Extract monthly datasets until no more files exist.
    """
    client = create_client()

    try:
        html = fetch_aspnet_page(client)

        current_year = start_year
        month_index = 1

        logger.info(f"Starting extraction from year={start_year}")

        while True:
            month_label = build_month_label(current_year, month_index)

            links = extract_month_links(html, current_year)

            # search match for current month
            match = next(
                (l for l in links if month_label.split("_")[0] in l[0].lower()),
                None,
            )

            if not match:
                logger.warning(f"No data found for {month_label}, stopping extraction.")
                break

            month_name, url = match

            file_path = download_file(client, month_name, url, current_year)

            if file_path is None:
                logger.warning("Download failed, stopping pipeline.")
                break

            month_index += 1

            if month_index > 12:
                current_year += 1
                month_index = 1

        logger.success("Extraction completed successfully.")

    finally:
        client.close()