from fastapi import FastAPI, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import shutil
import json
import pathlib
from typing import List, Optional
from dotenv import load_dotenv
import uvicorn
from contextlib import asynccontextmanager

# Load environment variables (look in current dir or parent)
load_dotenv()
if not os.getenv("GROQ_API_KEY") and os.path.exists("../.env"):
    load_dotenv("../.env")

from .utils import (
    hash_folder,
    load_samples,
    extract_style_rules,
    extract_style_anchors,
)
from .prompts import get_prompts, save_prompts, reset_prompts

# Configuration
SAMPLES_BASE_DIR = pathlib.Path("./backend/samples")
STYLES_BASE_DIR = pathlib.Path("./backend/styles")

# Ensure directories exist
SAMPLES_BASE_DIR.mkdir(parents=True, exist_ok=True)
STYLES_BASE_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development convenience
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerateRequest(BaseModel):
    topic: str
    word_count: int
    style_name: str
    target_model: Optional[str] = "qwen/qwen3-32b" # writing model
    imitation_model: Optional[str] = "qwen/qwen3-32b" # style derivation model (if re-derivation needed)
    api_key: Optional[str] = None

class CreateStyleRequest(BaseModel):
    name: str 
    # Files are uploaded via Form data, this model might not be directly used for the POST endpoint signature

@app.get("/styles")
def list_styles():
    """List available styles based on subdirectories in samples folder."""
    styles = []
    if SAMPLES_BASE_DIR.exists():
        for item in SAMPLES_BASE_DIR.iterdir():
            if item.is_dir():
                styles.append(item.name)
    return {"styles": styles}

def _get_or_update_style(style_name: str, api_key: str, model: str):
    """Internal helper to get style data, regenerating if hash mismatch."""
    sample_dir = SAMPLES_BASE_DIR / style_name
    if not sample_dir.exists():
        raise HTTPException(status_code=404, detail="Style samples not found")

    style_dir = STYLES_BASE_DIR / style_name
    style_dir.mkdir(exist_ok=True)
    
    current_hash = hash_folder(sample_dir)
    metadata_path = style_dir / "metadata.json"
    rules_path = style_dir / "rules.json"
    anchors_path = style_dir / "anchors.json"
    
    needs_update = True
    if metadata_path.exists() and rules_path.exists() and anchors_path.exists():
        try:
            with open(metadata_path, "r") as f:
                mod_data = json.load(f)
            if mod_data.get("hash") == current_hash:
                needs_update = False
        except Exception:
            pass # Force update on error

    if needs_update:
        if not api_key:
             raise HTTPException(status_code=400, detail="API key required for style derivation")
        
        # Load corpus
        corpus = load_samples(str(sample_dir))
        if not corpus:
             raise HTTPException(status_code=400, detail="No text samples found in directory")

        # Generate
        rules = extract_style_rules(corpus, model, api_key)
        anchors = extract_style_anchors(corpus, model, api_key)
        
        # Save
        with open(rules_path, "w", encoding="utf-8") as f:
            json.dump({"content": rules}, f, indent=2)
        with open(anchors_path, "w", encoding="utf-8") as f:
            json.dump({"content": anchors}, f, indent=2)
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump({"hash": current_hash}, f, indent=2)
            
        return {"rules": rules, "anchors": anchors, "updated": True}
    else:
        with open(rules_path, "r", encoding="utf-8") as f:
            rules_data = json.load(f)
        with open(anchors_path, "r", encoding="utf-8") as f:
            anchors_data = json.load(f)
        return {"rules": rules_data["content"], "anchors": anchors_data["content"], "updated": False}

@app.get("/styles/{style_name}")
def get_style(style_name: str, api_key: Optional[str] = None, model: Optional[str] = "qwen/qwen3-32b"):
    # If API key not in query, try env
    real_api_key = api_key or os.getenv("GROQ_API_KEY")
    # if we just want to view, maybe we don't need re-generation if it exists?
    # but the requirement says "if hash changed... re-derive". This implies we need an API key to GET if it changed.
    # Frontend should probably pass API key always if available.
    
    try:
        data = _get_or_update_style(style_name, real_api_key, model)
        return data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/styles/{style_name}")
async def upload_samples(style_name: str, files: List[UploadFile], api_key: Optional[str] = None):
    # Determine the directory
    sample_dir = SAMPLES_BASE_DIR / style_name
    sample_dir.mkdir(parents=True, exist_ok=True)
    
    # Save files
    for file in files:
        if file.filename.endswith(".txt"):
            file_path = sample_dir / file.filename
            with open(file_path, "wb") as f:
                shutil.copyfileobj(file.file, f)
    
    # Trigger generation
    real_api_key = api_key or os.getenv("GROQ_API_KEY")
    if not real_api_key:
         return {"message": "Samples uploaded. Provide API Key to generate style.", "style_name": style_name}

    try:
        # Default model for generation on upload
        data = _get_or_update_style(style_name, real_api_key, "qwen/qwen3-32b")
        return {"message": "Style created/updated successfully", "data": data}
    except Exception as e:
         return {"message": "Samples uploaded, but generation failed", "error": str(e)}

@app.get("/prompts")
def list_prompts():
    """Get current prompts (defaults + overrides)."""
    return get_prompts()

class PromptUpdate(BaseModel):
    prompts: dict

@app.post("/prompts")
def update_prompts(req: PromptUpdate):
    """Update prompts configuration."""
    new_prompts = save_prompts(req.prompts)
    return {"message": "Prompts saved", "prompts": new_prompts}

@app.post("/prompts/reset")
def reset_prompts_endpoint():
    """Reset all prompts to system defaults."""
    defaults = reset_prompts()
    return {"message": "Prompts reset to defaults", "prompts": defaults}

from fastapi.responses import StreamingResponse
from .utils import (
    hash_folder,
    load_samples,
    extract_style_rules,
    extract_style_anchors,
    generate_article_stream # Import the new stream function
)

# ... (Previous code remains, including app setup and other endpoints) ...

@app.post("/generate")
def generate_article_endpoint(req: GenerateRequest):
    real_api_key = req.api_key or os.getenv("GROQ_API_KEY")
    if not real_api_key:
        raise HTTPException(status_code=400, detail="API Key is required")
    
    return StreamingResponse(
        generate_article_stream(
            topic=req.topic,
            word_count=req.word_count,
            style_name=req.style_name,
            samples_dir=SAMPLES_BASE_DIR,
            styles_dir=STYLES_BASE_DIR,
            model=req.target_model,
            imitation_model=req.imitation_model,
            api_key=real_api_key
        ),
        media_type="application/x-ndjson"
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
