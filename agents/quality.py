
import json
from pathlib import Path

from llama_cpp import Llama


MODEL_PATH = Path("models/qwen2.5-1.5b-instruct-q4_k_m.gguf")


def evaluate_story(story: dict) -> dict:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Modelo não encontrado: {MODEL_PATH}"
        )

    print("Carregando avaliador narrativo...")

    model = Llama(
        model_path=str(MODEL_PATH),
        n_ctx=4096,
        n_threads=4,
        n_gpu_layers=0,
        verbose=False
    )

    prompt = f"""
Analise criticamente a seguinte história fictícia,
destinada a um vídeo curto de entretenimento.

HISTÓRIA:
{json.dumps(story, ensure_ascii=False, indent=2)}

Avalie os seis critérios abaixo com notas de 0 a 10:

1. coherence:
As cenas fazem sentido em conjunto? Existem contradições?

2. progression:
Cada cena acrescenta informações ou acontecimentos relevantes?
A história realmente evolui?

3. character_consistency:
Os personagens mantêm características e comportamentos coerentes?

4. originality:
A premissa e o desenvolvimento apresentam criatividade?
Evite premiar histórias genéricas.

5. hook:
O início desperta curiosidade e cria vontade de continuar assistindo?

6. ending:
O final resolve o conflito e entrega uma conclusão satisfatória?
Evite finais que apenas repetem informações anteriores.

REGRAS:
- Seja rigoroso e não distribua notas altas facilmente.
- Não confunda estrutura válida com qualidade narrativa.
- Identifique repetições desnecessárias.
- Identifique acontecimentos sem explicação.
- Identifique contradições entre cenas.
- Não invente problemas que não estejam presentes.
- Justifique os problemas encontrados com exemplos da história.
- Considere a história inteira, não apenas cenas isoladas.

Responda exclusivamente com JSON válido:

{{
    "scores": {{
        "coherence": 0,
        "progression": 0,
        "character_consistency": 0,
        "originality": 0,
        "hook": 0,
        "ending": 0
    }},
    "issues": [
        "Descrição objetiva do problema"
    ],
    "strengths": [
        "Ponto positivo identificado"
    ],
    "summary": "Avaliação geral da história"
}}
"""

    print("Analisando qualidade narrativa...")

    response = model.create_chat_completion(
        messages=[
            {
                "role": "system",
                "content": (
                    "Você é um editor profissional especializado "
                    "em roteiros de entretenimento. Seja rigoroso, "
                    "imparcial e fundamentado. Responda somente JSON."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
        top_p=0.9,
        max_tokens=1200
    )

    content = response["choices"][0]["message"]["content"]

    if not content:
        raise ValueError("O avaliador retornou uma resposta vazia.")

    result = json.loads(content)

    scores = result.get("scores")

    required_scores = [
        "coherence",
        "progression",
        "character_consistency",
        "originality",
        "hook",
        "ending"
    ]

    if not isinstance(scores, dict):
        raise ValueError("O avaliador não retornou notas válidas.")

    for criterion in required_scores:
        value = scores.get(criterion)

        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not 0 <= value <= 10
        ):
            raise ValueError(
                f"Nota inválida no critério: {criterion}"
            )

    issues = result.get("issues")
    strengths = result.get("strengths")
    summary = result.get("summary")

    if (
        not isinstance(issues, list)
        or not all(isinstance(item, str) for item in issues)
    ):
        raise ValueError("Lista de problemas inválida.")

    if (
        not isinstance(strengths, list)
        or not all(isinstance(item, str) for item in strengths)
    ):
        raise ValueError("Lista de pontos positivos inválida.")

    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("Resumo da avaliação inválido.")

    average_score = round(
        sum(scores.values()) / len(required_scores),
        1
    )

    approved = (
        average_score >= 7
        and all(scores[key] >= 5 for key in required_scores)
    )

    return {
        "approved": approved,
        "score": average_score,
        "scores": scores,
        "issues": issues,
        "strengths": strengths,
        "summary": summary,
        "status": "approved" if approved else "rejected",
        "evaluation_type": "ai_narrative_analysis"
    }
