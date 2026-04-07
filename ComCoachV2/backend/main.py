from fastapi import APIRouter, FastAPI

from backend.database import Base, engine
from backend import models  # noqa: F401
from backend.routes.admin import router as admin_router
from backend.routes.dashboard import router as dashboard_router
from backend.routes.participant import router as participant_router
from backend.routes.trainer import router as trainer_router

app = FastAPI(title="ComCoach Backend")

app.include_router(trainer_router)
app.include_router(participant_router)
app.include_router(dashboard_router)
app.include_router(admin_router)

api_router = APIRouter(prefix="/api")
api_router.include_router(trainer_router)
api_router.include_router(participant_router)
api_router.include_router(dashboard_router)
api_router.include_router(admin_router)
app.include_router(api_router)


@app.on_event("startup")
def create_tables() -> None:
    Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "ComCoach Backend Running"}
