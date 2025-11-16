# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from routes.plan import router as plan_router
# from routes.recipes import router as recipes_router
# from routes.tracker import router as tracker_router
# from routes.profile import router as profile_router
# from routes import inventory
# from routes.analytics import router as analytics_router
# from routes.ai_suggestions import router as ai_router



# app = FastAPI(title="SmartCart Backend")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"]
# )
# from routes.recipes_try import router as recipes_try_router
# app.include_router(recipes_try_router)
# app.include_router(plan_router)
# app.include_router(recipes_router)
# app.include_router(tracker_router)
# app.include_router(profile_router)
# app.include_router(inventory.router, tags=["Inventory"])
# app.include_router(analytics_router)
# app.include_router(ai_router)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# ---- Import Routers ----
from routes.plan import router as plan_router
from routes.inventory import router as inventory_router
from routes.ai_suggestions import router as ai_suggestions_router
from routes.analytics import router as analytics_router
from routes.rag_route import router as rag_router
from routes.rag_upload import router as rag_upload_router
from routes.rag_chat import router as rag_chat_router
from routes.profile import router as profile_router
# from routes.tracker import router as tracker_router
# from routes.recipes import router as recipes_router
# from routes.recipes_try import router as recipes_try_router


app = FastAPI(title="SmartCart Backend")

# ---- CORS ----
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],     # allow all frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ---- Register Routes ----
app.include_router(plan_router, prefix="/plan", tags=["Meal Planning"])
app.include_router(inventory_router, prefix="/inventory", tags=["Inventory"])
app.include_router(ai_suggestions_router, prefix="/ai", tags=["AI Suggestions"])
app.include_router(analytics_router, prefix="/analytics", tags=["Analytics"])
app.include_router(profile_router, prefix="/profile", tags=["User Profile"])
app.include_router(rag_router, prefix="/rag", tags=["RAG Q&A"])
app.include_router(rag_upload_router, prefix="/rag", tags=["RAG Upload"])
app.include_router(rag_chat_router, prefix="/rag", tags=["RAG Chat"])
# app.include_router(tracker_router, prefix="/tracker", tags=["Tracker"])
# app.include_router(recipes_router, prefix="/recipes", tags=["Recipes"])
# app.include_router(recipes_try_router, prefix="/recipes", tags=["Tried Recipes"])
