import argparse
from core.registry import build_brain, build_fallback_brain, build_hands
from session.session import Session, SessionConfig

def main():
    parser = argparse.ArgumentParser(
        description="Query the RAG knowledge base. Omit --query for interactive mode.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "examples:\n"
            "  uv run rag_query.py\n"
            "  uv run rag_query.py --query \"What is explainable AI?\"\n"
            "  uv run rag_query.py -q \"Summarise key trends\" --verbose"
        ),
    )
    parser.add_argument("--query", "-q", type=str, metavar="TEXT",
                        help="run a single query and exit")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="print retrieved chunks alongside the answer")
    args = parser.parse_args()

    session = Session(
        brain          = build_brain(),
        hands          = build_hands(),
        fallback_brain = build_fallback_brain(),
        cfg            = SessionConfig(verbose=args.verbose),
    )

    if args.query:
        print(session.turn(args.query))
    else:
        print("Interactive mode. Ctrl+C to exit.")
        while True:
            q = input("\nQuery: ").strip()
            if q:
                print("\n" + session.turn(q))

if __name__ == "__main__":
    main()