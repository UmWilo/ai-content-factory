
import json
from pathlib import Path

from llama_cpp import Llama


MODEL_PATH = Path("models/qwen2.5-1.5b-instruct-q4_k_m.gguf")


def build_prompt(topic: str) -> str:
    return f"""
Crie uma história fictícia original para um vídeo curto
de entretenimento em português brasileiro.

TEMA: {topic}

REQUISITOS OBRIGATÓRIOS:
- Comece com um gancho interessante.
- Crie uma narrativa envolvente e coerente.
- Desenvolva um conflito ou mistério.
- Termine com uma conclusão satisfatória.
- Use linguagem natural e fácil de narrar.
- Não copie histórias existentes.
- Não utilize pessoas reais.
- Crie EXATAMENTE 6 cenas.
- Numere as cenas de 1 até 6, sem pular números.
- Cada cena deve possuir uma narração e uma descrição visual.
- Cada cena deve acrescentar algo relevante à história.
- Evite conteúdo que viole diretrizes de plataformas.

IMPORTANTE:
Não produza apenas uma introdução.
Não encerre a história antes da sexta cena.
Não omita nenhum campo do JSON.

Responda exclusivamente em JSON válido, seguindo esta estrutura:

{{
    "title": "Título da história",
    "hook": "Frase inicial",
    "scenes": [
        {{
            "scene": 1,
            "narration": "Texto narrado",
            "visual_description": "Descrição visual"
        }},
        {{
            "scene": 2,
            "narration": "Texto narrado",
            "visual_description": "Descrição visual"
        }},
        {{
            "scene": 3,
            "narration": "Texto narrado",
            "visual_description": "Descrição visual"
        }},
        {{
            "scene": 4,
            "narration": "Texto narrado",
            "visual_description": "Descrição visual"
        }},
        {{
            "scene": 5,
            "narration": "Texto narrado",
            "visual_description": "Descrição visual"
        }},
        {{
            "scene": 6,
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

    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            return False

        if scene.get("scene") != index:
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

    for attempt in range(1, 4):
        print(f"\nGerando história — tentativa {attempt}/3...")

        correction = ""

        if attempt > 1:
            correction = """
CORREÇÃO OBRIGATÓRIA:
A resposta anterior foi rejeitada porque estava incompleta.

Gere novamente a história com EXATAMENTE 6 cenas.
Inclua todas as cenas, numeradas de 1 a 6.
Cada cena precisa conter narration e visual_description.
Não encerre a resposta antes de completar o JSON.
"""

        try:
            response = model.create_chat_completion(
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Você é um roteirista profissional especializado "
                            "em histórias curtas de entretenimento. "
                            "Escreva em português brasileiro. "
                            "Sua resposta deve ser exclusivamente um JSON "
                            "válido e completo, sem texto adicional."
                        )
                    },
                    {
                        "role": "user",
                        "content": build_prompt(topic) + correction
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.7,
                top_p=0.9,
                max_tokens=2500
            )

            content = response["choices"][0]["message"]["content"]

            if not content:
                print("[AVISO] O modelo retornou uma resposta vazia.")
                continue

            story = json.loads(content)

            if validate_story(story):
                print("História gerada e validada com sucesso!")
                return story

            print("[AVISO] Estrutura inválida.")
            print(
                f"Cenas encontradas: "
                f"{len(story.get('scenes', [])) if isinstance(story, dict) and isinstance(story.get('scenes'), list) else 'inválidas'}"
            )

            print(
                json.dumps(
                    story,
                    ensure_ascii=False,
                    indent=4
                )
            )

        except json.JSONDecodeError:
            print("[AVISO] O modelo retornou JSON inválido.")

        except Exception as error:
            print(f"[AVISO] Erro durante a geração: {error}")

    raise ValueError(
        "Não foi possível gerar um roteiro válido após 3 tentativas."
    )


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
