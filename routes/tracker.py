# from fastapi import APIRouter
# from services.db_service import save_item, get_total_spent, get_user_budget, update_used_and_remaining
# from services.db_service import get_tracker_items   # <- we will create this
# from services.db_service import supabase,log_activity


# router = APIRouter()

# @router.post("/tracker/add")
# def add_item(data: dict):
#     user_id = data.get("user_id")
#     item_name = data.get("item_name")
#     quantity = data.get("quantity")
#     cost = data.get("cost")

#     # 1. Save item into tracker table
#     save_item(user_id, item_name, quantity, cost)

#     # 2. Calculate total spent so far
#     total_spent = get_total_spent(user_id)

#     # 3. Get user budget
#     user_plan = get_user_budget(user_id)
#     budget = user_plan.get("budget", 0)

#     # 4. Calculate remaining
#     remaining = budget - total_spent

#     # 5. Update plan table
#     update_used_and_remaining(user_id, total_spent, remaining)
#     log_activity(user_id, "Added groceries", f"{item_name} - ₹{cost}")


#     return {
#         "message": "Item added",
#         "spent": total_spent,
#         "remaining": remaining,
#         "budget": budget,
#         "overbudget": total_spent > budget
#     }

# @router.post("/tracker/summary")
# def tracker_summary(data: dict):
#     user_id = data["user_id"]

#     plan = get_user_budget(user_id)
#     if not plan:
#         return {"error": "No plan found"}

#     budget = plan.get("budget", 0)
#     spent = get_total_spent(user_id)
#     remaining = budget - spent

#     update_used_and_remaining(user_id, spent, remaining)

#     return {
#         "budget": budget,
#         "spent": spent,
#         "remaining": remaining
#     }


# @router.get("/tracker/items")
# def get_items(user_id: str):
#     """
#     Fetch all items from the tracker for a specific user.
#     """
#     items = get_tracker_items(user_id)
#     return {"items": items}

# @router.delete("/tracker/delete/{item_id}")
# def delete_item(item_id: int):
#     result = supabase.table("tracker").delete().eq("id", item_id).execute()
#     return {"message": "Deleted", "data": result.data}