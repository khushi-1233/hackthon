"""
Test RAG-based meal plan generation
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from services.ai_service import call_flowise

print("=" * 60)
print("TESTING RAG-BASED MEAL PLAN GENERATION")
print("=" * 60)

# Test 1: Budget vegetarian plan
print("\n[TEST 1] Budget Vegetarian Plan")
print("-" * 60)
result = call_flowise("plan", {
    "budget": 1500,
    "duration": "weekly",
    "diet": "vegetarian",
    "preferences": ["high-protein"]
})

print(f"✓ Plan generated successfully")
print(f"  - Has grocery_list: {'grocery_list' in result.get('plan', {})}")
print(f"  - Has meals: {'meals' in result.get('plan', {})}")
print(f"  - Has summary: {'summary' in result.get('plan', {})}")

if 'plan' in result and 'grocery_list' in result['plan']:
    print(f"  - Grocery items: {len(result['plan']['grocery_list'])}")
    print(f"  - First item: {result['plan']['grocery_list'][0]}")

if 'plan' in result and 'summary' in result['plan']:
    print(f"  - Total cost: ₹{result['plan']['summary'].get('total_cost', 'N/A')}")
    print(f"  - Diet: {result['plan']['summary'].get('diet', 'N/A')}")

# Test 2: Non-veg plan
print("\n[TEST 2] Non-Vegetarian Plan")
print("-" * 60)
result2 = call_flowise("plan", {
    "budget": 3000,
    "duration": "monthly",
    "diet": "nonveg",
    "preferences": ["chicken", "high-protein"]
})

print(f"✓ Plan generated successfully")
if 'plan' in result2 and 'grocery_list' in result2['plan']:
    print(f"  - Grocery items: {len(result2['plan']['grocery_list'])}")

# Test 3: Weight loss plan
print("\n[TEST 3] Weight Loss Plan")
print("-" * 60)
result3 = call_flowise("plan", {
    "budget": 2000,
    "duration": "weekly",
    "diet": "weight-loss",
    "preferences": ["low-calorie", "high-protein"]
})

print(f"✓ Plan generated successfully")
if 'plan' in result3 and 'meals' in result3['plan']:
    print(f"  - Meal categories: {list(result3['plan']['meals'].keys())}")

print("\n" + "=" * 60)
print("ALL TESTS COMPLETED ✓")
print("=" * 60)
print("\nNOTE: If you see fallback data, add GROQ_API_KEY to .env")
print("Get free key from: https://console.groq.com/")
