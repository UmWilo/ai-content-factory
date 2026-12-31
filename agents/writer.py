import json
from pathlib import Path

from llama_cpp import Llama


MODEL_PATH = Path("models/Qwen3-4B-Q4_K_M.gguf")


def build_prompt(topic: str) -> str:
    return f"""
Crie uma história fictícia original para um vídeo curto
de entretenimento em português brasileiro.

TEMA: {topic}

REQUISITOS OBRIGATÓRIOS:
- Comece com um gancho interessante e específico.
- Crie uma narrativa envolvente, coerente e fácil de acompanhar.
- Desenvolva um conflito ou mistério com causa e consequência.
- Faça cada cena avançar a história.
- Termine com uma conclusão satisfatória que resolva o conflito.
- Use linguagem natural, adequada para narração em voz alta.
- Não copie histórias existentes.
- Não utilize pessoas reais.
- Crie EXATAMENTE 6 cenas, numeradas de 1 a 6.
- Cada cena deve possuir narração e descrição visual.
- Mantenha personagens, objetos e acontecimentos consistentes.
- Evite repetições e acontecimentos sem explicação.
- Evite conteúdo que viole diretrizes de plataformas.

ESTRUTURA:
1. Apresente o gancho e a situação inicial.
2. Introduza o acontecimento que inicia o conflito.
3. Desenvolva o mistério ou problema.
4. Acrescente uma descoberta ou complicação relevante.
5. Conduza a história à resolução.
6. Entregue a resolução e prepare a conclusão.

Responda exclusivamente em JSON válido, sem Markdown ou texto adicional,
seguindo esta estrutura:

{{
    "title": "Título da história",
    "hook": "Frase inicial que desperta curiosidade",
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
        value = story.get(field)
        if not isinstance(value, str) or not value.strip():
            return False

    scenes = story.get("scenes")

    if not isinstance(scenes, list) or len(scenes) != 6:
        return False

    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            return False

        if scene.get("scene") != index:
            return False

        for field in ["narration", "visual_description"]:
            value = scene.get(field)
            if not isinstance(value, str) or not value.strip():
                return False

    return True


def load_model() -> Llama:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Modelo não encontrado: {MODEL_PATH}"
        )

    print("Carregando Qwen3-4B...")

    return Llama(
        model_path=str(MODEL_PATH),
        n_ctx=8192,
        n_threads=4,
        n_gpu_layers=0,
        verbose=False
    )


def generate_story(topic: str) -> dict:
    model = load_model()

    for attempt in range(1, 4):
        print(f"\nGerando história — tentativa {attempt}/3...")

        correction = ""
        if attempt > 1:
            correction = """
A resposta anterior estava incompleta ou inválida.
Gere novamente e confira antes de responder:
- JSON válido;
- exatamente 6 cenas;
- cenas numeradas de 1 a 6;
- narration e visual_description preenchidos em todas as cenas;
- title, hook e ending preenchidos.
Responda somente com o JSON completo.
"""

        try:
            response = model.create_chat_completion(
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Você é um roteirista profissional de histórias "
                            "curtas. Escreva em português brasileiro. "
                            "Produza histórias originais, coerentes e "
                            "específicas. Responda somente com JSON válido."
                        )
                    },
                    {
                        "role": "user",
                        "content": build_prompt(topic) + correction
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.75,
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

            scene_count = (
                len(story.get("scenes", []))
                if isinstance(story, dict)
                and isinstance(story.get("scenes"), list)
                else "inválido"
            )
            print(
                f"[AVISO] Estrutura inválida. "
                f"Quantidade de cenas: {scene_count}"
            )
            print(json.dumps(story, ensure_ascii=False, indent=4))

        except json.JSONDecodeError:
            print("[AVISO] O modelo retornou JSON inválido.")
        except Exception as error:
            print(f"[AVISO] Erro durante a geração: {error}")

    raise ValueError(
        "O Qwen3-4B não conseguiu gerar um roteiro válido após 3 tentativas."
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
