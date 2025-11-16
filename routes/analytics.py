from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from services.db_service import (
    get_monthly_spending,
    get_weekly_spending,
    get_user_plan_budget,
    get_total_spent,
    supabase
)

router = APIRouter()


# ------------------------------------------------------
# REQUEST MODELS
# ------------------------------------------------------
class ExpenseEntry(BaseModel):
    user_id: str
    item_name: str
    quantity: Optional[str] = "1"
    cost: float

class BudgetUpdate(BaseModel):
    user_id: str
    amount: float


# ------------------------------------------------------
# 1️⃣ GET FULL ANALYTICS FOR DASHBOARD (LIVE)
# ------------------------------------------------------
@router.get("/summary")
def analytics_summary(user_id: str):
    try:
        # Total spent this month
        total_month_spending = get_monthly_spending(user_id)

        # Average weekly spending
        weekly_data = get_weekly_spending(user_id)
        if len(weekly_data) > 0:
            avg_weekly_spend = sum(item["amount"] for item in weekly_data) / len(weekly_data)
        else:
            avg_weekly_spend = 0

        # User's budget from plans table
        budget = get_user_plan_budget(user_id) or 0

        # Amount remaining
        amount_left = max(budget - total_month_spending, 0)

        # Budget Status
        if total_month_spending > budget:
            budget_status = "Over Budget"
        elif total_month_spending > (budget * 0.8):
            budget_status = "Near Limit"
        else:
            budget_status = "On Track"

        # Savings = Budget - Spent
        savings = max(budget - total_month_spending, 0)

        return {
            "total_budget": float(budget),
            "total_spent_this_month": float(total_month_spending),
            "amount_left": float(amount_left),
            "average_weekly_spend": float(avg_weekly_spend),
            "budget_status": budget_status,
            "total_savings": float(savings),
            "percentage_spent": round((total_month_spending / budget * 100) if budget > 0 else 0, 2)
        }
    except Exception as e:
        print(f"Error in analytics_summary: {str(e)}")
        import traceback
        traceback.print_exc()
        # Return default values instead of crashing
        return {
            "total_budget": 0.0,
            "total_spent_this_month": 0.0,
            "amount_left": 0.0,
            "average_weekly_spend": 0.0,
            "budget_status": "Error",
            "total_savings": 0.0,
            "percentage_spent": 0.0,
            "error": str(e)
        }


# ------------------------------------------------------
# 2️⃣ GET WEEKLY TREND CHART DATA
# ------------------------------------------------------
@router.get("/trend")
def analytics_trend(user_id: str):
    """
    Returns list:
    [
       { "week": "2025-W01", "amount": 2300 },
       { "week": "2025-W02", "amount": 1800 },
       ...
    ]
    """
    data = get_weekly_spending(user_id)

    return {"trend": data}


# ------------------------------------------------------
# 3️⃣ ADD EXPENSE ENTRY (LIVE UPDATE)
# ------------------------------------------------------
@router.post("/add-expense")
def add_expense(expense: ExpenseEntry):
    """
    Add a new expense entry for live budget tracking.
    This will immediately update the analytics summary.
    
    Request body:
    {
      "user_id": "550e8400-e29b-41d4-a957-446655440000",
      "item_name": "Rice",
      "quantity": "5kg",
      "cost": 250
    }
    """
    try:
        # Insert expense into tracker table
        result = supabase.table("tracker").insert({
            "user_id": expense.user_id,
            "item_name": expense.item_name,
            "quantity": expense.quantity,
            "cost": expense.cost,
            "created_at": datetime.now().isoformat()
        }).execute()
        
        if result.data:
            # Get updated analytics
            updated_summary = analytics_summary(expense.user_id)
            
            return {
                "message": "Expense added successfully",
                "expense": result.data[0],
                "updated_analytics": updated_summary
            }
        else:
            return {"error": "Failed to add expense", "details": "No data returned"}
            
    except Exception as e:
        return {"error": str(e)}


# ------------------------------------------------------
# 4️⃣ GET RECENT EXPENSES
# ------------------------------------------------------
@router.get("/recent-expenses")
def get_recent_expenses(user_id: str, limit: int = 10):
    """
    Get recent expense entries for a user.
    """
    try:
        result = supabase.table("tracker") \
            .select("*") \
            .eq("user_id", user_id) \
            .order("created_at", desc=True) \
            .limit(limit) \
            .execute()
        
        return {
            "expenses": result.data,
            "total_count": len(result.data)
        }
    except Exception as e:
        return {"error": str(e), "expenses": []}


# ------------------------------------------------------
# 5️⃣ DELETE EXPENSE ENTRY
# ------------------------------------------------------
@router.delete("/delete-expense/{expense_id}")
def delete_expense(expense_id: str, user_id: str):
    """
    Delete an expense entry and return updated analytics.
    """
    try:
        # Delete the expense
        result = supabase.table("tracker") \
            .delete() \
            .eq("id", expense_id) \
            .eq("user_id", user_id) \
            .execute()
        
        # Get updated analytics
        updated_summary = analytics_summary(user_id)
        
        return {
            "message": "Expense deleted successfully",
            "updated_analytics": updated_summary
        }
    except Exception as e:
        return {"error": str(e)}


# ------------------------------------------------------
# 6️⃣ UPDATE USER BUDGET
# ------------------------------------------------------
@router.post("/update-budget")
def update_budget(budget_data: BudgetUpdate):
    try:
        user_id = budget_data.user_id
        amount = budget_data.amount
        
        # Save as a simple plan entry with just budget info
        supabase.table("plans") \
            .insert({
                "user_id": user_id,
                "budget": amount,
                "duration": "monthly",
                "diet_type": "general",
                "grocery_list": [],
                "meals": []
            }) \
            .execute()
        
        print(f"[DB] Saved budget: ₹{amount} for user {user_id}")
        
        return {
            "success": True,
            "message": "Budget updated successfully",
            "amount": amount
        }
    except Exception as e:
        print(f"[ERROR] Budget update failed: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# ------------------------------------------------------
# 7️⃣ GET USER BUDGET
# ------------------------------------------------------
@router.get("/get-budget")
def get_budget(user_id: str):
    try:
        budget = get_user_plan_budget(user_id) or 0
        return {
            "success": True,
            "budget": float(budget)
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "budget": 0
        }

