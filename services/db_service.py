import os
from typing import Any, Dict
from dotenv import load_dotenv
from supabase import create_client, Client


# absolute path to .env file
env_path = r"C:\Users\Sehaj Singh\OneDrive\Desktop\backend\trae2\smartcart-backend\.env"
load_dotenv(env_path)
########





########

# load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase: Client = None
if SUPABASE_URL and SUPABASE_KEY:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def _check_client():
    if supabase is None:
        return {"error": "Supabase configuration is missing"}
    return None


def save_plan(user_id: str, plan: Dict[str, Any]):
    err = _check_client()
    if err:
        return err
    try:
        # Extract data from plan
        summary = plan.get("summary", {})
        
        payload = {
            "user_id": user_id,
            "budget": summary.get("total_cost", 0),
            "duration": summary.get("duration", "weekly"),
            "diet_type": summary.get("diet", ""),
            "grocery_list": plan.get("grocery_list", []),
            "meals": plan.get("meals", [])
        }
        
        res = supabase.table("plans").insert(payload).execute()
        return {"data": res.data}
    except Exception as e:
        return {"error": str(e)}


def get_plans(user_id: str):
    err = _check_client()
    if err:
        return err
    try:
        res = supabase.table("plans").select("*").eq("user_id", user_id).execute()
        return {"data": res.data}
    except Exception as e:
        return {"error": str(e)}


def save_item(user_id: str, item_name: str, quantity: str, cost: str):
    err = _check_client()
    if err:
        return err
    try:
        payload = {"user_id": user_id, "item_name": item_name, "quantity": quantity, "cost": cost}
        res = supabase.table("tracker").insert(payload).execute()
        return {"data": res.data}
    except Exception as e:
        return {"error": str(e)}

def get_user_budget(user_id):
    result = supabase.table("plans").select("*").eq("user_id", user_id).single().execute()
    return result.data

def get_total_spent(user_id):
    result = supabase.table("tracker").select("cost").eq("user_id", user_id).execute()
    if not result.data:
        return 0
    return sum(item["cost"] for item in result.data)

def update_used_and_remaining(user_id, used_amount, remaining_amount):
    return supabase.table("plans").update({
        "used_amount": used_amount,
        "remaining_amount": remaining_amount
    }).eq("user_id", user_id).execute()

def get_tracker_items(user_id: str):
    result = supabase.table("tracker").select("*").eq("user_id", user_id).execute()
    return result.data

#Helper function for dynamic profile page 
def log_activity(user_id, action, tag=None):
    supabase.table("activity_log").insert({
        "user_id": user_id,
        "action": action,
        # "tag": tag
    }).execute()


def get_recent_activity(user_id):
    result = supabase.table("activity_log") \
        .select("*") \
        .eq("user_id", user_id) \
        .order("date", desc=True) \
        .limit(10) \
        .execute()

    return result.data

#for recpies user has tried and for items user has wasted . User will mark which recpies he has wasted then will be stored in the database 
# def log_recipe_tried(user_id, recipe_name):
#     supabase.table("recipes_tried").insert({
#         "user_id": user_id,
#         "recipe_name": recipe_name
#     }).execute()

# def get_recipes_tried_count(user_id):
#     result = supabase.table("recipes_tried") \
#         .select("*") \
#         .eq("user_id", user_id) \
#         .execute()
#     return len(result.data)

#TODO: See later you want the feature of user inputting the items he has wasted 
# def mark_item_wasted(user_id, item_name):
#     supabase.table("wasted_items").insert({
#         "user_id": user_id,
#         "item_name": item_name
#     }).execute()

# def get_wasted_items_count(user_id):
#     result = supabase.table("wasted_items") \
#         .select("*") \
#         .eq("user_id", user_id) \
#         .execute()
#     return len(result.data)


#For the recipie user has wants to try because he clicked on the cook button then will be stored in the database 
def log_recipe_tried(user_id: str, recipe_title: str):
    return supabase.table("recipes_tried").insert({
        "user_id": user_id,
        "recipe_title": recipe_title
    }).execute()

def get_last_tried_recipe(user_id: str):
    res = supabase.table("recipes_tried") \
        .select("recipe_title, created_at") \
        .eq("user_id", user_id) \
        .order("created_at", desc=True) \
        .limit(1) \
        .execute()
    if not res.data:
        return None
    return res.data[0]["recipe_title"]




