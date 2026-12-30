"""Create resume-improvement suggestions with an optional OpenAI model."""

import os


def _local_suggestions(analysis: dict) -> str:
    """Build useful suggestions without sending text to an external service."""
    suggestions = [
        "**Tailor the summary:** Use a short opening statement that reflects the role's priorities and your real experience.",
        "**Show evidence:** For relevant skills, add a specific project, responsibility, or outcome instead of listing keywords alone.",
        "**Use measurable results:** Where accurate, quantify outcomes with numbers such as time saved, users supported, or revenue influenced.",
        "**Keep it easy to scan:** Put the most relevant experience near the top and use concise bullet points.",
    ]

    if analysis["matching_skills"]:
        matching = ", ".join(analysis["matching_skills"])
        suggestions.append(
            f"**Emphasize relevant strengths:** Your resume already mentions {matching}. Make those examples easy to find."
        )

    if analysis["missing_skills"]:
        missing = ", ".join(analysis["missing_skills"])
        suggestions.append(
            f"**Review potential gaps:** The job description mentions {missing}, which were not detected in the resume. "
            "If you genuinely have this experience, add a truthful example; otherwise, do not claim the skill."
        )

    return "\n\n".join(f"{index}. {item}" for index, item in enumerate(suggestions, start=1))


def generate_suggestions(
    resume_text: str,
    job_description: str,
    analysis: dict,
) -> str:
    """Generate tailored suggestions when configured, otherwise use local guidance."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return _local_suggestions(analysis)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0.3,
            max_tokens=500,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a careful resume coach. Give 4 to 6 concise, practical suggestions "
                        "based only on the provided resume and job description. Never invent skills, "
                        "experience, employers, or results. Tell the user to include a missing skill "
                        "only if they genuinely have that experience. Format the response as Markdown bullets."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Resume text (may be incomplete):\n{resume_text[:14000]}\n\n"
                        f"Job description:\n{job_description[:9000]}\n\n"
                        f"Detected comparison:\n{analysis}"
                    ),
                },
            ],
        )
        suggestions = response.choices[0].message.content
        if suggestions and suggestions.strip():
            return suggestions.strip()
    except Exception:
        return (
            _local_suggestions(analysis)
            + "\n\n> AI suggestions were unavailable, so built-in guidance is shown instead."
        )

    return _local_suggestions(analysis)
