
import json
from pathlib import Path

from llama_cpp import Llama


MODEL_PATH = Path("models/qwen2.5-1.5b-instruct-q4_k_m.gguf")


def build_prompt(topic: str) -> str:
    return f"""
Crie uma história fictícia original para um vídeo curto
de entretenimento em português brasileiro.

TEMA: {topic}

REQUISITOS:
- Comece com um gancho muito interessante.
- Crie uma narrativa envolvente e coerente.
- Desenvolva um conflito ou mistério.
- Termine com uma conclusão satisfatória.
- Use linguagem natural e fácil de narrar.
- Não copie histórias existentes.
- Não utilize pessoas reais.
- Crie entre 4 e 6 cenas.
- Cada cena deve ter uma narração e uma descrição visual.
- Evite conteúdo que viole diretrizes de plataformas.

Responda exclusivamente em JSON, seguindo esta estrutura:

{{
    "title": "Título da história",
    "hook": "Frase inicial",
    "scenes": [
        {{
            "scene": 1,
            "narration": "Texto narrado",
            "visual_description": "Descrição visual"
        }}
    ],
    "ending": "Conclusão da história"
}}
"""


def validate_story(story: dict) -> bool:
    if not isinstance(story, dict):
        return False

    for field in ["title", "hook", "ending"]:
        if not isinstance(story.get(field), str):
            return False
        if not story[field].strip():
            return False

    scenes = story.get("scenes")

    if not isinstance(scenes, list) or not 4 <= len(scenes) <= 6:
        return False

    for scene in scenes:
        if not isinstance(scene, dict):
            return False

        if not isinstance(scene.get("scene"), int):
            return False

        for field in ["narration", "visual_description"]:
            if not isinstance(scene.get(field), str):
                return False
            if not scene[field].strip():
                return False

    return True


def generate_story(topic: str) -> dict:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Modelo não encontrado: {MODEL_PATH}"
        )

    print("Carregando modelo de inteligência artificial...")

    model = Llama(
        model_path=str(MODEL_PATH),
        n_ctx=4096,
        n_threads=4,
        n_gpu_layers=0,
        verbose=False
    )

    print("Modelo carregado. Gerando história...")

    response = model.create_chat_completion(
        messages=[
            {
                "role": "system",
                "content": (
                    "Você é um roteirista profissional de histórias "
                    "curtas. Responda sempre em português brasileiro "
                    "e produza exclusivamente JSON válido."
                )
            },
            {
                "role": "user",
                "content": build_prompt(topic)
            }
        ],
        response_format={"type": "json_object"},
        temperature=0.8,
        top_p=0.9,
        max_tokens=1200
    )

    content = response["choices"][0]["message"]["content"]

    if not content:
        raise ValueError("O modelo retornou uma resposta vazia.")

    story = json.loads(content)

    if not validate_story(story):
        print("\n[DEBUG] O modelo gerou uma estrutura inválida:")
        print(json.dumps(story, ensure_ascii=False, indent=4))
        raise ValueError("O modelo gerou um roteiro inválido.")

    return story


def save_story(story: dict, output_path: str):
    if not validate_story(story):
        raise ValueError("Não é possível salvar um roteiro inválido.")

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(story, file, ensure_ascii=False, indent=4)


if __name__ == "__main__":
    story = generate_story(
        "Uma pessoa descobre um segredo inesperado"
    )

    save_story(story, "output/story.json")

    print(f"História criada: {story['title']}")
