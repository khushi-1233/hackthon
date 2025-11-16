import os
from typing import Any, Dict
import requests
from dotenv import load_dotenv
import json

# Import RAG system
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from rag.rag import retrieve

load_dotenv()

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
FLOWISE_API_URL = os.getenv("FLOWISE_API_URL")  # Legacy support


# -------------------------------------
# FALLBACK: Used only if Flowise not set
# -------------------------------------
def _fallback(endpoint: str, payload: Dict[str, Any]):
    if endpoint == "plan":
        return {
            "plan": {
                "grocery_list": [
                    {
                        "item": "Rice",
                        "quantity": "1kg",
                        "estimated_cost": 60,
                        "macros": {
                            "calories": 1300,
                            "protein": 26,
                            "carbs": 280,
                            "fats": 2,
                            "fiber": 3
                        }
                    },
                    {
                        "item": "Tomato",
                        "quantity": "1kg",
                        "estimated_cost": 40,
                        "macros": {
                            "calories": 180,
                            "protein": 9,
                            "carbs": 39,
                            "fats": 2,
                            "fiber": 12
                        }
                    }
                ],
                "meals": [
                    {
                        "recipe_name": "Tomato Rice",
                        "ingredients": ["rice", "tomato", "salt", "oil", "onion", "spices"],
                        "steps": [
                            "Wash and cook 2 cups rice until fluffy, spread on plate to cool",
                            "Heat 2 tbsp oil in pan, add mustard seeds and cumin seeds",
                            "Add chopped onions and sauté until golden brown",
                            "Add 3-4 chopped tomatoes and cook for 5-6 minutes until soft and pulpy",
                            "Add turmeric, red chili powder and salt, cook for 2 minutes",
                            "Add cooked rice and mix gently ensuring rice doesn't break",
                            "Garnish with coriander leaves and serve hot"
                        ],
                        "macros": {
                            "calories": 420,
                            "protein": 10,
                            "carbs": 72,
                            "fats": 10,
                            "fiber": 6
                        }
                    }
                ],
                "summary": {
                    "total_cost": 100,
                    "diet": payload.get("diet"),
                    "duration": payload.get("duration")
                }
            }
        }

    if endpoint == "recipes":
        return {
            "recipes": [
                {
                    "recipe_name": "Simple Garlic Rice",
                    "ingredients": payload.get("ingredients", []) + ["rice", "garlic", "butter", "salt"],
                    "steps": [
                        "Wash and soak rice for 15 minutes, then drain",
                        "Boil 4 cups water with salt in a large pot",
                        "Add rice and cook for 12-15 minutes until tender",
                        "Drain excess water and spread rice on plate",
                        "Finely chop 6-8 garlic cloves",
                        "Heat butter in pan, add garlic and sauté until golden and fragrant",
                        "Add cooked rice, toss well and serve hot"
                    ],
                    "macros": {
                        "calories": 390,
                        "protein": 8,
                        "carbs": 68,
                        "fats": 12,
                        "fiber": 4
                    }
                }
            ]
        }

    return {"result": {"message": "fallback"}}


