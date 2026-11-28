from fastapi import APIRouter, Depends
from sqlalchemy import text
from service.database import get_db

router = APIRouter()


@router.get("/getRouteStation/{route_id}", tags=["v1"], deprecated=True)
def get_route_station(route_id: int, db=Depends(get_db)):
  sql = text("""
    SELECT 
      s.id station_id,
      s.name_en station_name,
      s.is_active station_is_active,
      ls2.code line_station_code,
      ls2.is_active line_station_is_active,
      rs.stop_sequence stop_sequence,
      l.color line_color,
      rg.code route_group_code
    FROM route r
    JOIN route_station rs ON rs.route_id = r.id
    JOIN line_station ls ON ls.id = rs.line_station_id
    JOIN station s ON s.id = ls.station_id
    JOIN line_station ls2 ON ls2.station_id = s.id
    JOIN line l ON l.id = ls2.line_id
    JOIN route_group rg ON rg.id = ls2.route_group_id
    WHERE r.id = :route_id 
    ORDER BY rs.stop_sequence, rg.id;
  """)
  result = [row._asdict() for row in db.execute(sql, {"route_id": route_id})]
  grouped = {}
  for row in result:
    key = (row["station_id"], row["station_name"], row["stop_sequence"])
    if key not in grouped:
      grouped[key] = {
        "station_id": row["station_id"],
        "station_name": row["station_name"],
        "station_is_active": row["station_is_active"],
        "stop_sequence": row["stop_sequence"],
        "interchanges": []
      }
    grouped[key]["interchanges"].append({
      "line_color": row["line_color"],
      "line_station_code": row["line_station_code"],
      "line_station_is_active": row["line_station_is_active"],
      "route_group_code": row["route_group_code"]
    })
  data = list(grouped.values())
  return data
