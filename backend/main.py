from fastapi import FastAPI

app = FastAPI(title="ChemGuard API")

@app.get("/")
def root():
    return {"message": "Backend is running 🚀"}