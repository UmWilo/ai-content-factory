
import json

from agents.writer import build_prompt, validate_story, save_story
from agents.director import create_production_plan


def main():
    print("=== AI CONTENT FACTORY ===")

    # Tema de demonstração
    topic = "Uma pessoa descobre um segredo inesperado"

    # Etapa 1: preparar o roteiro
    print("\n[1/3] Preparando roteiro...")

    prompt = build_prompt(topic)

    print("Prompt preparado com sucesso.")

    # Temporariamente usamos uma história de teste.
    # Posteriormente, o modelo de IA preencherá essa estrutura.
    story = {
        "title": "O segredo inesperado",
        "hook": "Ele encontrou algo que mudou tudo.",
        "scenes": [
            {
                "scene": 1,
                "narration": "Lucas encontrou uma caixa antiga no sótão.",
                "visual_description": "Um jovem encontra uma caixa em um sótão."
            },
            {
                "scene": 2,
                "narration": "Dentro dela havia uma fotografia misteriosa.",
                "visual_description": "Close em uma fotografia antiga."
            },
            {
                "scene": 3,
                "narration": "A fotografia revelava um segredo da família.",
                "visual_description": "O jovem observa a fotografia surpreso."
            }
        ],
        "ending": "Lucas decidiu investigar o passado da família."
    }

    # Etapa 2: validar roteiro
    print("\n[2/3] Validando roteiro...")

    if not validate_story(story):
        raise ValueError("O roteiro não passou na validação.")

    save_story(story, "output/story.json")

    # Etapa 3: criar plano audiovisual
    print("\n[3/3] Criando plano de produção...")

    plan = create_production_plan(story)

    with open("output/production_plan.json", "w", encoding="utf-8") as file:
        json.dump(plan, file, ensure_ascii=False, indent=4)

    print("\nProdução preparada com sucesso!")
    print(f"Duração estimada: {plan['total_duration_seconds']} segundos")


if __name__ == "__main__":
    main()
