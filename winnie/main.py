import asyncio
import logging

from winnie.bot import run_bot
from winnie.config import load_settings


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [winnie] %(message)s",
    )
    settings = load_settings()
    asyncio.run(run_bot(settings))


if __name__ == "__main__":
    main()
