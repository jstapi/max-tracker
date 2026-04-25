from fastapi import APIRouter
from app.api.endpoints import session, cta, active, stats, extras

router = APIRouter()

router.include_router(session.router, prefix="/sessions", tags=["sessions"])
router.include_router(cta.router, prefix="/cta", tags=["cta"])
router.include_router(active.router, prefix="/active", tags=["active"])
router.include_router(stats.router, prefix="/stats", tags=["stats"])
router.include_router(extras.router, prefix="/extras", tags=["extras"])