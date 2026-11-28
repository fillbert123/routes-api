from fastapi import APIRouter, Depends
from sqlalchemy import text
from service.database import get_db

router = APIRouter()


@router.get("/getRoute/{routeId}", tags=["v2"], deprecated=False)
def get_route(routeId: int, db=Depends(get_db)):
  sql = text("""
    SELECT 
      r.id AS route_id,
      r.is_active AS route_is_active,
      rs.stop_sequence AS station_stop_sequence,
      s.id AS station_id,
      s.name_en AS station_name,
      ls.id AS current_station_id,
      ls.code AS current_station_code,
      ls.is_active AS current_station_is_active,
      ls2.id AS station_interchange_id,
      rg.code AS station_interchange_code,
      ls2.code AS station_interchange_station_code,
      l.color AS station_interchange_color,
      ls2.is_active AS station_interchange_is_active
    FROM route r
    JOIN route_station rs ON rs.route_id = r.id
    JOIN line_station ls ON ls.id = rs.line_station_id
    JOIN station s ON s.id = ls.station_id
    JOIN line_station ls2 ON ls2.station_id = s.id
    JOIN line l ON l.id = ls2.line_id
    JOIN route_group rg ON rg.id = ls2.route_group_id
    WHERE r.id = :routeId AND rs.is_active = true
    ORDER BY rs.stop_sequence, rg.id;
  """)
  result = [row._asdict() for row in db.execute(sql, {"routeId": routeId})]
  grouped = {}
  for row in result:
    route_key = row["route_id"]
    if route_key not in grouped:
      grouped[route_key] = {
        "id": row["route_id"],
        "isActive": row["route_is_active"],
        "station": {}
      }
    station_key = row["station_stop_sequence"]
    if station_key not in grouped[route_key]["station"]:
      grouped[route_key]["station"][station_key] = {
        "id": row["station_id"],
        "name": row["station_name"],
        "code": row["current_station_code"],
        "isActive": row["current_station_is_active"],
        "interchange": []
      }
    if row["current_station_id"] != row["station_interchange_id"]:
      grouped[route_key]["station"][station_key]["interchange"].append({
        "id": row["station_interchange_id"],
        "code": row["station_interchange_code"],
        "color": row["station_interchange_color"],
        "isActive": row["station_interchange_is_active"]
      })

  for route in grouped.values():
    route["station"] = list(route.get("station", {}).values())
  
  return next(iter(grouped.values()))
