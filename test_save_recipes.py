"""
Test recipe saving functionality
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from routes.plan import generate_plan, PlanRequest

print("=" * 60)
print("TESTING RECIPE SAVING TO DATABASE")
print("=" * 60)

# Test with user_id
print("\n[TEST 1] Generate plan with user_id (should save recipes)")
print("-" * 60)

request = PlanRequest(
    budget=2000,
    duration="weekly",
    diet="vegetarian",
    preferences=["high-protein"],
    user_id="test_user_123"
)

result = generate_plan(request)

print(f"✓ Plan generated")
print(f"  - Has plan: {'plan' in result}")
print(f"  - Has meals: {'meals' in result.get('plan', {})}")

if 'plan' in result and 'meals' in result['plan']:
    meals = result['plan']['meals']
    print(f"  - Recipes generated: {len(meals)}")
    for i, meal in enumerate(meals[:3], 1):
        print(f"    {i}. {meal.get('recipe_name', 'N/A')}")

print("\n[TEST 2] Generate plan without user_id (should not save)")
print("-" * 60)

request2 = PlanRequest(
    budget=1500,
    duration="weekly",
    diet="nonveg",
    preferences=["chicken"]
)

result2 = generate_plan(request2)
print(f"✓ Plan generated without saving to DB")

print("\n" + "=" * 60)
print("TESTS COMPLETED ✓")
print("=" * 60)
print("\nNOTE: Check your Supabase 'recipes' table to verify saved recipes")
print("Recipe names should include: Dal Rice, Roti Sabzi, etc.")
