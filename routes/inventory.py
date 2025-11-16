from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime
from services.db_service import (
    add_inventory_item,
    get_inventory_items,
    delete_inventory_item,
    calculate_inventory_summary,
    log_activity
)

router = APIRouter()


# ------------------------------
# Pydantic Model
# ------------------------------
class InventoryItem(BaseModel):
    user_id: str
    name: str
    quantity: str
    price: float
    expiry: str  # format: YYYY-MM-DD
    category: str = "Other"  # Default category
    unit: str = "pcs"  # Default unit (pcs, kg, lbs, etc.)


class UpdateQuantity(BaseModel):
    quantity: str


# ------------------------------
# Helper: Status Calculator
# ------------------------------
def check_status(expiry_date: str):
    today = datetime.now().date()
    expiry = datetime.strptime(expiry_date, "%Y-%m-%d").date()

    if expiry < today:
        return "Expired"
    elif (expiry - today).days <= 3:
        return "Expiring Soon"
    else:
        return "Fresh"


# ------------------------------
# Add Item API
# ------------------------------
@router.post("/add")
def add_item_route(item: InventoryItem):
    status = check_status(item.expiry)

    # Call DB service function
    result = add_inventory_item(
        user_id=item.user_id,
        name=item.name,
        quantity=item.quantity,
        price=item.price,
        expiry=item.expiry,
        status=status,
        category=item.category,
        unit=item.unit
    )

    # TODO: Fix activity_log table user_id column type from UUID to TEXT in Supabase
    # log_activity(item.user_id, "Added Inventory Item", item.name)

    return {
        "message": "Item added successfully",
        "item": result
    }


# ------------------------------
# Get All Items API
# ------------------------------
@router.get("/items")
def get_items_route(user_id: str):
    result = get_inventory_items(user_id)
    return {"items": result["data"]}


# ------------------------------
# Delete Item API
# ------------------------------
@router.delete("/delete/{item_id}")
def delete_item_route(item_id: str):
    result = delete_inventory_item(item_id)

    return {
        "message": "Item deleted successfully",
        "success": True
    }


# ------------------------------
# Update Item Quantity API
# ------------------------------
@router.put("/update/{item_id}")
def update_item_route(item_id: str, update: UpdateQuantity):
    from services.db_service import supabase
    
    result = supabase.table('grocery_items').update({
        'quantity': update.quantity
    }).eq('id', item_id).execute()
    
    return {
        "message": "Quantity updated successfully",
        "success": True,
        "item": result.data[0] if result.data else None
    }


# ------------------------------
# Inventory Summary API
# (Total, Expiring Soon, Expired)
# ------------------------------
@router.get("/summary")
def summary_route(user_id: str):
    summary = calculate_inventory_summary(user_id)
    return summary
