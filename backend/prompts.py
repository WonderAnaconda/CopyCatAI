import json
import pathlib
import os

PROMPTS_FILE = pathlib.Path("./backend/prompts.json")

DEFAULT_PROMPTS = {
    "style_rules_extraction": """You are analyzing a writing corpus to extract STYLE, not content.

From the corpus below, derive STRICT, ACTIONABLE style rules.
Do not summarize topics. Do not explain.

Return output EXACTLY in this format:

STYLE_RULES:
- rule
- rule
- rule

CORPUS:
{corpus}""",

    "anchor_extraction": """From the corpus below, extract 20–30 short style anchors.
Each anchor must be 80–200 words and demonstrate a clear rhetorical function.

Label each anchor with ONE tag from:
[HOOK], [ASSERTION], [ANALOGY], [TECHNICAL], [TRANSITION], [CONCLUSION], [DRY_HUMOR]

Return format:

[TYPE]
<text>

CORPUS:
{corpus}""",

    "anti_ai_guidelines": """ANTI-AI TONE GUIDELINES (STRICT):
1. Avoid "As an AI...", "In conclusion...", "It is important to note..."
2. Avoid overused AI words like: "delve", "tapestry", "seamlessly", "landscape", "leverage", "realm".
   - CONTEXT MATTERS: Do not blindly ban plain English words. Use them only if they fit the SPECIFIC Derived Style.
3. Avoid extensive use of em-dashes (—) unless the Derived Style explicitly demands them.
4. If there is a conflict between these Anti-AI rules and the DERIVED STYLE RULES, **OBEY THE DERIVED STYLE RULES**.""",

    "drafting_prompt": """You will write an article.

TOPIC: {topic}
TARGET LENGTH: {word_count} words
PARAGRAPHS: {paragraphs}

DERIVED STYLE RULES (HIGHEST PRIORITY):
{style_rules}

STYLE ANCHORS:
{anchors}

{anti_ai_section}

Write the article now.""",

    "critique_prompt": """Evaluate the following text against the provided STYLE RULES and ANTI-AI GUIDELINES.

STYLE RULES:
{style_rules}

ANTI-AI GUIDELINES:
- No "delve", "tapestry", "realm" etc. unless contextually fit.
- No unnecessary em-dashes.
- No robotic transitions ("In conclusion").

TEXT TO EVALUATE:
{draft}

TASK:
Identify 3-5 specific areas where the style constraints are violated or AI artifacts are present.
If perfectly adhering, reply with "PASS".
Otherwise, provide a bulleted list of fixes.""",

    "refinement_prompt": """Rewrite the text below to resolve the specific critique.

CRITIQUE:
{critique}

ORIGINAL TEXT:
{draft}

Ensure all original Style Rules are still met. Return ONLY the rewritten article."""
}

def get_prompts():
    """Load prompts from file, falling back to defaults for missing keys."""
    prompts = DEFAULT_PROMPTS.copy()
    
    if PROMPTS_FILE.exists():
        try:
            with open(PROMPTS_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
                prompts.update(saved)
        except Exception:
            pass # Ignore load errors
            
    return prompts

def save_prompts(new_prompts: dict):
    """Save updated prompts to file."""
    # Validate keys? For now just allow updating existing ones.
    current = get_prompts()
    current.update(new_prompts)
    
    # Only save what's different from default? Or everything? 
    # Saving everything is safer for now.
    with open(PROMPTS_FILE, "w", encoding="utf-8") as f:
        json.dump(current, f, indent=2)
    return current

def reset_prompts():
    """Delete overrides to revert to defaults."""
    if PROMPTS_FILE.exists():
        os.remove(PROMPTS_FILE)
    return DEFAULT_PROMPTS.copy()