# -------------------------------------
# GENERATE MEAL PLAN WITH RAG + LLM
# -------------------------------------
def generate_meal_plan_with_rag(budget: int, duration: str, diet: str, preferences: list):
    """
    Use RAG to retrieve relevant meal information and LLM to generate a plan
    """
    try:
        # Build query for RAG system
        query = f"I need {diet} meals for {duration} with a budget of ₹{budget}. Preferences: {', '.join(preferences) if preferences else 'none'}."
        
        print(f"[RAG] Query: {query}")
        
        # Retrieve relevant context from knowledge base
        context_chunks = retrieve(query, top_k=5)
        context = "\n\n".join(context_chunks)
        
        print(f"[RAG] Retrieved {len(context_chunks)} chunks ({len(context)} chars)")
        
        # Build prompt for LLM
        prompt = f"""You are a meal planning assistant. Based on the knowledge base provided, create a detailed meal plan.

KNOWLEDGE BASE:
{context}

USER REQUEST:
- Budget: ₹{budget}
- Duration: {duration}
- Diet Type: {diet}
- Preferences: {', '.join(preferences) if preferences else 'None'}

Generate a meal plan in STRICT JSON format with this EXACT structure:
{{
  "grocery_list": [
    {{
      "item": "Rice",
      "quantity": "2kg",
      "estimated_cost": 100,
      "macros": {{
        "calories": 1300,
        "protein": 26,
        "carbs": 280,
        "fats": 2,
        "fiber": 3
      }}
    }},
    {{
      "item": "Dal",
      "quantity": "1kg",
      "estimated_cost": 150,
      "macros": {{
        "calories": 1160,
        "protein": 90,
        "carbs": 200,
        "fats": 5,
        "fiber": 30
      }}
    }}
  ],
  "meals": [
    {{
      "recipe_name": "Dal Rice",
      "ingredients": ["rice", "dal", "turmeric", "salt", "cumin seeds", "ghee"],
      "steps": [
        "Wash and soak dal for 15-20 minutes",
        "In a pressure cooker, add dal with 3 cups water, turmeric and salt",
        "Cook for 3-4 whistles until dal is soft and mushy",
        "In a pan, heat ghee and add cumin seeds for tempering",
        "Pour tempering over cooked dal and mix well",
        "Wash and cook rice separately until fluffy",
        "Serve hot dal over rice with ghee on top"
      ],
      "macros": {{
        "calories": 450,
        "protein": 15,
        "carbs": 75,
        "fats": 8,
        "fiber": 10
      }}
    }},
    {{
      "recipe_name": "Roti Sabzi",
      "ingredients": ["wheat flour", "vegetables", "oil", "spices", "onion", "tomato"],
      "steps": [
        "Mix wheat flour with water and knead into soft dough, rest for 15 minutes",
        "Heat oil in pan, add cumin seeds and chopped onions",
        "Add chopped tomatoes and cook until soft",
        "Add mixed vegetables and spices, cover and cook for 10-12 minutes",
        "Meanwhile, divide dough into small balls and roll into thin rotis",
        "Cook each roti on hot tawa until golden spots appear on both sides",
        "Serve hot rotis with vegetable curry"
      ],
      "macros": {{
        "calories": 380,
        "protein": 12,
        "carbs": 65,
        "fats": 9,
        "fiber": 8
      }}
    }}
  ],
  "summary": {{
    "total_cost": {budget},
    "diet": "{diet}",
    "duration": "{duration}",
    "notes": "Brief notes about the plan"
  }}
}}

CRITICAL: 
- Each grocery item MUST have macros (calories, protein, carbs, fats, fiber) per quantity listed
- Each recipe MUST have total macros (calories, protein, carbs, fats, fiber) per serving
- Each recipe MUST have 5-7 detailed cooking steps
- All macro values should be realistic and accurate for Indian meals

IMPORTANT: 
- Stay within budget of ₹{budget}
- Only include {diet} options
- Use ONLY information from the knowledge base
- Return ONLY valid JSON, no extra text
"""
        
        # Try Groq first
        if GROQ_API_KEY:
            result = _call_groq_for_plan(prompt)
            if result:
                return {"plan": result}
        
        # Fallback to OpenAI
        if OPENAI_API_KEY:
            result = _call_openai_for_plan(prompt)
            if result:
                return {"plan": result}
        
        # If no API keys, return structured fallback
        print("[AI] No API keys available, using fallback")
        return {
            "plan": {
                "grocery_list": [
                    {
                        "item": "Rice",
                        "quantity": "2kg",
                        "estimated_cost": 100,
                        "macros": {
                            "calories": 2600,
                            "protein": 52,
                            "carbs": 560,
                            "fats": 4,
                            "fiber": 6
                        }
                    },
                    {
                        "item": "Dal",
                        "quantity": "1kg",
                        "estimated_cost": 150,
                        "macros": {
                            "calories": 1160,
                            "protein": 90,
                            "carbs": 200,
                            "fats": 5,
                            "fiber": 30
                        }
                    },
                    {
                        "item": "Vegetables",
                        "quantity": "2kg",
                        "estimated_cost": 80,
                        "macros": {
                            "calories": 500,
                            "protein": 20,
                            "carbs": 100,
                            "fats": 2,
                            "fiber": 40
                        }
                    }
                ],
                "meals": [
                    {
                        "recipe_name": "Oats Porridge",
                        "ingredients": ["oats", "milk", "sugar", "nuts", "fruits"],
                        "steps": [
                            "Pour 2 cups of milk in a saucepan and bring to boil on medium heat",
                            "Add 1 cup oats and stir continuously to avoid lumps",
                            "Reduce heat to low and cook for 5-7 minutes, stirring occasionally",
                            "Add sugar according to taste and mix well",
                            "Chop nuts (almonds, walnuts) and add to the porridge",
                            "Top with fresh fruits like banana or berries",
                            "Serve hot in a bowl"
                        ],
                        "macros": {
                            "calories": 320,
                            "protein": 12,
                            "carbs": 48,
                            "fats": 10,
                            "fiber": 8
                        }
                    },
                    {
                        "recipe_name": "Dal Rice",
                        "ingredients": ["dal", "rice", "turmeric", "salt", "cumin seeds", "ghee"],
                        "steps": [
                            "Wash and soak dal for 15-20 minutes, then drain",
                            "In pressure cooker, add dal with 3 cups water, turmeric powder and salt",
                            "Pressure cook for 3-4 whistles until dal is soft and mushy",
                            "Heat ghee in a small pan, add cumin seeds and let them splutter",
                            "Pour the tempering over cooked dal and mix well",
                            "Wash rice thoroughly and cook in separate pot until fluffy and grains separate",
                            "Serve hot dal over rice with a dollop of ghee on top"
                        ],
                        "macros": {
                            "calories": 450,
                            "protein": 15,
                            "carbs": 75,
                            "fats": 8,
                            "fiber": 10
                        }
                    },
                    {
                        "recipe_name": "Roti Sabzi",
                        "ingredients": ["wheat flour", "vegetables", "oil", "spices", "onion", "tomato"],
                        "steps": [
                            "Mix 2 cups wheat flour with water and knead into soft smooth dough, rest for 15 minutes",
                            "Heat 2 tbsp oil in pan, add cumin seeds and chopped onions, sauté until golden",
                            "Add chopped tomatoes and cook for 3-4 minutes until soft and mushy",
                            "Add mixed vegetables (potato, cauliflower, peas) with salt, turmeric, and red chili powder",
                            "Cover and cook on medium heat for 10-12 minutes until vegetables are tender",
                            "Divide dough into equal portions, roll into thin round rotis using rolling pin",
                            "Cook each roti on hot tawa for 30 seconds each side until golden brown spots appear, serve hot with curry"
                        ],
                        "macros": {
                            "calories": 380,
                            "protein": 12,
                            "carbs": 65,
                            "fats": 9,
                            "fiber": 8
                        }
                    }
                ],
                "summary": {
                    "total_cost": budget,
                    "diet": diet,
                    "duration": duration,
                    "notes": f"Budget-friendly {diet} meal plan. Add GROQ_API_KEY or OPENAI_API_KEY for AI-generated plans."
                }
            }
        }
        
    except Exception as e:
        print(f"[AI] Error generating plan: {str(e)}")
        return _fallback("plan", {"budget": budget, "duration": duration, "diet": diet})


