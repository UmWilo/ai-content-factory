
import re


def evaluate_story(story: dict) -> dict:
    scores = {}
    issues = []

    title = story.get("title", "").strip()
    hook = story.get("hook", "").strip()
    ending = story.get("ending", "").strip()
    scenes = story.get("scenes", [])

    narrations = [
        scene.get("narration", "").strip()
        for scene in scenes
        if isinstance(scene, dict)
    ]

    full_text = " ".join([title, hook, *narrations, ending])
    words = re.findall(r"\b\w+\b", full_text.lower())

    # 1. Estrutura narrativa
    scores["structure"] = 10 if (
        title and hook and ending and len(scenes) >= 4
    ) else 0

    # 2. Desenvolvimento
    scores["development"] = min(10, len(scenes) * 2)

    # 3. Variedade narrativa
    unique_scenes = len(set(n.lower() for n in narrations))
    scores["variety"] = round(
        unique_scenes / max(1, len(narrations)) * 10, 1
    )

    # 4. Clareza
    average_words = len(words) / max(1, len(scenes))
    scores["clarity"] = 10 if average_words >= 8 else 5

    # 5. Coerência básica
    scores["coherence"] = 10 if (
        len(narrations) == len(scenes)
        and all(narrations)
    ) else 0

    average_score = round(sum(scores.values()) / len(scores), 1)

    if scores["structure"] < 10:
        issues.append("Estrutura narrativa incompleta.")

    if scores["variety"] < 8:
        issues.append("Existem cenas muito repetitivas.")

    if scores["coherence"] < 10:
        issues.append("Problemas estruturais nas narrações.")

    approved = average_score >= 7 and not issues

    return {
        "approved": approved,
        "score": average_score,
        "scores": scores,
        "issues": issues,
        "status": "approved" if approved else "rejected"
    }
