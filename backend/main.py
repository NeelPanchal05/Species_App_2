"""
FastAPI Server for Neural Species Engine
Powered by Google PaliGemma-3B Vision-Language Model via NVIDIA NIM
"""
import io
import os
import requests
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from paligemma_service import analyze_specimen

app = FastAPI(
    title="Neural Species Engine - Google PaliGemma",
    description="Multimodal species recognition, scientific classification, and ecological intelligence powered by Google PaliGemma",
    version="2.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class UrlPredictRequest(BaseModel):
    url: str

SAMPLE_SPECIES = [
    {
        "name": "African Lion",
        "scientific_name": "Panthera leo",
        "category": "Mammal",
        "image_url": "https://images.unsplash.com/photo-1534188753412-3e26d0d618d6?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Bengal Tiger",
        "scientific_name": "Panthera tigris tigris",
        "category": "Mammal",
        "image_url": "https://images.unsplash.com/photo-1561731216-c3a4d99437d5?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Sunflower",
        "scientific_name": "Helianthus annuus",
        "category": "Plant",
        "image_url": "https://images.unsplash.com/photo-1597848212624-a19eb35e2651?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Bald Eagle",
        "scientific_name": "Haliaeetus leucocephalus",
        "category": "Bird",
        "image_url": "https://images.unsplash.com/photo-1611689342806-0863700ce1e4?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "African Elephant",
        "scientific_name": "Loxodonta africana",
        "category": "Mammal",
        "image_url": "https://images.unsplash.com/photo-1557050543-4d5f4e07ef46?w=600&auto=format&fit=crop&q=80"
    }
]

@app.get("/")
def root():
    return {
        "status": "online",
        "engine": "Google PaliGemma-3B Multimodal Species Engine",
        "docs": "/docs"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model": "google/paligemma-3b-mix (NVIDIA NIM)",
        "features": [
            "Visual Species Identification",
            "Natural Scene Captioning",
            "Localized Object Bounding Box Detection",
            "Comprehensive Taxonomic Hierarchy",
            "Ecological Role & Trophic Web",
            "Habitat & Biome Distribution",
            "Environmental Survival Parameters & Climate Resilience",
            "Diet & Foraging Habits",
            "Behavior & Social Dynamics",
            "Conservation Status (IUCN)",
            "Curated Biological Facts"
        ]
    }

@app.get("/sample-species")
def get_sample_species():
    return SAMPLE_SPECIES

@app.post("/predict")
async def predict_species(file: UploadFile = File(...)):
    """Accepts an uploaded image file and runs PaliGemma multimodal analysis."""
    try:
        contents = await file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Empty file uploaded.")
        
        result = analyze_specimen(contents)
        return result
    except Exception as e:
        print(f"Prediction Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict-url")
async def predict_species_from_url(payload: UrlPredictRequest):
    """Fetches an image from a URL and runs PaliGemma multimodal analysis."""
    try:
        resp = requests.get(payload.url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        if resp.status_code != 200:
            raise HTTPException(status_code=400, detail="Unable to download image from the provided URL.")
            
        result = analyze_specimen(resp.content)
        return result
    except HTTPException:
        raise
    except Exception as e:
        print(f"URL Prediction Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)