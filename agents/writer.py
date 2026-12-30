
import json
from pathlib import Path


def build_prompt(topic: str) -> str:
    """
    Cria as instruções que serão enviadas ao modelo de IA.
    """

    return f"""
Você é um roteirista especializado em histórias fictícias
para vídeos curtos de entretenimento em português brasileiro.

Crie uma história original com base no tema:

{topic}

Requisitos:
- A história deve prender a atenção desde o início.
- Deve ter desenvolvimento e conclusão.
- A narração deve soar natural.
- Evite diálogos longos.
- Não utilize pessoas reais como personagens.
- Não copie histórias existentes.
- Divida a história em cenas curtas.

Responda exclusivamente em JSON, seguindo esta estrutura:

{{
    "title": "Título da história",
    "hook": "Frase inicial para prender a atenção",
    "scenes": [
        {{
            "scene": 1,
            "narration": "Texto narrado",
            "visual_description": "Descrição visual da cena"
        }}
    ],
    "ending": "Conclusão da história"
}}
"""


def validate_story(story: dict) -> bool:
    """
    Verifica se o roteiro possui os campos essenciais.
    """

    required_fields = ["title", "hook", "scenes", "ending"]

    for field in required_fields:
        if field not in story:
            return False

    if not isinstance(story["scenes"], list):
        return False

    if len(story["scenes"]) == 0:
        return False

    for scene in story["scenes"]:
        if not all(
            field in scene
            for field in ["scene", "narration", "visual_description"]
        ):
            return False

    return True


def save_story(story: dict, output_path: str):
    """
    Salva o roteiro aprovado em formato JSON.
    """

    if not validate_story(story):
        raise ValueError("Estrutura do roteiro inválida.")

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(story, file, ensure_ascii=False, indent=4)


if __name__ == "__main__":
    prompt = build_prompt("Uma pessoa descobre um segredo inesperado")

    print("Prompt preparado:")
    print(prompt)
