"""
Open Gym - Youth Slot Booker
Requirements: pip install playwright && python -m playwright install chromium
"""

import asyncio
from playwright.async_api import async_playwright

URL = (
    "https://reservation.frontdesksuite.ca/rcfs/evajamescc/ReserveTime/"
    "StartReservation?pageId=96907058-93c6-46fd-bead-33729bea33c6"
    "&buttonId=d77ac9e5-1b42-4304-8c18-3765f5a9f4c7&culture=en&uiCulture=en"
)

# ── Fill these in before running ─────────────────────────────────────────────
USER_FIRST_NAME = "Your First Name"
USER_LAST_NAME  = "Your Last Name"
USER_EMAIL      = "your@email.com"
USER_PHONE      = "1234567890"
# ─────────────────────────────────────────────────────────────────────────────


async def book_slot():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # set True to run silently
        page = await browser.new_page()

        print("Opening reservation page...")
        await page.goto(URL, wait_until="networkidle")
        await page.screenshot(path="step1_loaded.png")

        # ── Step 1: Find and click "Open Gym - Youth" ────────────────────────
        print("Looking for 'Open Gym - Youth'...")
        try:
            # Try common patterns for activity selection buttons/links
            youth_selector = (
                "text=Open Gym - Youth, "
                "button:has-text('Open Gym - Youth'), "
                "a:has-text('Open Gym - Youth'), "
                "[data-activity*='youth' i], "
                "li:has-text('Open Gym - Youth')"
            )
            await page.locator(youth_selector).first.click()
            print("Clicked 'Open Gym - Youth'")
        except Exception as e:
            print(f"Could not auto-click activity: {e}")
            print("Taking screenshot so you can inspect the page...")
            await page.screenshot(path="step1_manual_needed.png")
            input("Please click 'Open Gym - Youth' manually, then press Enter to continue...")

        await page.wait_for_load_state("networkidle")
        await page.screenshot(path="step2_activity_selected.png")

        # ── Step 2: Select the first available time slot ─────────────────────
        print("Looking for available time slots...")
        try:
            slot_selector = (
                "button.available, "
                "button:has-text('Available'), "
                ".time-slot:not(.unavailable), "
                "[class*='available']:not([class*='un']), "
                "td.available, "
                "li.available"
            )
            slots = page.locator(slot_selector)
            count = await slots.count()
            print(f"Found {count} available slot(s)")

            if count == 0:
                print("No slots found automatically. Taking screenshot...")
                await page.screenshot(path="step2_no_slots.png")
                input("Please click a time slot manually, then press Enter to continue...")
            else:
                await slots.first.click()
                print("Clicked first available slot")
        except Exception as e:
            print(f"Slot selection error: {e}")
            await page.screenshot(path="step2_error.png")
            input("Please select a time slot manually, then press Enter to continue...")

        await page.wait_for_load_state("networkidle")
        await page.screenshot(path="step3_slot_selected.png")

        # ── Step 3: Fill in personal details ─────────────────────────────────
        print("Filling in personal details...")
        field_map = {
            "first": USER_FIRST_NAME,
            "last":  USER_LAST_NAME,
            "email": USER_EMAIL,
            "phone": USER_PHONE,
        }

        for keyword, value in field_map.items():
            try:
                selector = (
                    f"input[name*='{keyword}' i], "
                    f"input[placeholder*='{keyword}' i], "
                    f"input[id*='{keyword}' i]"
                )
                field = page.locator(selector).first
                await field.fill(value)
                print(f"  Filled '{keyword}' = {value}")
            except Exception:
                print(f"  Could not fill '{keyword}' automatically")

        await page.screenshot(path="step4_form_filled.png")

        # ── Step 4: Submit ────────────────────────────────────────────────────
        print("Submitting booking...")
        try:
            submit = page.locator(
                "button[type='submit'], "
                "input[type='submit'], "
                "button:has-text('Confirm'), "
                "button:has-text('Book'), "
                "button:has-text('Reserve'), "
                "button:has-text('Submit')"
            ).first
            await submit.click()
            await page.wait_for_load_state("networkidle")
            print("Form submitted!")
        except Exception as e:
            print(f"Auto-submit failed: {e}")
            input("Please click the submit/confirm button manually, then press Enter...")

        await page.screenshot(path="step5_confirmation.png")
        print("\nDone! Check step5_confirmation.png for the booking confirmation.")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(book_slot())
