
import json

from agents.writer import build_prompt, validate_story, save_story
from agents.director import create_production_plan
from agents.compliance import audit_story


def save_json(data: dict, path: str):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def main():
    print("=== AI CONTENT FACTORY ===")

    topic = "Uma pessoa descobre um segredo inesperado"

    print("\n[1/4] Preparando roteiro...")

    prompt = build_prompt(topic)
    print("Prompt preparado.")

    # História temporária para testar o sistema.
    story = {
        "title": "O segredo inesperado",
        "hook": "Lucas encontrou algo que mudaria sua vida.",
        "scenes": [
            {
                "scene": 1,
                "narration": "Lucas encontrou uma caixa antiga no sótão de sua casa.",
                "visual_description": "Um jovem encontra uma caixa antiga em um sótão."
            },
            {
                "scene": 2,
                "narration": "Dentro dela havia fotografias e cartas de muitos anos atrás.",
                "visual_description": "Fotografias e cartas antigas espalhadas sobre uma mesa."
            },
            {
                "scene": 3,
                "narration": "Uma das cartas revelava um segredo desconhecido pela família.",
                "visual_description": "O jovem lê uma carta antiga com expressão de surpresa."
            }
        ],
        "ending": "Lucas decidiu investigar aquela descoberta e conhecer melhor o passado de sua família."
    }

    print("\n[2/4] Validando roteiro...")

    if not validate_story(story):
        raise ValueError("O roteiro possui estrutura inválida.")

    save_story(story, "output/story.json")

    print("\n[3/4] Executando Compliance Agent...")

    report = audit_story(story)

    save_json(report, "output/compliance_report.json")

    print(f"Status: {report['status']}")

    for issue in report["issues"]:
        print(f"[ERRO] {issue}")

    for warning in report["warnings"]:
        print(f"[AVISO] {warning}")

    if not report["approved"]:
        print("\nProdução bloqueada: roteiro reprovado.")
        return

    if report["manual_review_required"]:
        print("\nATENÇÃO: revisão humana necessária antes da publicação.")

    print("\n[4/4] Criando plano audiovisual...")

    plan = create_production_plan(story)

    save_json(plan, "output/production_plan.json")

    print("\nProdução preparada com sucesso!")
    print(
        f"Duração estimada: "
        f"{plan['total_duration_seconds']} segundos"
    )


if __name__ == "__main__":
    main()
