import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.router import router
from app.database import engine
from app.services.cleanup_service import start_cleanup_task, stop_cleanup_task

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: background cleanup task
    task = await start_cleanup_task()
    yield
    # Shutdown: cancel task and close DB connections
    await stop_cleanup_task(task)
    await engine.dispose()

app = FastAPI(title="Activity Tracking API", lifespan=lifespan)
app.include_router(router)

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})