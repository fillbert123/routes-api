from fastapi import APIRouter, Depends
from sqlalchemy import text
from service.database import get_db

router = APIRouter()


@router.get("/getRouteByRouteGroupId/{route_group_id}", tags=["v1"], deprecated=True)
def get_route_by_route_group_id(route_group_id: int, db=Depends(get_db)):
  sql = text("""
    SELECT
      r.id route_id,
      r.route_group_id route_group_id,
      s1.name_en start_station_name,
      s2.name_en end_station_name,
	    s3.name_en complete_start_station_name,
	    s4.name_en complete_end_station_name
    FROM route r
    JOIN line_station ls1 ON ls1.id = r.start_station_id
    JOIN line_station ls2 ON ls2.id = r.end_station_id
	  JOIN line_station ls3 ON ls3.id = r.complete_start_station_id
	  JOIN line_station ls4 ON ls4.id = r.complete_end_station_id
    JOIN station s1 ON s1.id = ls1.station_id
    JOIN station s2 ON s2.id = ls2.station_id
	  JOIN station s3 ON s3.id = ls3.station_id
	  JOIN station s4 ON s4.id = ls4.station_id
    WHERE r.route_group_id = :route_group_id
    ORDER BY r.id;
  """)
  result = [row._asdict() for row in db.execute(sql, {"route_group_id": route_group_id})]
  data = result
  return data
