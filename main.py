import os
import textwrap
from groq import Groq
import re

SAMPLES_DIR = "./samples"
MODEL = "qwen/qwen3-32b"

from dotenv import load_dotenv
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


# ---------------------------
# 1. Load corpus
# ---------------------------
def load_samples():
    texts = []
    for fn in os.listdir(SAMPLES_DIR):
        if fn.endswith(".txt"):
            with open(os.path.join(SAMPLES_DIR, fn), "r", encoding="utf-8") as f:
                texts.append(f.read())
    if not texts:
        raise RuntimeError("No .txt files found in /samples")
    return texts


# ---------------------------
# 2. Extract explicit style rules
# ---------------------------
def extract_style_rules(corpus):
    prompt = f"""
You are analyzing a writing corpus to extract STYLE, not content.

From the corpus below, derive STRICT, ACTIONABLE style rules.
Do not summarize topics. Do not explain.

Return output EXACTLY in this format:

STYLE_RULES:
- rule
- rule
- rule

CORPUS:
{corpus[:12000]}
"""

    return call_llm(prompt)


# ---------------------------
# 3. Build style anchors
# ---------------------------
def extract_style_anchors(corpus):
    prompt = f"""
From the corpus below, extract 20–30 short style anchors.
Each anchor must be 80–200 words and demonstrate a clear rhetorical function.

Label each anchor with ONE tag from:
[HOOK], [ASSERTION], [ANALOGY], [TECHNICAL], [TRANSITION], [CONCLUSION], [DRY_HUMOR]

Return format:

[TYPE]
<text>

CORPUS:
{corpus[:12000]}
"""
    return call_llm(prompt)


# ---------------------------
# 4. Generate article
# ---------------------------
def generate_article(topic, word_count, style_rules, anchors):
    paragraphs = max(6, word_count // 120)

    prompt = f"""
You will write an article with the following constraints.

TOPIC:
{topic}

TARGET WORD COUNT:
{word_count} words (+/- 5%)

STRUCTURE:
- {paragraphs} paragraphs
- Each paragraph: 3–5 sentences
- One core assertion per paragraph
- No filler

STYLE RULES (MANDATORY):
{style_rules}

STYLE ANCHORS (IMITATE RHYTHM, NOT CONTENT):
{anchors}

HARD CONSTRAINTS:
- No motivational language
- No meta commentary
- No emojis
- No em dashes
- High claim density
- Precise, assertive tone

Begin writing immediately.
"""

    return call_llm(prompt)


# ---------------------------
# LLM call wrapper
# ---------------------------
def call_llm(prompt):
    completion = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.6,
        top_p=0.95,
        max_completion_tokens=4096,
        reasoning_effort="default",
        stream=False,
    )

    response_content = completion.choices[0].message.content.strip()

    # find and strip everying in <think></think>
    response_content = re.sub(r'<think>.*?</think>', '', response_content, flags=re.DOTALL)

    return response_content


# ---------------------------
# Main
# ---------------------------
def main(topic, word_count):
    corpus = "\n\n".join(load_samples())

    print(f"Generating style rules...")
    style_rules = extract_style_rules(corpus)
    print(f"Style rules generated.")

    print(f"Generating style anchors...")
    anchors = extract_style_anchors(corpus)
    print(f"Style anchors generated.")

    print(f"Generating article...")
    article = generate_article(
        topic=topic,
        word_count=word_count,
        style_rules=style_rules,
        anchors=anchors,
    )

    print("\n" + "=" * 80 + "\n")
    print(article)


if __name__ == "__main__":
    # Example usage
    main(
        topic="The Best Way to Make money trading",
        word_count=200,
    )
