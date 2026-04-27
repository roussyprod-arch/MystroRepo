from typing import Dict
import re
import textwrap


def _token_overlap(a: str, b: str) -> int:
    if not a or not b:
        return 0
    a_words = set(re.findall(r"\w+", a.lower()))
    b_words = set(re.findall(r"\w+", b.lower()))
    return len(a_words & b_words)


def synthesize_responses(responses: Dict[str, str], weights: dict | None = None) -> str:
    # Basic consensus-based synthesis:
    # - compute a simple overlap score with other responses for each agent
    # - pick the response with the highest aggregate overlap as the main synthesis
    if not responses:
        return "No responses from agents."

    names = list(responses.keys())
    scores: Dict[str, int] = {n: 0 for n in names}
    for i, ni in enumerate(names):
        for j, nj in enumerate(names):
            if i >= j:
                continue
            score = _token_overlap(responses[ni], responses[nj])
            scores[ni] += score
            scores[nj] += score

    # Pick the highest-scoring response as primary synthesis
    # If weights provided, apply them to the score for best agent
    if weights is None:
        weights = {}
    best = max(scores.items(), key=lambda kv: kv[1] * weights.get(kv[0], 1.0))[0]
    # Build a compact synthesis with a primary line and a few bullet summaries
    synthesis_header = f"[synthesis: primary={best}] {responses[best]}"
    # Prepare a few concise summaries of the other agents
    others = [(n, responses[n], scores[n]) for n in names if n != best]
    others.sort(key=lambda t: t[2], reverse=True)
    bullets = []
    for name, text, _ in others[:3]:
        short = textwrap.shorten(text, width=180, placeholder="...")
        bullets.append(f"- [{name}] {short}")
    if bullets:
        return synthesis_header + "\n" + "\n".join(bullets)
    return synthesis_header
