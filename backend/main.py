from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import predict, batch, history, health

    # -----------------------------
    # CREATE APP
    # -----------------------------
    app = FastAPI(
        title="ChemGuard API",
        version="1.0.0"
    )
    
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # allow all (hackathon safe)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# STARTUP EVENT
# -----------------------------
@app.on_event("startup")
def startup():
    # create DB tables
    Base.metadata.create_all(bind=engine)

# -----------------------------
# REGISTER ROUTES
# -----------------------------
app.include_router(predict.router)
app.include_router(batch.router)
app.include_router(history.router)
app.include_router(health.router)

# -----------------------------
# ROOT (OPTIONAL)
# -----------------------------
@app.get("/")
def root():
    return {"message": "ChemGuard backend running: latest"}