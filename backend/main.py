from fastapi import FastAPI

from .database import engine, Base
from .routers import predict

# -----------------------------
# CREATE APP
# -----------------------------
app = FastAPI(
    title="ChemGuard API",
    version="1.0.0"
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

# -----------------------------
# ROOT (OPTIONAL)
# -----------------------------
@app.get("/")
def root():
    return {"message": "ChemGuard backend running"}