# -------------------------------------
# CALL GROQ LLM
# -------------------------------------
def _call_groq_for_plan(prompt: str):
    """Call Groq API to generate meal plan"""
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "llama-3.3-70b-versatile",  # Updated model
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            text = data["choices"][0]["message"]["content"]
            
            # Parse JSON from response
            try:
                # Remove markdown code blocks if present
                if "```json" in text:
                    text = text.split("```json")[1].split("```")[0].strip()
                elif "```" in text:
                    text = text.split("```")[1].split("```")[0].strip()
                
                plan = json.loads(text)
                print("[Groq] Successfully generated plan")
                return plan
            except json.JSONDecodeError as e:
                print(f"[Groq] JSON parse error: {e}")
                print(f"[Groq] Raw response: {text[:200]}...")
                return None
        else:
            print(f"[Groq] API error: {response.status_code}")
            print(f"[Groq] Error details: {response.text}")
            return None
            
    except Exception as e:
        print(f"[Groq] Exception: {str(e)}")
        return None


# -------------------------------------
# CALL OPENAI LLM
# -------------------------------------
def _call_openai_for_plan(prompt: str):
    """Call OpenAI API to generate meal plan"""
    try:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            text = data["choices"][0]["message"]["content"]
            
            # Parse JSON from response
            try:
                if "```json" in text:
                    text = text.split("```json")[1].split("```")[0].strip()
                elif "```" in text:
                    text = text.split("```")[1].split("```")[0].strip()
                
                plan = json.loads(text)
                print("[OpenAI] Successfully generated plan")
                return plan
            except json.JSONDecodeError as e:
                print(f"[OpenAI] JSON parse error: {e}")
                return None
        else:
            print(f"[OpenAI] API error: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"[OpenAI] Exception: {str(e)}")
        return None


# -------------------------------------
# MAIN FUNCTION — Backwards Compatible
# -------------------------------------
def call_flowise(endpoint: str, payload: Dict[str, Any]):
    """
    Main function to generate plans/recipes
    Now uses RAG + LLM instead of Flowise
    """
    print(f"[AI Service] Called with endpoint: {endpoint}")
    
    if endpoint == "plan":
        return generate_meal_plan_with_rag(
            budget=payload.get("budget", 1000),
            duration=payload.get("duration", "weekly"),
            diet=payload.get("diet", "vegetarian"),
            preferences=payload.get("preferences", [])
        )
    
    if endpoint == "recipes":
        # For now, use fallback for recipes
        # TODO: Implement RAG-based recipe generation
        return _fallback(endpoint, payload)
    
    return _fallback(endpoint, payload)
