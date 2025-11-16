# SmartCart Backend Integration Guide

## ✅ Completed Integration

### 1. API Configuration File Created
**File:** `api-config.js`

This file provides all the necessary API endpoints and helper functions to connect the frontend to your FastAPI backend running on `http://localhost:8000`.

### 2. Dashboard (Meal Planning) - INTEGRATED ✅

**File:** `dashboard.html`

**Changes Made:**
- Added `<script src="api-config.js"></script>` to load API functions
- Updated `handleGeneratePlan()` to use `SmartCartAPI.generateMealPlan()`
- Updated `savePlan()` to use `SmartCartAPI.saveMealPlan()`
- Updated `loadQuickStats()` to use `SmartCartAPI.getAnalyticsSummary()` and `SmartCartAPI.getInventoryItems()`

**Backend Endpoints Connected:**
- `/generate-plan` - Generate AI meal plan
- `/save-plan` - Save meal plan to database
- `/analytics/summary` - Get budget and spending stats
- `/inventory/items` - Get inventory count

---

## 🔧 Files That Need Integration

### 3. Profile/Analytics Page
**File:** `profile.html`

**Endpoints to Use:**
```javascript
// Get summary
const analytics = await SmartCartAPI.getAnalyticsSummary();

// Get trend data for charts
const trend = await SmartCartAPI.getAnalyticsTrend();

// Add expense
await SmartCartAPI.addExpense(itemName, quantity, cost);

// Get recent expenses
const expenses = await SmartCartAPI.getRecentExpenses(10);

// Delete expense
await SmartCartAPI.deleteExpense(expenseId);
```

**Steps:**
1. Add `<script src="api-config.js"></script>` before closing `</body>`
2. Replace Supabase direct queries with API calls
3. Update expense tracking to use backend endpoints

---

### 4. Inventory Page
**File:** `inventory.html`

**Endpoints to Use:**
```javascript
// Add inventory item
await SmartCartAPI.addInventoryItem(name, quantity, price, expiry, category, unit);

// Get all inventory items
const data = await SmartCartAPI.getInventoryItems();

// Delete inventory item
await SmartCartAPI.deleteInventoryItem(itemId);

// Get inventory summary
const summary = await SmartCartAPI.getInventorySummary();
```

**Steps:**
1. Add `<script src="api-config.js"></script>` before closing `</body>`
2. Replace Supabase inventory queries with API calls
3. Update add/delete functions

---

### 5. AI Suggestions Page
**File:** `suggestions.html`

**Endpoints to Use:**
```javascript
// Save user ingredients
await SmartCartAPI.saveUserIngredients(ingredientsArray);

// Get all recipes
const recipes = await SmartCartAPI.getAllRecipes();

// Filter recipes by user ingredients
const filtered = await SmartCartAPI.filterRecipes();

// Get AI-powered suggestions
const suggestions = await SmartCartAPI.getAISuggestions(ingredientsArray);
```

**Steps:**
1. Add `<script src="api-config.js"></script>` before closing `</body>`
2. Update ingredient selection to use backend
3. Connect recipe filtering and AI suggestions

---

## 📋 Integration Checklist

- [x] Create API configuration file (`api-config.js`)
- [x] Integrate Dashboard (Meal Planning)
- [x] Update quick stats to use backend analytics
- [ ] Integrate Profile/Analytics page
- [ ] Integrate Inventory page  
- [ ] Integrate AI Suggestions page
- [ ] Add error handling for offline/backend unavailable
- [ ] Test all API connections
- [ ] Update authentication to store user_id properly

---

## 🚀 How to Use the Integration

### Step 1: Start Your Backend Server
```bash
cd c:\Users\Sehaj Singh\OneDrive\Desktop\backend\trae2\smartcart-backend
.\trae\Scripts\Activate.ps1
uvicorn main:app --reload
```

### Step 2: Start Frontend (Simple HTTP Server)
```bash
cd smartcart-main
python -m http.server 8080
```

Or use VS Code Live Server extension.

### Step 3: Access the Application
- Frontend: `http://localhost:8080`
- Backend API: `http://localhost:8000`
- API Docs: `http://localhost:8000/docs`

---

## 🔑 Important Notes

### User ID Handling
The `api-config.js` automatically gets the current user's ID from Supabase auth:
```javascript
const userId = await SmartCartAPI.getCurrentUserId();
```

This means users must be logged in through Supabase for the backend API calls to work.

### Backend Requirements
Make sure your backend has:
- ✅ RLS disabled on all tables (or proper policies)
- ✅ CORS enabled for `http://localhost:8080`
- ✅ All required endpoints working

### Error Handling
All API functions throw errors that should be caught:
```javascript
try {
    const data = await SmartCartAPI.generateMealPlan(budget, duration, diet, preferences);
} catch (error) {
    console.error('API Error:', error);
    SmartCart.showToast('Failed: ' + error.message, 'error');
}
```

---

## 📊 API Endpoints Summary

| Feature | Method | Endpoint | Status |
|---------|--------|----------|--------|
| Generate Plan | POST | `/generate-plan` | ✅ Connected |
| Save Plan | POST | `/save-plan` | ✅ Connected |
| Analytics Summary | GET | `/analytics/summary` | ✅ Connected |
| Analytics Trend | GET | `/analytics/trend` | ⏳ Pending |
| Add Expense | POST | `/analytics/add-expense` | ⏳ Pending |
| Recent Expenses | GET | `/analytics/recent-expenses` | ⏳ Pending |
| Delete Expense | DELETE | `/analytics/delete-expense/{id}` | ⏳ Pending |
| Add Inventory | POST | `/inventory/add` | ⏳ Pending |
| Get Inventory | GET | `/inventory/items` | ✅ Connected |
| Delete Inventory | DELETE | `/inventory/delete/{id}` | ⏳ Pending |
| Inventory Summary | GET | `/inventory/summary` | ⏳ Pending |
| Save Ingredients | POST | `/ai/ingredients/save` | ⏳ Pending |
| Get All Recipes | GET | `/ai/recipes/all` | ⏳ Pending |
| Filter Recipes | GET | `/ai/recipes/filter` | ⏳ Pending |
| AI Suggestions | POST | `/ai/suggestions` | ⏳ Pending |

---

## 🐛 Testing

### Test Dashboard
1. Login to SmartCart
2. Go to Dashboard
3. Fill in budget, diet, preferences
4. Click "Generate AI Plan"
5. Should see AI-generated plan from backend
6. Click "Save Plan"
7. Check backend database to confirm save

### Test Analytics
1. Check quick stats in header
2. Should show data from `/analytics/summary`
3. Verify budget and spending are from backend

---

## 💡 Next Steps

1. Complete integration for remaining pages (profile, inventory, suggestions)
2. Add proper error handling and loading states
3. Test with actual backend running
4. Implement real-time updates for analytics
5. Add offline fallback mode

---

## 🔗 Useful Links

- Backend API Docs: `http://localhost:8000/docs`
- Supabase Dashboard: https://ptkiyekunwlnwbsrkrqc.supabase.co
- Frontend: `http://localhost:8080`

