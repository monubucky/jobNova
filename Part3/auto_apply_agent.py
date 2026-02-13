import asyncio
import json
import random
from playwright.async_api import async_playwright
from llm_mapper import map_fields


async def human_delay():
    await asyncio.sleep(random.uniform(0.5, 1.5))


async def simulate_human(page):
    await page.mouse.move(random.randint(100, 500), random.randint(100, 500))
    await page.mouse.wheel(0, 400)
    await human_delay()


async def extract_form_labels(page):
    labels = await page.eval_on_selector_all(
        "label",
        "elements => elements.map(el => el.innerText)"
    )
    return [l.strip() for l in labels if l.strip()]


async def fill_form(page, mapping, resume_data):
    inputs = await page.query_selector_all("input, textarea")

    for input_element in inputs:
        label = await input_element.get_attribute("aria-label")
        if not label:
            continue

        for form_label, resume_key in mapping.items():
            if form_label.lower() in label.lower():
                value = resume_data.get(resume_key)
                if value:
                    await input_element.click()
                    await human_delay()
                    await input_element.type(value, delay=100)


async def upload_resume(page, resume_path):
    file_input = await page.query_selector("input[type='file']")
    if file_input:
        await file_input.set_input_files(resume_path)


async def submit_form(page):
    await simulate_human(page)
    await page.evaluate("""
        const btn = document.querySelector("button[type='submit']");
        if (btn) btn.dispatchEvent(new MouseEvent('click', { bubbles: true }));
    """)


async def run_auto_apply(job_url):
    with open("resume.json") as f:
        resume_data = json.load(f)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )

        context = await browser.new_context()
        page = await context.new_page()
        page.set_default_timeout(60000000)


        print("Opening job page...")
        await page.goto(job_url)

        await page.wait_for_load_state("domcontentloaded")
        await page.wait_for_selector("form", timeout=60000)

        await page.wait_for_load_state("networkidle")

        await simulate_human(page)

        labels = await extract_form_labels(page)

        print("Mapping fields with AI...")
        mapping = await map_fields(labels, resume_data)

        print("Filling form...")
        await fill_form(page, mapping, resume_data)

        print("Uploading resume...")
        await upload_resume(page, resume_data["resume_path"])

        print("Submitting...")
        await submit_form(page)

        await human_delay()

        print("Done. Check if submission succeeded.")

        await asyncio.sleep(5)
        await browser.close()
