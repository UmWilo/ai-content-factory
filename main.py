
import json
from pathlib import Path

from agents.writer import generate_story, save_story
from agents.director import create_production_plan
from agents.compliance import audit_story
from agents.quality import evaluate_story


def save_json(data: dict, path: str):
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def main():
    print("=== AI CONTENT FACTORY ===")

    topic = "Uma pessoa descobre um segredo inesperado"

    print("\n[1/4] Gerando história com inteligência artificial...")

    story = generate_story(topic)
    save_story(story, "output/story.json")

    print(f"História gerada: {story['title']}")

    print("\n[2/4] Executando Compliance Agent...")

    report = audit_story(story)
    save_json(report, "output/compliance_report.json")

    print(f"Status: {report['status']}")

    for issue in report["issues"]:
        print(f"[ERRO] {issue}")

    for warning in report["warnings"]:
        print(f"[AVISO] {warning}")

    if not report["approved"]:
        raise SystemExit("Produção bloqueada: roteiro reprovado.")

    print("\n[3/5] Executando Quality Agent...")

    quality_report = evaluate_story(story)

    save_json(quality_report, "output/quality_report.json")

    print(f"Qualidade: {quality_report['score']}/10")
    print(f"Status: {quality_report['status']}")

    for issue in quality_report["issues"]:
        print(f"[AVISO] {issue}")

    if not quality_report["approved"]:
       raise SystemExit("Produção bloqueada: qualidade insuficiente.")

    if report["manual_review_required"]:
        print("\nRevisão humana necessária antes da publicação.")

    print("\n[3/4] Criando plano audiovisual...")

    plan = create_production_plan(story)
    save_json(plan, "output/production_plan.json")

    print(f"Duração estimada: {plan['total_duration_seconds']} segundos")

    print("\n[4/4] Preparando arquivos...")
    print("\nProdução preparada com sucesso!")


if __name__ == "__main__":
    main()
