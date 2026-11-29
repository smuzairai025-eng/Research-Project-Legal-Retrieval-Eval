"""Run Stage 5 preprocessing with the approved Configuration C."""

import argparse
import logging
from pathlib import Path

from .preprocess import run_prototype


def main() -> None:
    """Process an explicit Stage 5 source list with the production pipeline."""
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corpus", "sample", "inventory", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    run_prototype(
        args.corpus, args.sample, args.inventory, args.output,
        chunk_size=2000, chunk_overlap=200,
    )


if __name__ == "__main__":
    main()
