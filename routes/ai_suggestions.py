from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
from services.db_service import (
    get_all_recipes,
    save_user_ingredients,
    get_user_ingredients
)
from rag.rag import retrieve
import os
import json

# For AI-powered suggestions
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

router = APIRouter()

# =======================
# Pydantic Model
# =======================
class IngredientSelection(BaseModel):
    user_id: str
    ingredients: List[str]


# =======================
# Save selected ingredients
# =======================
@router.post("/ingredients/save")
def save_ingredients(data: IngredientSelection):

    save_user_ingredients(data.user_id, data.ingredients)

    return {
        "message": "Ingredients saved",
        "ingredients": data.ingredients
    }


# =======================
# Get all recipes (unfiltered)
# =======================
@router.get("/recipes/all")
def fetch_all_recipes():
    recipes = get_all_recipes()
    return {"recipes": recipes}


# =======================
# Get filtered recipes
# =======================
@router.get("/recipes/filter")
def filter_recipes(user_id: str):

    selected = get_user_ingredients(user_id)
    all_recipes = get_all_recipes()

    if not selected:
        return {"recipes": all_recipes}

    selected_set = set(selected)

    filtered = []
    for recipe in all_recipes:
        ing = recipe.get("ingredients", [])
        if set(ing).intersection(selected_set):  # matching ingredients
            filtered.append(recipe)

    return {"recipes": filtered}


# =======================
# AI-Powered Recipe Suggestions
# =======================
@router.post("/suggestions")
def get_ai_suggestions(data: IngredientSelection):
    """
    Get AI-powered recipe suggestions based on available ingredients.
    Uses RAG to retrieve relevant recipes from knowledge base.
    """
    try:
        # Save user ingredients
        save_user_ingredients(data.user_id, data.ingredients)
        
        # Build query for RAG
        ingredients_str = ", ".join(data.ingredients)
        query = f"What recipes can I make with these ingredients: {ingredients_str}? Suggest creative meal ideas."
        
        print(f"[AI Suggestions] Query: {query}")
        
        # Retrieve context from RAG knowledge base
        context_chunks = retrieve(query, top_k=5)
        context = "\n\n".join(context_chunks)
        
        print(f"[AI Suggestions] Retrieved {len(context_chunks)} chunks")
        
        # Also get matching recipes from database
        db_recipes = get_all_recipes()
        selected_set = set(data.ingredients)
        
        matching_recipes = []
        for recipe in db_recipes:
            ing = recipe.get("ingredients", [])
            if set(ing).intersection(selected_set):
                matching_recipes.append(recipe)
        
        # Build AI prompt
        prompt = f"""You are a culinary assistant. Based on the available ingredients and knowledge base, suggest creative recipes.

AVAILABLE INGREDIENTS:
{ingredients_str}

KNOWLEDGE BASE:
{context}

EXISTING RECIPES IN DATABASE:
{json.dumps(matching_recipes[:3], indent=2) if matching_recipes else "None"}

Suggest 3-5 creative recipe ideas that can be made with these ingredients. For each recipe, provide:
1. Recipe name
2. Brief description
3. Required ingredients (from the available list)
4. Optional additional ingredients to enhance the dish
5. Estimated cooking time

Return response in JSON format:
{{
  "suggestions": [
    {{
      "name": "Recipe Name",
      "description": "Brief description",
      "required_ingredients": ["ingredient1", "ingredient2"],
      "optional_ingredients": ["ingredient3"],
      "cooking_time": "30 minutes",
      "difficulty": "easy"
    }}
  ]
}}

Return ONLY valid JSON, no extra text.
"""
        
        # Try Groq first
        if GROQ_API_KEY:
            result = _call_groq_ai(prompt)
            if result:
                return {
                    "user_id": data.user_id,
                    "ingredients": data.ingredients,
                    "ai_suggestions": result.get("suggestions", []),
                    "database_matches": matching_recipes,
                    "source": "groq"
                }
        
        # Fallback to OpenAI
        if OPENAI_API_KEY:
            result = _call_openai_ai(prompt)
            if result:
                return {
                    "user_id": data.user_id,
                    "ingredients": data.ingredients,
                    "ai_suggestions": result.get("suggestions", []),
                    "database_matches": matching_recipes,
                    "source": "openai"
                }
        
        # No AI available - return database matches only
        return {
            "user_id": data.user_id,
            "ingredients": data.ingredients,
            "ai_suggestions": [],
            "database_matches": matching_recipes,
            "source": "database_only",
            "note": "Add GROQ_API_KEY or OPENAI_API_KEY for AI-powered suggestions"
        }
        
    except Exception as e:
        print(f"[AI Suggestions] Error: {str(e)}")
        return {
            "error": str(e),
            "user_id": data.user_id,
            "ingredients": data.ingredients
        }


# =======================
# Helper: Call Groq AI
# =======================
def _call_groq_ai(prompt: str):
    """Call Groq API for AI suggestions"""
    try:
        import requests
        
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 1500
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            text = data["choices"][0]["message"]["content"]
            
            # Parse JSON from response
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(text)
            print("[Groq] Successfully generated suggestions")
            return result
        else:
            print(f"[Groq] API error: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"[Groq] Exception: {str(e)}")
        return None


# =======================
# Helper: Call OpenAI
# =======================
def _call_openai_ai(prompt: str):
    """Call OpenAI API for AI suggestions"""
    try:
        import requests
        
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 1500
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            text = data["choices"][0]["message"]["content"]
            
            # Parse JSON from response
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(text)
            print("[OpenAI] Successfully generated suggestions")
            return result
        else:
            print(f"[OpenAI] API error: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"[OpenAI] Exception: {str(e)}")
        return None

