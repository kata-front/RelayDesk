from app.api.ticket import router as ticket_router
from fastapi import FastAPI

app = FastAPI()

app.include_router(ticket_router)
