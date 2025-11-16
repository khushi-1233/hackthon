// =============================================
// SMARTCART API CONFIGURATION
// Backend API Connection
// =============================================

// Backend API Base URL (FastAPI server)
const API_BASE_URL = 'http://127.0.0.1:8000';

// API Endpoints
const API_ENDPOINTS = {
    // Plan endpoints
    generatePlan: `${API_BASE_URL}/plan/generate-plan`,
    savePlan: `${API_BASE_URL}/plan/save-plan`,
    
    // Analytics endpoints
    analyticsSummary: `${API_BASE_URL}/analytics/summary`,
    analyticsTrend: `${API_BASE_URL}/analytics/trend`,
    addExpense: `${API_BASE_URL}/analytics/add-expense`,
    recentExpenses: `${API_BASE_URL}/analytics/recent-expenses`,
    deleteExpense: `${API_BASE_URL}/analytics/delete-expense`,
    updateBudget: `${API_BASE_URL}/analytics/update-budget`,
    
    // Inventory endpoints
    addInventoryItem: `${API_BASE_URL}/inventory/add`,
    getInventoryItems: `${API_BASE_URL}/inventory/items`,
    updateInventoryItem: `${API_BASE_URL}/inventory/update`,
    deleteInventoryItem: `${API_BASE_URL}/inventory/delete`,
    inventorySummary: `${API_BASE_URL}/inventory/summary`,
    
    // AI Suggestions endpoints
    saveIngredients: `${API_BASE_URL}/ai/ingredients/save`,
    getAllRecipes: `${API_BASE_URL}/ai/recipes/all`,
    filterRecipes: `${API_BASE_URL}/ai/recipes/filter`,
    getAISuggestions: `${API_BASE_URL}/ai/suggestions`,
    
    // Tracker endpoints
    addTrackerItem: `${API_BASE_URL}/tracker/add`,
    getTrackerItems: `${API_BASE_URL}/tracker/items`,
    
    // Profile endpoints
    getUserProfile: `${API_BASE_URL}/profile/get`,
    updateProfile: `${API_BASE_URL}/profile/update`
};

// =============================================
// API HELPER FUNCTIONS
// =============================================

/**
 * Make API request with error handling
 */
