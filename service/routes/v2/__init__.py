from fastapi import APIRouter

from .all_line import router as all_line_router
from .route_group import router as route_group_router
from .route import router as route_router
from .station import router as station_router
from .search_result import router as search_result_router
from .direction import router as direction_router

router = APIRouter()
router.include_router(all_line_router)
router.include_router(route_group_router)
router.include_router(route_router)
router.include_router(station_router)
router.include_router(search_result_router)
router.include_router(direction_router)
