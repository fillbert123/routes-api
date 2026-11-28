from fastapi import APIRouter

from .all_routes_by_line import router as all_routes_by_line_router
from .route_station import router as route_station_router
from .route_detail import router as route_detail_router
from .route_by_route_group_id import router as route_by_route_group_id_router
from .search_station_result import router as search_station_result_router

router = APIRouter()
router.include_router(all_routes_by_line_router)
router.include_router(route_station_router)
router.include_router(route_detail_router)
router.include_router(route_by_route_group_id_router)
router.include_router(search_station_result_router)
