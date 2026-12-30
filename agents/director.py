
def create_production_plan(story: dict) -> dict:
    """
    Transforma um roteiro validado em um plano de produção.
    """

    if not story.get("scenes"):
        raise ValueError("O roteiro não possui cenas.")

    production_plan = {
        "title": story["title"],
        "hook": story["hook"],
        "scenes": [],
        "ending": story["ending"]
    }

    for scene in story["scenes"]:
        narration = scene["narration"]

        # Estimativa aproximada considerando 150 palavras por minuto.
        word_count = len(narration.split())
        duration = max(3, round(word_count / 2.5))

        production_plan["scenes"].append({
            "scene_number": scene["scene"],
            "narration": narration,
            "visual_description": scene["visual_description"],
            "estimated_duration_seconds": duration,
            "transition": "cut"
        })

    production_plan["total_duration_seconds"] = sum(
        scene["estimated_duration_seconds"]
        for scene in production_plan["scenes"]
    )

    return production_plan
