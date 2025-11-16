from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from services.ai_service import call_flowise
from services.db_service import save_plan, log_activity, supabase

router = APIRouter()

# -------------------------------
# Request Model Expected by UI
# -------------------------------
class PlanRequest(BaseModel):
    budget: int
    duration: str               # weekly | monthly
    diet: str                   # vegetarian | nonveg | protein-rich | weight-loss
    preferences: List[str]      # organic, local, gluten, dairy-free etc.
    user_id: Optional[str] = None  # Optional user_id for saving recipes (UUID format)


# -------------------------------
# Save Plan Request Model
# -------------------------------
class SavePlanRequest(BaseModel):
    user_id: str  # Required UUID
    plan: Dict[str, Any]  # The complete plan object


# -------------------------------
# Generate Meal Plan
# -------------------------------
@router.post("/generate-plan")
def generate_plan(req: PlanRequest):

    # Payload for AI service
    payload = {
        "budget": req.budget,
        "duration": req.duration,
        "diet": req.diet,
        "preferences": req.preferences
    }

    # Call RAG-based AI service
    result = call_flowise("plan", payload)

    # Auto-save plan and recipes to database if user_id is provided
    if req.user_id and req.user_id.strip() and "plan" in result and "meals" in result["plan"]:
        try:
            # Save the complete plan to database
            plan_save_result = save_plan(req.user_id, result["plan"])
            if "error" not in plan_save_result:
                print(f"[DB] Auto-saved plan for user {req.user_id}")
            
            # Save recipes
            meals = result["plan"]["meals"]
            saved_count = 0
            
            for meal in meals:
                try:
                    # Check if recipe already exists
                    existing = supabase.table("recipes") \
                        .select("*") \
                        .eq("name", meal.get("recipe_name", "")) \
                        .execute()
                    
                    # Only insert if recipe doesn't exist
                    if not existing.data:
                        recipe_data = {
                            "name": meal.get("recipe_name", "Unnamed Recipe"),
                            "ingredients": meal.get("ingredients", []),
                            "steps": meal.get("steps", [])
                        }
                        
                        supabase.table("recipes").insert(recipe_data).execute()
                        saved_count += 1
                        print(f"[DB] Saved recipe: {recipe_data['name']}")
                except Exception as e:
                    print(f"[DB] Could not save recipe '{meal.get('recipe_name')}': {str(e)}")
                    continue
            
            if saved_count > 0:
                print(f"[DB] Successfully saved {saved_count}/{len(meals)} recipes")
            
        except Exception as e:
            print(f"[DB] Error in auto-save process: {str(e)}")
            # Don't fail the request if saving fails

    return result


# -------------------------------
# Save Meal Plan
# -------------------------------
@router.post("/save-plan")
def save_user_plan(req: SavePlanRequest):
    """
    Save a meal plan to the database.
    Also saves recipes to recipes table.
    
    Request body example:
    {
      "user_id": "550e8400-e29b-41d4-a957-446655440000",
      "plan": {
        "grocery_list": [],
        "meals": [],
        "summary": {}
      }
    }
    """
    if not req.user_id or not req.plan:
        return {"message": "Missing user_id or plan", "error": True}

    # Save recipes from the plan to recipes table
    recipes_saved = 0
    if "meals" in req.plan:
        meals = req.plan["meals"] if isinstance(req.plan["meals"], list) else []
        
        for meal in meals:
            try:
                recipe_name = meal.get("recipe_name") or meal.get("name", "")
                
                if not recipe_name:
                    continue
                
                # Check if recipe already exists
                existing = supabase.table("recipes") \
                    .select("*") \
                    .eq("name", recipe_name) \
                    .execute()
                
                # Only insert if recipe doesn't exist
                if not existing.data:
                    recipe_data = {
                        "name": recipe_name,
                        "ingredients": meal.get("ingredients", []),
                        "steps": meal.get("steps", [])
                    }
                    
                    supabase.table("recipes").insert(recipe_data).execute()
                    recipes_saved += 1
                    print(f"[Save Plan] Saved recipe: {recipe_name}")
                else:
                    print(f"[Save Plan] Recipe already exists: {recipe_name}")
                    
            except Exception as e:
                print(f"[Save Plan] Could not save recipe: {str(e)}")
                continue

    # Save plan in Supabase
    res = save_plan(req.user_id, req.plan)

    if "error" in res:
        return {"message": "Failed to save plan", "error": res["error"]}

    # Count meals
    item_count = 0
    if "meals" in req.plan:
        if isinstance(req.plan["meals"], list):
            item_count = len(req.plan["meals"])
        elif isinstance(req.plan["meals"], dict):
            item_count = len(req.plan["meals"].keys())

    return {
        "message": "Plan saved successfully",
        "data": res["data"],
        "meals_count": item_count,
        "recipes_saved": recipes_saved
    }
