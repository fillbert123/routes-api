from fastapi import APIRouter, Depends
from sqlalchemy import text
from service.database import get_db

router = APIRouter()


@router.get("/getAllRoutesByLine", tags=["v1"], deprecated=True)
def get_all_routes_by_line(db=Depends(get_db)):
  sql = text("""
    SELECT 
      l.code line_code, 
      l.name line_name, 
      l.color line_color, 
      l.is_active line_is_active, 
      rg.id route_group_id, 
      rg.name route_group_name, 
      rg.code route_group_code, 
      r.is_active route_is_active, 
      s1.name_en route_start_station_name, 
      s2.name_en route_end_station_name, 
      s3.name_en route_via_station_name
    FROM line l
    LEFT JOIN route_group rg ON l.id = rg.line_id
    LEFT JOIN route r ON rg.id = r.route_group_id
    LEFT JOIN line_station ls1 ON ls1.id = r.start_station_id
    LEFT JOIN station s1 ON s1.id = ls1.station_id
    LEFT JOIN line_station ls2 ON ls2.id = r.end_station_id
    LEFT JOIN station s2 ON s2.id = ls2.station_id
    LEFT JOIN line_station ls3 ON ls3.id = r.via_station_id
    LEFT JOIN station s3 ON s3.id = ls3.station_id
    ORDER BY r.id;
  """)

  result = [row._asdict() for row in db.execute(sql)]
  grouped = {}

  for row in result:
    line_key = (row["line_code"], row["line_name"], row["line_color"], row["line_is_active"])
    if line_key not in grouped:
      grouped[line_key] = {
        "line_code": row["line_code"],
        "line_name": row["line_name"],
        "line_color": row["line_color"],
        "line_is_active": row["line_is_active"],
        "route_groups": {}
      }
    line = grouped[line_key]
    group_key = (row["route_group_id"])
    if group_key not in line["route_groups"]:
      line["route_groups"][group_key] = {
        "route_group_id": row["route_group_id"],
        "route_group_name": row["route_group_name"],
        "route_group_code": row["route_group_code"],
        "route_is_active": row["route_is_active"],
        "routes": []
      }
    route_group = line["route_groups"][group_key]
    route_group["routes"].append({
      "route_start_station_name": row["route_start_station_name"],
      "route_end_station_name": row["route_end_station_name"],
      "route_via_station_name": row["route_via_station_name"]
    })
  data = []
  for line in grouped.values():
    line["route_groups"] = list(line["route_groups"].values())
    data.append(line)
  return data
