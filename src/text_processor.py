"""Basic text cleanup, tokenization, and skill recognition."""

import re


# Add or edit aliases here to improve recognition for your industry.
SKILL_ALIASES = {
    "Agile": ("agile",),
    "AWS": ("aws", "amazon web services"),
    "Azure": ("azure", "microsoft azure"),
    "Business analysis": ("business analysis", "business analyst"),
    "C": ("c language",),
    "C#": ("c#", "c sharp"),
    "C++": ("c++", "cpp"),
    "Communication": ("communication", "verbal communication", "written communication"),
    "Customer service": ("customer service", "customer support"),
    "Data analysis": ("data analysis", "data analytics"),
    "Data visualization": ("data visualization", "data viz"),
    "Docker": ("docker",),
    "Excel": ("excel", "microsoft excel"),
    "Financial modeling": ("financial modeling", "financial modelling"),
    "Git": ("git", "version control"),
    "Generative AI": ("generative ai", "gen ai"),
    "Google Cloud": ("google cloud", "google cloud platform", "gcp"),
    "GraphQL": ("graphql",),
    "HTML": ("html",),
    "Java": ("java",),
    "JavaScript": ("javascript", "js"),
    "Kubernetes": ("kubernetes", "k8s"),
    "Leadership": ("leadership", "team leadership"),
    "Linux": ("linux",),
    "Machine learning": ("machine learning", "ml"),
    "Marketing": ("marketing", "digital marketing"),
    "Microsoft Power BI": ("power bi", "microsoft power bi"),
    "Natural language processing": ("natural language processing", "nlp"),
    "Node.js": ("node.js", "nodejs"),
    "NumPy": ("numpy",),
    "OpenAI": ("openai",),
    "Pandas": ("pandas",),
    "PowerPoint": ("powerpoint", "microsoft powerpoint"),
    "Problem solving": ("problem solving", "problem-solving"),
    "Project management": ("project management", "project manager"),
    "Python": ("python",),
    "PyTorch": ("pytorch", "torch"),
    "React": ("react", "react.js", "reactjs"),
    "REST APIs": ("rest api", "rest apis", "restful api", "restful apis"),
    "Sales": ("sales",),
    "Scikit-learn": ("scikit-learn", "sklearn"),
    "Scrum": ("scrum",),
    "SEO": ("seo", "search engine optimization"),
    "SQL": ("sql", "structured query language"),
    "Statistics": ("statistics", "statistical analysis"),
    "Tableau": ("tableau",),
    "TensorFlow": ("tensorflow",),
    "TypeScript": ("typescript", "ts"),
    "CSS": ("css",),
    "LLMs": ("llm", "llms", "large language model", "large language models"),
}


def normalize_text(text: str) -> str:
    """Remove unusual whitespace and control characters while keeping words."""
    text = text.replace("\x00", " ")
    return re.sub(r"\s+", " ", text).strip()


def tokenize_text(text: str) -> list[str]:
    """Split text into simple lowercase word and technology tokens."""
    normalized = normalize_text(text).lower()
    return re.findall(r"[a-z0-9+#.]+", normalized)


def extract_skills(text: str) -> list[str]:
    """Find known skills in text and return canonical names without duplicates."""
    normalized = normalize_text(text).lower()
    found_skills = []

    for skill_name, aliases in SKILL_ALIASES.items():
        for alias in aliases:
            pattern = rf"(?<![a-z0-9]){re.escape(alias.lower())}(?![a-z0-9])"
            if re.search(pattern, normalized):
                found_skills.append(skill_name.strip())
                break

    return sorted(found_skills, key=str.casefold)
