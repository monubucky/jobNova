import asyncio
import logging
import re
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import requests
from llm import choose_career_page
from config import HEADLESS, TIMEOUT

logging.basicConfig(level=logging.INFO)

CAREER_KEYWORDS = [
    "careers",
    "jobs",
    "join",
    "work-with-us",
    "opportunities"
]


async def extract_company_from_linkedin(page):
    try:
        company = await page.locator("a.topcard__org-name-link").inner_text()
        return company.strip()
    except:
        return None


def fallback_find_career_link(links):
    for link in links:
        for keyword in CAREER_KEYWORDS:
            if keyword in link.lower():
                return link
    return None


async def get_company_website(company_name):
    query = f"https://www.google.com/search?q={company_name}+official+website"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(query, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")

    for a in soup.find_all("a"):
        href = a.get("href")
        if href and "http" in href and "google" not in href:
            return href.split("&")[0]
    return None


async def extract_job_link(page):
    links = await page.eval_on_selector_all(
        "a",
        "elements => elements.map(el => el.href)"
    )

    for link in links:
        if any(x in link.lower() for x in ["job", "position", "lever", "greenhouse"]):
            return link

    return None


async def run_job_source_agent(linkedin_url: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=HEADLESS)
        page = await browser.new_page()

        logging.info("Opening LinkedIn job page...")
        await page.goto(linkedin_url, timeout=TIMEOUT)

        await asyncio.sleep(3)

        company_name = await extract_company_from_linkedin(page)

        if not company_name:
            await browser.close()
            return {"error": "Could not extract company name"}

        logging.info(f"Company: {company_name}")

        await browser.close()

    logging.info("Searching for company website...")
    company_url = await get_company_website(company_name)

    if not company_url:
        return {"error": "Could not find company website"}

    logging.info(f"Company Website: {company_url}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=HEADLESS)
        page = await browser.new_page()

        await page.goto(company_url, timeout=TIMEOUT)
        await asyncio.sleep(3)

        links = await page.eval_on_selector_all(
            "a",
            "elements => elements.map(el => el.href)"
        )

        career_url = await choose_career_page(links[:30])

        if not career_url or not career_url.startswith("http"):
            logging.info("Using fallback keyword matching...")
            career_url = fallback_find_career_link(links)

        if not career_url:
            await browser.close()
            return {"error": "Could not determine career page"}

        logging.info(f"Career Page: {career_url}")

        await page.goto(career_url, timeout=TIMEOUT)
        await asyncio.sleep(3)

        job_url = await extract_job_link(page)

        await browser.close()

        if not job_url:
            return {"error": "Could not find job listing"}

        return {
            "company_name": company_name,
            "career_page_url": career_url,
            "open_position_url": job_url
        }
