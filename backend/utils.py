import os
import hashlib
import pathlib
import re
import time
import json
from groq import Groq

# Rate Limiting Globals
from .prompts import get_prompts

# ... (Previous imports and rate limiting code remain the same) ...

# Rate Limiting Globals
LAST_REQUEST_TIME = 0
TOKEN_USAGE_WINDOW = [] # List of (timestamp, token_count)
RPM_LIMIT = 50 
TPM_LIMIT = 5500 
REQUEST_DELAY = 1.5 

def rate_limit_check(estimated_tokens=500):
    global LAST_REQUEST_TIME, TOKEN_USAGE_WINDOW
    
    # RPM Check via simple delay
    now = time.time()
    elapsed = now - LAST_REQUEST_TIME
    if elapsed < REQUEST_DELAY:
        time.sleep(REQUEST_DELAY - elapsed)
    
    # TPM Check (Rolling window)
    now = time.time()
    TOKEN_USAGE_WINDOW = [(t, c) for t, c in TOKEN_USAGE_WINDOW if now - t < 60]
    
    current_tpm = sum(c for t, c in TOKEN_USAGE_WINDOW)
    
    if current_tpm + estimated_tokens > TPM_LIMIT:
        if TOKEN_USAGE_WINDOW:
            sleep_time = 60 - (now - TOKEN_USAGE_WINDOW[0][0]) + 1
            if sleep_time > 0:
                time.sleep(sleep_time)
                now = time.time()
                TOKEN_USAGE_WINDOW = [(t, c) for t, c in TOKEN_USAGE_WINDOW if now - t < 60]
    
    # Update state
    LAST_REQUEST_TIME = time.time()
    TOKEN_USAGE_WINDOW.append((LAST_REQUEST_TIME, estimated_tokens))

def hash_folder(path: pathlib.Path) -> str:
    """Compute a SHA256 hash of all files in a folder."""
    hasher = hashlib.sha256()
    for file in sorted(path.rglob("*")):
        if file.is_file():
            hasher.update(str(file.relative_to(path)).encode("utf-8"))
            hasher.update(file.read_bytes())
    return hasher.hexdigest()

def load_samples(samples_dir: str) -> str:
    texts = []
    if not os.path.exists(samples_dir):
        return ""
    for fn in os.listdir(samples_dir):
        if fn.endswith(".txt"):
            with open(os.path.join(samples_dir, fn), "r", encoding="utf-8") as f:
                texts.append(f.read())
    return "\n\n".join(texts)

def call_llm(prompt: str, model: str, api_key: str, max_tokens: int = 4096) -> str:
    # 1. Rate Limit
    input_est = len(prompt) // 4
    total_est = input_est + max_tokens
    rate_limit_check(total_est)

    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.6,
        top_p=0.95,
        max_completion_tokens=max_tokens,
        reasoning_effort="default",
        stream=False,
    )
    
    response_content = completion.choices[0].message.content.strip()
    response_content = re.sub(r'<think>.*?</think>', '', response_content, flags=re.DOTALL)
    
    return response_content

def extract_style_rules(corpus: str, model: str, api_key: str) -> str:
    prompts = get_prompts()
    # Format prompts with truncating corpus to avoid context limits if needed, though Prompt is managed
    # The prompt template expects {corpus}
    prompt = prompts["style_rules_extraction"].format(corpus=corpus[:12000])
    return call_llm(prompt, model, api_key)

def extract_style_anchors(corpus: str, model: str, api_key: str) -> str:
    prompts = get_prompts()
    prompt = prompts["anchor_extraction"].format(corpus=corpus[:12000])
    return call_llm(prompt, model, api_key)

# ------------------------------------------------------------------
# CRITIQUE & IMPROVEMENT LOGIC
# ------------------------------------------------------------------