#FOR INVENTORY PAGE
# ===============================
# INVENTORY (grocery_items table)
# ===============================

# ======================================================
#                INVENTORY PAGE FUNCTIONS
# ======================================================

def add_inventory_item(user_id: str, name: str, quantity: str, price: float, expiry: str, status: str, category: str = "Other", unit: str = "pcs"):
    """
    Insert a new grocery item into the grocery_items table.
    """
    err = _check_client()
    if err:
        return err

    payload = {
        "user_id": user_id,
        "name": name,
        "quantity": quantity,
        "price": price,
        "expiry": expiry,
        "status": status
    }

    try:
        res = supabase.table("grocery_items").insert(payload).execute()
        return res.data
    except Exception as e:
        return {"error": str(e)}


def get_inventory_items(user_id: str):
    """
    Fetch all grocery items for the user.
    """
    err = _check_client()
    if err:
        return err

    try:
        res = supabase.table("grocery_items") \
            .select("*") \
            .eq("user_id", user_id) \
            .order("created_at", desc=True) \
            .execute()

        return {"data": res.data}
    except Exception as e:
        return {"error": str(e)}


def delete_inventory_item(item_id: str):
    """
    Delete an item from the grocery_items table.
    """
    err = _check_client()
    if err:
        return err

    try:
        res = supabase.table("grocery_items") \
            .delete() \
            .eq("id", item_id) \
            .execute()

        return {"data": res.data}
    except Exception as e:
        return {"error": str(e)}


def calculate_inventory_summary(user_id: str):
    """
    Calculate total items, expiring soon, and expired.
    """
    err = _check_client()
    if err:
        return err

    from datetime import datetime, date, timedelta

    today = date.today()
    soon = today + timedelta(days=3)

    res = supabase.table("grocery_items") \
        .select("*") \
        .eq("user_id", user_id) \
        .execute()

    items = res.data

    expired = 0
    expiring_soon = 0

    for item in items:
        try:
            expiry_date = datetime.strptime(item["expiry"], "%Y-%m-%d").date()
        except:
            continue

        if expiry_date < today:
            expired += 1
        elif today <= expiry_date <= soon:
            expiring_soon += 1

    return {
        "total_items": len(items),
        "expiring_soon": expiring_soon,
        "expired": expired
    }



#for analytics page 
from datetime import datetime, date
import calendar


# ---------------------------------------------------------
# 1️⃣ GET TOTAL MONTHLY SPENDING (from tracker AND grocery_items tables)
# ---------------------------------------------------------
def get_monthly_spending(user_id: str):
    try:
        err = _check_client()
        if err:
            return 0

        today = date.today()
        first_day = today.replace(day=1).isoformat()
        last_day = today.replace(day=calendar.monthrange(today.year, today.month)[1]).isoformat()

        print(f"get_monthly_spending - User: {user_id}, Period: {first_day} to {last_day}")

        # Get spending from tracker table (manual expenses)
        tracker_result = supabase.table("tracker") \
            .select("cost, created_at") \
            .eq("user_id", user_id) \
            .gte("created_at", first_day) \
            .lte("created_at", last_day) \
            .execute()

        tracker_spending = sum(item["cost"] for item in tracker_result.data) if tracker_result.data else 0
        print(f"get_monthly_spending - Tracker spending: ₹{tracker_spending} ({len(tracker_result.data) if tracker_result.data else 0} items)")

        # Get spending from grocery_items table (inventory items)
        grocery_result = supabase.table("grocery_items") \
            .select("price, created_at") \
            .eq("user_id", user_id) \
            .gte("created_at", first_day) \
            .lte("created_at", last_day) \
            .execute()

        grocery_spending = sum(item["price"] for item in grocery_result.data) if grocery_result.data else 0
        print(f"get_monthly_spending - Grocery spending: ₹{grocery_spending} ({len(grocery_result.data) if grocery_result.data else 0} items)")

        total = tracker_spending + grocery_spending
        print(f"get_monthly_spending - Total monthly spending: ₹{total}")
        return total
    except Exception as e:
        print(f"Error in get_monthly_spending: {str(e)}")
        import traceback
        traceback.print_exc()
        return 0


