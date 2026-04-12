# skill_builder.py
"""
Generate skill.md from the RAG knowledge base.

Workflow:
  1. Query the RAG session with a curated set of global questions that
     cover the breadth of the indexed knowledge.
  2. Collect the answers (each grounded in retrieved context).
  3. Ask the LLM to synthesize all answers into a structured Skill document.
  4. Write the document to --output (default: skill.md).
"""
from __future__ import annotations

import argparse
from core.registry import build_brain, build_fallback_brain, build_hands
from session.session import Session, SessionConfig

# ── Global questions for systematic knowledge extraction ──────────────────────

GLOBAL_QUESTIONS: list[str] = [
    "What are the main topics and subtopics covered in this knowledge base?",
    "What are the most important core concepts and their definitions?",
    "What are the current trends and recent developments in this field?",
    "Who are the key authors, researchers, institutions, or organizations mentioned?",
    "What tools, frameworks, libraries, or methodologies are most frequently referenced?",
    "What are the widely accepted best practices and recommended approaches?",
    "What are the open questions, limitations, or areas for future research?",
    "Give 3–5 representative example questions and concise answers from this knowledge base.",
]

SYNTHESIS_SYSTEM = """\
You are an expert knowledge curator writing a structured Skill document for an AI agent.
Be precise and dense — every sentence must carry information.
Use bullet points for lists. Avoid filler.
"""

SYNTHESIS_USER = """\
Synthesize the Q&A pairs below into a Skill document with these exact section headings:

## Overview
(≤200 words — core scope and capability boundary of this Skill)

## Core Concepts
(5–15 bullet points, each with a 1–2 sentence explanation)

## Key Trends
(3–10 bullet points on current developments)

## Key Entities
(Authors, institutions, tools/frameworks — sub-bullets or brief table)

## Methodology & Best Practices
(Bullet list of accepted approaches)

## Knowledge Gaps & Limitations
(Honest list of what this Skill does NOT cover well)

## Example Q&A
(3–5 representative question–answer pairs)

## Source References
(List the filenames below verbatim)

---
Q&A PAIRS:
{qa_block}

---
SOURCE FILES:
{sources_block}
"""


def _collect_sources() -> list[str]:
    from pathlib import Path
    processed = Path("data/processed")
    if processed.exists():
        return sorted(f.stem for f in processed.glob("*.txt"))
    return []


def build_skill_md(output_path: str, model_override: str | None) -> None:
    from core.config import get_settings

    s = get_settings()

    # Apply --model override without re-running full settings validation
    if model_override:
        from core.config import override_settings, Settings, BrainSettings
        bs = s.brain
        override_settings(
            Settings(
                brain   = BrainSettings(
                    provider    = bs.provider,
                    model       = model_override,
                    api_key     = bs.api_key,
                    api_base    = bs.api_base,
                    max_tokens  = bs.max_tokens,
                    temperature = bs.temperature,
                ),
                hands   = s.hands,
                session = s.session,
                obs     = s.obs,
            )
        )
        s = get_settings()

    brain    = build_brain(s)
    hands    = build_hands(s)
    fallback = build_fallback_brain(s)
    session  = Session(
        brain          = brain,
        hands          = hands,
        fallback_brain = fallback,
        cfg            = SessionConfig(),
    )

    # ── 1. Query ───────────────────────────────────────────────────────────────
    print("[skill_builder] Querying knowledge base …")
    qa_pairs: list[tuple[str, str]] = []
    for q in GLOBAL_QUESTIONS:
        print(f"  Q: {q[:72]}")
        try:
            answer = session.turn(q)
            qa_pairs.append((q, answer))
        except Exception as exc:
            print(f"  [WARN] Query failed: {exc}")
            qa_pairs.append((q, "(No answer available)"))

    # ── 2. Synthesize ──────────────────────────────────────────────────────────
    print("[skill_builder] Synthesising skill.md via LLM …")
    sources = _collect_sources()
    user_prompt = SYNTHESIS_USER.format(
        qa_block      = "\n\n".join(f"Q: {q}\nA: {a}" for q, a in qa_pairs),
        sources_block = "\n".join(f"- {s}" for s in sources) or "- (none found)",
    )
    synthesis = brain.chat(
        [
            {"role": "system", "content": SYNTHESIS_SYSTEM},
            {"role": "user",   "content": user_prompt},
        ],
        max_tokens=4096,
    ).content

    # ── 3. Write ───────────────────────────────────────────────────────────────
    from pathlib import Path
    from datetime import date

    header = (
        "# Skill: Personal Knowledge RAG\n\n"
        "## Metadata\n"
        f"- **Number of Source Documents**: {len(sources)}\n"
        f"- **Last Updated**: {date.today().isoformat()}\n"
        "- **Applicable Agent Types**: Research Assistant / Technical Consultant\n\n"
    )
    out = Path(output_path)
    out.write_text(header + synthesis, encoding="utf-8")
    print(f"[skill_builder] Wrote {output_path}  ({out.stat().st_size:,} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="skill_builder.py",
        description="Generate skill.md from the RAG knowledge base.",
    )
    parser.add_argument(
        "--output", "-o",
        default="skill.md",
        metavar="FILE",
        help="Output path for the skill document (default: skill.md)",
    )
    parser.add_argument(
        "--model", "-m",
        default=None,
        metavar="MODEL",
        help="Override the LLM model (e.g. gemini-2.5-flash, gpt-oss-20b)",
    )
    args = parser.parse_args()

    build_skill_md(output_path=args.output, model_override=args.model)


if __name__ == "__main__":
    main()
