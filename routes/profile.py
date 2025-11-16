from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from services.db_service import supabase

router = APIRouter()


# =============================================
# REQUEST MODELS
# =============================================
class ProfileUpdate(BaseModel):
    user_id: str
    full_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    photo_url: Optional[str] = None


# =============================================
# PROFILE ENDPOINTS
# =============================================

@router.get("/get")
def get_profile(user_id: str):
    """
    Get user profile information
    """
    try:
        result = supabase.table("user_profiles") \
            .select("*") \
            .eq("user_id", user_id) \
            .maybeSingle() \
            .execute()
        
        if result.data:
            return {
                "success": True,
                "profile": result.data
            }
        else:
            return {
                "success": True,
                "profile": None
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@router.post("/update")
def update_profile(profile_data: ProfileUpdate):
    """
    Update or create user profile
    """
    try:
        user_id = profile_data.user_id
        
        # Prepare update data
        update_data = {
            "user_id": user_id,
            "updated_at": datetime.now().isoformat()
        }
        
        if profile_data.full_name is not None:
            update_data["full_name"] = profile_data.full_name
        if profile_data.phone is not None:
            update_data["phone"] = profile_data.phone
        if profile_data.location is not None:
            update_data["location"] = profile_data.location
        if profile_data.photo_url is not None:
            update_data["photo_url"] = profile_data.photo_url
        
        # Upsert (insert or update)
        result = supabase.table("user_profiles") \
            .upsert(update_data) \
            .execute()
        
        return {
            "success": True,
            "message": "Profile updated successfully",
            "profile": result.data[0] if result.data else None
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

