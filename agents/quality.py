import json
from pathlib import Path

from llama_cpp import Llama


MODEL_PATH = Path("models/Qwen3-4B-Q4_K_M.gguf")

REQUIRED_SCORES = [
    "coherence",
    "progression",
    "character_consistency",
    "originality",
    "hook",
    "ending"
]


def evaluate_story(story: dict) -> dict:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Modelo não encontrado: {MODEL_PATH}"
        )

    print("Carregando avaliador narrativo Qwen3-4B...")

    model = Llama(
        model_path=str(MODEL_PATH),
        n_ctx=8192,
        n_threads=4,
        n_gpu_layers=0,
        verbose=False
    )

    prompt = f"""
Avalie criticamente a história fictícia abaixo, destinada a um vídeo
curto de entretenimento em português brasileiro.

HISTÓRIA:
{json.dumps(story, ensure_ascii=False, indent=2)}

Dê uma nota de 0 a 10 para cada critério:

1. coherence:
A sequência de acontecimentos faz sentido? Existem contradições?

2. progression:
Cada cena acrescenta informação ou faz a história avançar?

3. character_consistency:
As ações e características dos personagens permanecem coerentes?

4. originality:
A premissa e o desenvolvimento evitam clichês e apresentam elementos próprios?

5. hook:
O começo desperta curiosidade e incentiva a continuar assistindo?

6. ending:
O final resolve o conflito e oferece uma conclusão satisfatória?

REGRAS DE AVALIAÇÃO:
- Use toda a escala de 0 a 10 de maneira criteriosa.
- Nota 0 significa que o critério está ausente ou é impossível de avaliar.
- Não atribua nota 0 apenas porque a história tem problemas.
- Notas baixas precisam corresponder a falhas concretas presentes no texto.
- Não invente personagens, acontecimentos ou contradições.
- Diferencie ausência de contradição de ausência de tensão narrativa.
- Aponte problemas com exemplos específicos da história.
- Registre também os pontos fortes reais.
- Avalie a história inteira, não apenas frases isoladas.
- Não aprove automaticamente uma história só porque ela possui seis cenas.

Responda exclusivamente com JSON válido, sem Markdown:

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
        "Problema específico acompanhado de justificativa"
    ],
    "strengths": [
        "Ponto forte específico da história"
    ],
    "summary": "Síntese fundamentada da avaliação"
}}
"""

    print("Analisando qualidade narrativa...")

    response = model.create_chat_completion(
        messages=[
            {
                "role": "system",
                "content": (
                    "Você é um editor profissional especializado em roteiros. "
                    "Seja criterioso, imparcial e fundamentado no texto. "
                    "Não invente problemas. Responda somente com JSON válido."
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
        max_tokens=1600
    )

    content = response["choices"][0]["message"]["content"]
    if not content:
        raise ValueError("O avaliador retornou uma resposta vazia.")

    try:
        result = json.loads(content)
    except json.JSONDecodeError as error:
        raise ValueError(
            "O avaliador retornou JSON inválido."
        ) from error

    scores = result.get("scores")
    if not isinstance(scores, dict):
        raise ValueError("O avaliador não retornou notas válidas.")

    validated_scores = {}
    for criterion in REQUIRED_SCORES:
        value = scores.get(criterion)

        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not 0 <= value <= 10
        ):
            raise ValueError(
                f"Nota inválida no critério: {criterion}"
            )

        validated_scores[criterion] = float(value)

    if all(value == 0 for value in validated_scores.values()):
        raise ValueError(
            "Avaliação inválida: o modelo atribuiu zero a todos os critérios."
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
        sum(validated_scores.values()) / len(REQUIRED_SCORES),
        1
    )

    approved = (
        average_score >= 7
        and all(validated_scores[key] >= 5 for key in REQUIRED_SCORES)
    )

    return {
        "approved": approved,
        "score": average_score,
        "scores": validated_scores,
        "issues": issues,
        "strengths": strengths,
        "summary": summary,
        "status": "approved" if approved else "rejected",
        "evaluation_type": "qwen3_4b_narrative_analysis"
    }