async function apiRequest(url, options = {}) {
    console.log('[API] Requesting:', url, options);
    try {
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        console.log('[API] Response status:', response.status);
        
        if (!response.ok) {
            const errorData = await response.json();
            console.error('[API] Error response:', errorData);
            throw new Error(errorData.detail || errorData.message || `HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('[API] Success response:', data);
        return data;
    } catch (error) {
        console.error('[API] Request failed:', error);
        throw error;
    }
}

/**
 * Get current user ID from Supabase
 */
async function getCurrentUserId() {
    try {
        const { data: { user } } = await supabase.auth.getUser();
        return user?.id || null;
    } catch (error) {
        console.error('Error getting user ID:', error);
        return null;
    }
}

// =============================================
// PLAN API FUNCTIONS
// =============================================

/**
 * Generate meal plan
 */
async function generateMealPlan(budget, duration, diet, preferences) {
    const userId = await getCurrentUserId();
    
    const payload = {
        budget: parseInt(budget),
        duration: duration,
        diet: diet,
        preferences: preferences,
        user_id: userId
    };
    
    return await apiRequest(API_ENDPOINTS.generatePlan, {
        method: 'POST',
        body: JSON.stringify(payload)
    });
}

/**
 * Save meal plan
 */
async function saveMealPlan(plan) {
    const userId = await getCurrentUserId();
    
    const payload = {
        user_id: userId,
        plan: plan
    };
    
    return await apiRequest(API_ENDPOINTS.savePlan, {
        method: 'POST',
        body: JSON.stringify(payload)
    });
}

// =============================================
// ANALYTICS API FUNCTIONS
// =============================================

/**
 * Get analytics summary
 */
async function getAnalyticsSummary() {
    const userId = await getCurrentUserId();
    console.log('getAnalyticsSummary - User ID:', userId);
    if (!userId) throw new Error('User not authenticated');
    
    const url = `${API_ENDPOINTS.analyticsSummary}?user_id=${userId}`;
    console.log('getAnalyticsSummary - Request URL:', url);
    const result = await apiRequest(url);
    console.log('getAnalyticsSummary - Response:', result);
    return result;
}

/**
 * Get analytics trend
 */
async function getAnalyticsTrend() {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    return await apiRequest(`${API_ENDPOINTS.analyticsTrend}?user_id=${userId}`);
}

/**
 * Add expense entry
 */
async function addExpense(itemName, quantity, cost) {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    const payload = {
        user_id: userId,
        item_name: itemName,
        quantity: quantity,
        cost: parseFloat(cost)
    };
    
    return await apiRequest(API_ENDPOINTS.addExpense, {
        method: 'POST',
        body: JSON.stringify(payload)
    });
}

/**
 * Get recent expenses
 */
async function getRecentExpenses(limit = 10) {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    return await apiRequest(`${API_ENDPOINTS.recentExpenses}?user_id=${userId}&limit=${limit}`);
}

/**
 * Delete expense
 */
async function deleteExpense(expenseId) {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    return await apiRequest(`${API_ENDPOINTS.deleteExpense}/${expenseId}?user_id=${userId}`, {
        method: 'DELETE'
    });
}

/**
 * Update user budget
 */
async function updateBudget(amount) {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    const payload = {
        user_id: userId,
        amount: parseFloat(amount)
    };
    
    console.log('[API] Update budget payload:', payload);
    
    return await apiRequest(API_ENDPOINTS.updateBudget, {
        method: 'POST',
        body: JSON.stringify(payload)
    });
}

// =============================================
// INVENTORY API FUNCTIONS
// =============================================

/**
 * Add inventory item
 */
async function addInventoryItem(name, quantity, price, expiry, category = "Other", unit = "pcs") {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    const payload = {
        user_id: userId,
        name: name,
        quantity: String(quantity),  // Backend expects string
        price: parseFloat(price),
        expiry: expiry,
        category: category,
        unit: unit
    };
    
    console.log('[API] Add inventory payload:', payload);
    
    return await apiRequest(API_ENDPOINTS.addInventoryItem, {
        method: 'POST',
        body: JSON.stringify(payload)
    });
}

/**
 * Get inventory items
 */
async function getInventoryItems() {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    return await apiRequest(`${API_ENDPOINTS.getInventoryItems}?user_id=${userId}`);
}

/**
 * Update inventory item quantity
 */
async function updateInventoryItem(itemId, quantity) {
    return await apiRequest(`${API_ENDPOINTS.updateInventoryItem}/${itemId}`, {
        method: 'PUT',
        body: JSON.stringify({ quantity: String(quantity) })
    });
}

/**
 * Delete inventory item
 */
async function deleteInventoryItem(itemId) {
    return await apiRequest(`${API_ENDPOINTS.deleteInventoryItem}/${itemId}`, {
        method: 'DELETE'
    });
}

/**
 * Get inventory summary
 */
async function getInventorySummary() {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    return await apiRequest(`${API_ENDPOINTS.inventorySummary}?user_id=${userId}`);
}

// =============================================
// AI SUGGESTIONS API FUNCTIONS
// =============================================

/**
 * Save user ingredients
 */
async function saveUserIngredients(ingredients) {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    const payload = {
        user_id: userId,
        ingredients: ingredients
    };
    
    return await apiRequest(API_ENDPOINTS.saveIngredients, {
        method: 'POST',
        body: JSON.stringify(payload)
    });
}

/**
 * Get all recipes
 */
async function getAllRecipes() {
    const response = await apiRequest(API_ENDPOINTS.getAllRecipes);
    // Backend returns { recipes: [...] }
    return response.recipes || [];
}

/**
 * Filter recipes by user ingredients
 */
async function filterRecipes() {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    return await apiRequest(`${API_ENDPOINTS.filterRecipes}?user_id=${userId}`);
}

/**
 * Get AI-powered recipe suggestions
 */
async function getAISuggestions(ingredients) {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    // Ensure ingredients is an array
    const ingredientsList = Array.isArray(ingredients) ? ingredients : ingredients.split(',').map(i => i.trim());
    
    const payload = {
        user_id: userId,
        ingredients: ingredientsList
    };
    
    console.log('getAISuggestions - Payload:', payload);
    
    return await apiRequest(API_ENDPOINTS.getAISuggestions, {
        method: 'POST',
        body: JSON.stringify(payload)
    });
}

// =============================================
// BUDGET MANAGEMENT (LOCALSTORAGE-BASED)
// =============================================

/**
 * Get current budget from localStorage
 */
function getBudget() {
    const budget = localStorage.getItem('smartcart_budget');
    return budget ? parseFloat(budget) : 500; // Default 500
}

/**
 * Set budget in localStorage
 */
function setBudget(amount) {
    localStorage.setItem('smartcart_budget', amount.toString());
    localStorage.setItem('smartcart_budget_updated', new Date().toISOString());
    console.log('[Budget] Saved:', amount);
    return amount;
}

/**
 * Get budget type (weekly/monthly)
 */
function getBudgetType() {
    return localStorage.getItem('smartcart_budget_type') || 'monthly';
}

/**
 * Set budget type
 */
function setBudgetType(type) {
    localStorage.setItem('smartcart_budget_type', type);
    return type;
}

// =============================================
// PROFILE API FUNCTIONS
// =============================================

/**
 * Get user profile
 */
async function getUserProfile() {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    return await apiRequest(`${API_ENDPOINTS.getUserProfile}?user_id=${userId}`);
}

/**
 * Update user profile
 */
async function updateUserProfile(fullName, phone, location, photoUrl = null) {
    const userId = await getCurrentUserId();
    if (!userId) throw new Error('User not authenticated');
    
    const payload = {
        user_id: userId,
        full_name: fullName,
        phone: phone,
        location: location
    };
    
    if (photoUrl !== null) {
        payload.photo_url = photoUrl;
    }
    
    console.log('[API] Update profile payload:', payload);
    
    return await apiRequest(API_ENDPOINTS.updateProfile, {
        method: 'POST',
        body: JSON.stringify(payload)
    });
}

// =============================================
// EXPORT API FUNCTIONS
// =============================================

window.SmartCartAPI = {
    // Plan functions
    generateMealPlan,
    saveMealPlan,
    
    // Analytics functions
    getAnalyticsSummary,
    getAnalyticsTrend,
    addExpense,
    getRecentExpenses,
    deleteExpense,
    updateBudget,
    
    // Inventory functions
    addInventoryItem,
    getInventoryItems,
    updateInventoryItem,
    deleteInventoryItem,
    getInventorySummary,
    
    // AI Suggestions functions
    saveUserIngredients,
    getAllRecipes,
    filterRecipes,
    getAISuggestions,
    
    // Profile functions
    getUserProfile,
    updateUserProfile,
    
    // Budget management functions
    getBudget,
    setBudget,
    getBudgetType,
    setBudgetType,
    
    // Helper functions
    getCurrentUserId,
    apiRequest
};
