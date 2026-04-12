import argparse
from core.registry import build_brain, build_fallback_brain, build_hands
from session.session import Session, SessionConfig

def main():
    parser = argparse.ArgumentParser(description="RAG query CLI")
    parser.add_argument("--query", "-q", type=str)
    parser.add_argument("--verbose", "-v", action="store_true")
    args = parser.parse_args()

    session = Session(
        brain          = build_brain(),
        hands          = build_hands(),
        fallback_brain = build_fallback_brain(),
        cfg            = SessionConfig(),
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