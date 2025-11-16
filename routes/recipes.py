# from fastapi import APIRouter
# from pydantic import BaseModel
# from services.ai_service import call_flowise
# from services.db_service import log_activity

# router = APIRouter()

# class RecipesRequest(BaseModel):
#     ingredients: str   # <-- frontend sends string

# @router.post("/recipes")
# def get_recipes(req: RecipesRequest):

#     # Convert "spinach, tomato, rice" → ["spinach", "tomato", "rice"]
#     ing_list = [i.strip() for i in req.ingredients.split(",")]

#     # Call Flowise
#     result = call_flowise("recipes", {"ingredients": ing_list})

#     # If Flowise failed → fallback
#     if not result:
#         result = [
#             {
#                 "title": "Spinach & Chickpea Curry",
#                 "steps": ["Heat oil", "Add spices", "Add spinach & chickpeas", "Simmer 10 min"]
#             },
#             {
#                 "title": "Tomato Rice",
#                 "steps": ["Cook rice", "Add tomatoes", "Mix & serve"]
#             }
#         ]

#     return {"recipes": result}

# @router.post("/recipes/try")
# def try_recipe(data: dict):
#     user_id = data["user_id"]
#     recipe_name = data["name"]
#     log_activity(user_id, "Tried recipe", recipe_name)
#     return {"message": "Recorded"}

