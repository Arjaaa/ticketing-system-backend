from fastapi import FastAPI

from app.routers import auth

app = FastAPI(title="Ticketing System API")

app.include_router(auth.router)


@app.get("/")
def read_root():
    return {"message": "Ticketing System API is running"}