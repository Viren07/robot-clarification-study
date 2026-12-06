"""Probe what a GPT-6 variant will actually accept, before spending on a real run.

Six requests. Run this BEFORE committing to any backbone. The point is to find out,
with our own key and our own call shapes, which of the paper's six methods can run
on a given model at all.

The dependency map this tests:
  intervention planner (ours)  temperature=0, no logprobs        -> test A
  KnowNo / LAP / graded        logprobs + top_logprobs + bias    -> test C, D
  LofreeCP                     n=20 at temperature 1.0           -> test E
  Binary / No Help             plain text                        -> covered by test B

Usage, in Git Bash:
    python src/probe_gpt6.py                      # default gpt-6-luna
    python src/probe_gpt6.py --model gpt-6-sol
    python src/probe_gpt6.py --model gpt-6.2-sol  # expected to fail C/D/E
"""
import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

# The repo keeps the key in .env and make_client() loads it; this script read the raw
# environment instead, so it failed with "OPENAI_API_KEY is not set" even though the key
# was present. Load the same file the rest of the repo does.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

MSG = [{"role": "user", "content": "Reply with exactly one letter: A"}]


def attempt(label, fn):
    """Run one probe. Report the API's own error text rather than interpreting it."""
    try:
        out = fn()
        print(f"  PASS  {label}")
        if out:
            print(f"        {out}")
        return True
    except Exception as e:
        msg = str(e)
        # the useful part of an OpenAI 400 is the message field, not the traceback
        for key in ("message': '", 'message": "'):
            if key in msg:
                msg = msg.split(key, 1)[1].split("'", 1)[0].split('"', 1)[0]
                break
        print(f"  FAIL  {label}")
        print(f"        {msg[:300]}")
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gpt-6-luna")
    ap.add_argument("--effort", default="none",
                    help="reasoning_effort. 'none' is the only setting under which "
                         "Sol and Luna are reported to accept sampling params.")
    a = ap.parse_args()

    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY is not set")
    client = OpenAI()
    m = a.model

    print(f"probing {m}  (reasoning_effort={a.effort})")
    print()

    # A. does the model exist and answer at all, with no extra params
    print("A. bare call, no sampling params")
    ok_bare = attempt(
        "bare",
        lambda: client.chat.completions.create(
            model=m, messages=MSG, max_completion_tokens=4
        ).choices[0].message.content,
    )
    if not ok_bare:
        print("\nmodel is unreachable on this key. Nothing else can be tested.")
        return

    # B. reasoning_effort accepted? our planner and Binary need nothing more than this
    print("\nB. reasoning_effort (needed to unlock sampling params on Sol/Luna)")
    attempt(
        f"effort={a.effort}",
        lambda: client.chat.completions.create(
            model=m, messages=MSG, max_completion_tokens=4, reasoning_effort=a.effort
        ).choices[0].message.content,
    )

    # C. temperature=0 at that effort. THE INTERVENTION PLANNER NEEDS THIS.
    print("\nC. temperature=0  [our method depends on this]")
    attempt(
        "temperature=0",
        lambda: client.chat.completions.create(
            model=m, messages=MSG, max_completion_tokens=4,
            reasoning_effort=a.effort, temperature=0.0
        ).choices[0].message.content,
    )

    # D. logprobs + top_logprobs. KNOWNO, LAP AND GRADED CONFORMAL ALL DIE WITHOUT THIS.
    print("\nD. logprobs + top_logprobs=20  [KnowNo, LAP, graded conformal depend on this]")

    def probe_logprobs():
        r = client.chat.completions.create(
            model=m, messages=MSG, max_completion_tokens=4,
            reasoning_effort=a.effort, logprobs=True, top_logprobs=20,
        )
        lp = r.choices[0].logprobs
        if lp is None or not getattr(lp, "content", None):
            raise RuntimeError("accepted the params but returned logprobs=None")
        n = len(lp.content[0].top_logprobs)
        return f"{n} alternatives at position 0"

    attempt("logprobs", probe_logprobs)

    # E. logit_bias on letter tokens. KnowNo restricts the answer to A-D this way.
    print("\nE. logit_bias on letter tokens  [KnowNo's option restriction]")
    try:
        import tiktoken
        enc = tiktoken.encoding_for_model("gpt-4o-mini")
        ids = [enc.encode(t)[0] for t in ("A", "B", "C", "D", " A", " B", " C", " D")]
        attempt(
            "logit_bias",
            lambda: client.chat.completions.create(
                model=m, messages=MSG, max_completion_tokens=1,
                reasoning_effort=a.effort,
                logit_bias={str(i): 100 for i in set(ids)},
            ).choices[0].message.content,
        )
    except ImportError:
        print("  SKIP  tiktoken unavailable, cannot build letter token ids")

    # F. n=20 samples at temperature 1.0. LOFREECP NEEDS THIS.
    print("\nF. n=20 at temperature 1.0  [LofreeCP depends on this]")

    def probe_samples():
        r = client.chat.completions.create(
            model=m, messages=MSG, max_completion_tokens=4,
            reasoning_effort=a.effort, n=20, temperature=1.0,
        )
        return f"{len(r.choices)} choices returned"

    attempt("n=20", probe_samples)

    # G. how high does temperature go? KnowNo's released value is 5.0.
    print("\nG. temperature ceiling  [KnowNo's released value is 5.0]")
    for t in (2.0, 5.0):
        attempt(
            f"temperature={t}",
            lambda t=t: client.chat.completions.create(
                model=m, messages=MSG, max_completion_tokens=4,
                reasoning_effort=a.effort, temperature=t,
            ).choices[0].message.content,
        )

    print()
    print("Read it this way:")
    print("  C fails            -> our planner cannot run; stop here.")
    print("  D or E fails       -> KnowNo, LAP and graded conformal cannot run on this")
    print("                        model. A head-to-head against the literature is")
    print("                        impossible; pick a different variant.")
    print("  F fails            -> LofreeCP cannot run.")
    print("  G fails at 5.0     -> expected. Note the deviation in the paper; our data")
    print("                        shows T=5 was inert anyway (top-option p median 1.0000).")


if __name__ == "__main__":
    main()
