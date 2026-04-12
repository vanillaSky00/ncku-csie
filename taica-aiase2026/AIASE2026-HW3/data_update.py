"""
Ingestion CLI. Reads locators from:
  - --locator flags  (single items)
  - --file           (text file with one locator per line)
  - --dir            (all supported files in a directory)
"""
import argparse
from core.registry import build_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Index documents into the RAG knowledge base. "
                    "Supports PDFs, Markdown, web URLs, and arXiv IDs. "
                    "Unchanged files are skipped automatically (hash cache).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "examples:\n"
            "  uv run data_update.py                              # index data/raw/\n"
            "  uv run data_update.py --dir data/raw\n"
            "  uv run data_update.py --locator path/to/paper.pdf\n"
            "  uv run data_update.py --locator https://arxiv.org/abs/2301.00001\n"
            "  uv run data_update.py --file urls.txt\n"
            "  uv run data_update.py --rebuild                    # ignore hash cache"
        ),
    )
    parser.add_argument(
        "--locator", "-l",
        action="append",
        default=[],
        metavar="URL_OR_PATH",
        help="arXiv URL/ID, local PDF/MD path, or web URL. Repeatable.",
    )
    parser.add_argument(
        "--file", "-f",
        type=str,
        default=None,
        metavar="LOCATORS_FILE",
        help="Path to a .txt file with one locator per line.",
    )
    parser.add_argument(
        "--dir", "-d",
        type=str,
        default=None,
        metavar="DIRECTORY",
        help="Ingest all supported files (.pdf, .md, .txt) in this directory.",
    )
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Clear index and reprocess everything (ignores hash cache).",
    )
    args = parser.parse_args()

    pipeline = build_pipeline()

    # Collect all locators
    locators = list(args.locator)
    if args.file:
        from pathlib import Path
        locators += Path(args.file).read_text().splitlines()

    if locators:
        summary = pipeline.run(locators, rebuild=args.rebuild)
    elif args.dir:
        summary = pipeline.run_directory(args.dir, rebuild=args.rebuild)
    else:
        # Default: ingest everything already in data/raw/
        summary = pipeline.run_directory("data/raw", rebuild=args.rebuild)

    print(f"\n[Done] processed={summary['processed']} "
          f"skipped={summary['skipped']} failed={summary['failed']}")


if __name__ == "__main__":
    main()