def generate_article_stream(
    topic: str,
    word_count: int,
    style_name: str,
    samples_dir: pathlib.Path,
    styles_dir: pathlib.Path,
    model: str,
    imitation_model: str,
    api_key: str
):
    """
    Generator function that manages the entire flow:
    1. Check/Update Style (yielding status)
    2. Write Draft
    3. Critique
    4. Finalize
    """
    prompts = get_prompts()
    
    # --- PHASE 1: STYLE DERIVATION ---
    yield json.dumps({"status": "Checking style cache...", "step": "check_style"}) + "\n"
    
    sample_path = samples_dir / style_name
    style_path = styles_dir / style_name
    style_path.mkdir(exist_ok=True)
    
    if not sample_path.exists():
        yield json.dumps({"status": "Error: Style samples not found", "error": "Style samples not found"}) + "\n"
        return

    current_hash = hash_folder(sample_path)
    metadata_path = style_path / "metadata.json"
    rules_path = style_path / "rules.json"
    anchors_path = style_path / "anchors.json"
    
    needs_update = True
    if metadata_path.exists() and rules_path.exists() and anchors_path.exists():
        try:
            with open(metadata_path, "r") as f:
                mod_data = json.load(f)
            if mod_data.get("hash") == current_hash:
                needs_update = False
        except Exception:
            pass

    style_rules = ""
    anchors = ""

    if needs_update:
        yield json.dumps({"status": "Deriving style rules (this may take 10-20s)...", "step": "derive_rules"}) + "\n"
        # Load corpus
        corpus = load_samples(str(sample_path))
        if not corpus:
             yield json.dumps({"status": "Error: No text samples found", "error": "No text samples found"}) + "\n"
             return
             
        # Extract Rules
        style_rules = extract_style_rules(corpus, imitation_model, api_key)
        
        yield json.dumps({"status": "Extracting style anchors...", "step": "derive_anchors"}) + "\n"
        # Extract Anchors
        anchors = extract_style_anchors(corpus, imitation_model, api_key)
        
        # Save cache
        with open(rules_path, "w", encoding="utf-8") as f:
            json.dump({"content": style_rules}, f, indent=2)
        with open(anchors_path, "w", encoding="utf-8") as f:
            json.dump({"content": anchors}, f, indent=2)
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump({"hash": current_hash}, f, indent=2)
            
    else:
        yield json.dumps({"status": "Loading cached style...", "step": "load_style"}) + "\n"
        with open(rules_path, "r", encoding="utf-8") as f:
            style_rules = json.load(f)["content"]
        with open(anchors_path, "r", encoding="utf-8") as f:
            anchors = json.load(f)["content"]

    # --- PHASE 2: DRAFTING ---
    yield json.dumps({"status": "Writing initial draft...", "step": "write"}) + "\n"
    
    process_log = []
    start_time = time.time()
    
    paragraphs = max(6, word_count // 120)
    
    final_prompt = prompts["drafting_prompt"].format(
        topic=topic,
        word_count=word_count,
        paragraphs=paragraphs,
        style_rules=style_rules,
        anchors=anchors,
        anti_ai_section=prompts.get("anti_ai_guidelines", "")
    )
    
    current_draft = call_llm(final_prompt, model, api_key)
    process_log.append(f"### Initial Draft Generated\n- **Length**: {len(current_draft.split())} words\n- **Model**: {model}")
    
    # --- PHASE 3: CRITIQUE ---
    yield json.dumps({"status": "Critiquing draft against guidelines...", "step": "critique"}) + "\n"
    
    critique_prompt = prompts["critique_prompt"].format(
        style_rules=style_rules,
        draft=current_draft
    )
    
    critique_response = call_llm(critique_prompt, model, api_key, max_tokens=1024)
    process_log.append(f"### Critique\n> {critique_response.replace(chr(10), chr(10)+'> ')}")
    
    if "PASS" not in critique_response and len(critique_response) > 10:
        yield json.dumps({"status": "Refining draft based on critique...", "step": "improve"}) + "\n"
        
        improvement_prompt = prompts["refinement_prompt"].format(
            critique=critique_response,
            draft=current_draft
        )

        current_draft = call_llm(improvement_prompt, model, api_key)
        process_log.append(f"### Refinement Executed\n- Addressed critique points.\n- **New Length**: {len(current_draft.split())} words")
    else:
        process_log.append(f"### Verification\n- No critical issues found. Draft accepted.")
    
    elapsed = time.time() - start_time
    process_log.insert(0, f"## Generation Report\n- **Total Time**: {elapsed:.1f}s\n- **Topic**: {topic}\n- **Style**: {style_name}")
    
    final_report = "\n\n".join(process_log)

    current_draft = current_draft.replace("—", ", ")
    
    yield json.dumps({"status": "Done!", "step": "done", "article": current_draft, "report": final_report}) + "\n"