# ---------------------------------------------------------
# 2️⃣ GET WEEKLY SPENDING TREND (group by ISO week)
# ---------------------------------------------------------
def get_weekly_spending(user_id: str):
    err = _check_client()
    if err:
        return []

    result = supabase.table("tracker") \
        .select("cost, created_at") \
        .eq("user_id", user_id) \
        .order("created_at", desc=False) \
        .execute()

    if not result.data:
        return []

    weekly_summary = {}

    for row in result.data:
        dt = datetime.fromisoformat(row["created_at"].replace("Z", ""))
        week_str = f"{dt.isocalendar().year}-W{dt.isocalendar().week:02d}"

        weekly_summary.setdefault(week_str, 0)
        weekly_summary[week_str] += row["cost"]

    # Convert dict → list
    return [{"week": week, "amount": amount} for week, amount in weekly_summary.items()]


# ---------------------------------------------------------
# 3️⃣ GET USER BUDGET FROM BUDGETS TABLE
# ---------------------------------------------------------
def get_user_plan_budget(user_id: str):
    try:
        err = _check_client()
        if err:
            print(f"get_user_plan_budget - Client check failed for user {user_id}")
            return 0

        print(f"get_user_plan_budget - Fetching budget for user: {user_id}")

        # Get budget from budgets table (dedicated budget storage)
        result = supabase.table("budgets") \
            .select("amount") \
            .eq("user_id", user_id) \
            .maybeSingle() \
            .execute()

        print(f"get_user_plan_budget - Budgets table result: {result.data}")

        if result.data and "amount" in result.data:
            budget_amount = float(result.data["amount"])
            print(f"get_user_plan_budget - Found budget in budgets table: {budget_amount}")
            return budget_amount
        
        # Fallback: Try to get from plans table if budgets table is empty
        print(f"get_user_plan_budget - No budget in budgets table, checking plans table...")
        plan_result = supabase.table("plans") \
            .select("budget") \
            .eq("user_id", user_id) \
            .order("created_at", desc=True) \
            .limit(1) \
            .execute()
        
        print(f"get_user_plan_budget - Plans table result: {plan_result.data}")
        
        if plan_result.data and len(plan_result.data) > 0 and "budget" in plan_result.data[0]:
            budget_amount = float(plan_result.data[0]["budget"])
            print(f"get_user_plan_budget - Found budget in plans table: {budget_amount}")
            return budget_amount

        print(f"get_user_plan_budget - No budget found anywhere for user {user_id}")
        return 0
    except Exception as e:
        print(f"Error in get_user_plan_budget: {str(e)}")
        import traceback
        traceback.print_exc()
        return 0


# ---------------------------------------------------------
# 4️⃣ GET TOTAL SPENT (all time)
# ---------------------------------------------------------
def get_total_spent(user_id: str):
    err = _check_client()
    if err:
        return 0

    result = supabase.table("tracker") \
        .select("cost") \
        .eq("user_id", user_id) \
        .execute()

    if not result.data:
        return 0

    return sum(item["cost"] for item in result.data)

# ============================================
# AI RECIPE SUGGESTIONS (recipes + user_ingredients)
# ============================================

def get_all_recipes():
    """
    Fetch all recipes from Supabase 'recipes' table.
    """
    try:
        res = supabase.table("recipes").select("*").execute()
        return res.data
    except Exception as e:
        return []


def save_user_ingredients(user_id: str, ingredients: list):
    """
    Save user-selected ingredients into user_ingredients table.
    If exists → update. Else → insert.
    """
    try:
        # Check if user already has row
        exists = supabase.table("user_ingredients") \
            .select("*") \
            .eq("user_id", user_id) \
            .single() \
            .execute()

        if exists.data:
            return supabase.table("user_ingredients") \
                .update({"ingredients": ingredients}) \
                .eq("user_id", user_id) \
                .execute()
        else:
            return supabase.table("user_ingredients") \
                .insert({
                    "user_id": user_id,
                    "ingredients": ingredients
                }).execute()

    except Exception as e:
        return {"error": str(e)}


def get_user_ingredients(user_id: str):
    """
    Get the stored ingredient list of a user.
    """
    try:
        res = supabase.table("user_ingredients") \
            .select("ingredients") \
            .eq("user_id", user_id) \
            .single() \
            .execute()

        if res.data:
            return res.data["ingredients"]

        return []

    except Exception:
        return []
