import asyncio
import sys
from auto_apply_agent import run_auto_apply


async def runner(job_url: str):
    print("\n🚀 Starting Auto Apply Agent...\n")

    try:
        await run_auto_apply(job_url)
        print("\n✅ Process completed.\n")

    except asyncio.TimeoutError:
        print("\n⏳ Timeout occurred while loading the page.")
        print("This may happen if the site blocks automation or loads slowly.\n")

    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}\n")


def main():
    job_url = input("Enter Lever job URL: ").strip()

    if not job_url:
        print("❌ No URL entered. Exiting.")
        sys.exit(1)

    if "lever.co" not in job_url:
        print("⚠️ Warning: This does not look like a Lever job URL.")
        confirm = input("Continue anyway? (y/n): ").strip().lower()
        if confirm != "y":
            sys.exit(0)

    try:
        asyncio.run(runner(job_url))
    except KeyboardInterrupt:
        print("\n🛑 Process stopped by user.\n")
    except RuntimeError:
        # Handles Windows event loop edge cases
        loop = asyncio.get_event_loop()
        loop.run_until_complete(runner(job_url))


if __name__ == "__main__":
    main()
