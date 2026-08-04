# trigger redeploy
from fastapi import FastAPI

from app.routers import auth, ticket, comment, attachment, dashboard, activity, user

app = FastAPI(title="Ticketing System API")

app.include_router(auth.router)
app.include_router(ticket.router)
app.include_router(comment.router)
app.include_router(attachment.router)
app.include_router(dashboard.router)
app.include_router(activity.router)
app.include_router(user.router)


@app.get("/")
def read_root():
    return {"message": "Ticketing System API is running"}