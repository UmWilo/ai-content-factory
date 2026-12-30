
import re


def audit_story(story: dict) -> dict:
    """
    Realiza verificações preliminares de qualidade
    e conformidade do roteiro.
    """

    issues = []
    warnings = []

    title = story.get("title", "")
    hook = story.get("hook", "")
    scenes = story.get("scenes", [])
    ending = story.get("ending", "")

    # Verificações estruturais
    if not title.strip():
        issues.append("Título ausente.")

    if not hook.strip():
        issues.append("Gancho inicial ausente.")

    if not scenes:
        issues.append("História sem cenas.")

    if not ending.strip():
        issues.append("Conclusão ausente.")

    # Verificação de conteúdo e originalidade
    full_text = " ".join([
        title,
        hook,
        ending,
        *[
            scene.get("narration", "")
            for scene in scenes
        ]
    ]).lower()

    if len(full_text.split()) < 50:
        warnings.append("Roteiro possivelmente curto demais.")

    # Detecta marcadores de conteúdo que precisam de revisão.
    risk_terms = [
        "ódio",
        "discriminação",
        "ameaça",
        "violência explícita",
        "conteúdo sexual"
    ]

    for term in risk_terms:
        if term in full_text:
            warnings.append(
                f"Revisão humana necessária: termo sensível '{term}'."
            )

    # Detecta repetição excessiva de frases idênticas.
    narrations = [
        scene.get("narration", "").strip().lower()
        for scene in scenes
    ]

    if len(narrations) != len(set(narrations)):
        warnings.append("Existem narrações repetidas.")

    approved = len(issues) == 0

    return {
        "approved": approved,
        "status": "approved" if approved else "rejected",
        "issues": issues,
        "warnings": warnings,
        "manual_review_required": bool(warnings)
    }
