from fastapi import APIRouter, Depends
from sqlalchemy import text
from service.database import get_db

router = APIRouter()


@router.get("/getAllLine", tags=["v2"], deprecated=False)
def get_all_line(db=Depends(get_db)):
  sql = text("""
    SELECT 
      l.id AS line_id,
      l.name AS line_name,
      l.code AS line_code,
      l.color AS line_color,
      l.is_active AS line_is_active,
      rg.id AS route_group_id,
      rg.name AS route_group_name,
      rg.code AS route_group_code,
      s.name_en AS route_group_terminus,
      s2.name_en AS route_group_via
    FROM LINE l
    LEFT JOIN ROUTE_GROUP rg ON rg.line_id = l.id
    LEFT JOIN ROUTE r ON r.route_group_id = rg.id
    LEFT JOIN LINE_STATION ls ON ls.id = r.start_station_id
    LEFT JOIN STATION s ON s.id = ls.station_id
    LEFT JOIN LINE_STATION ls2 ON ls2.id = r.via_station_id
    LEFT JOIN STATION s2 ON s2.id = ls2.station_id
    ORDER BY r.id ASC;
  """)

  result = [row._asdict() for row in db.execute(sql)]
  grouped = {}
  for row in result:
    line_key = row["line_id"]
    if line_key not in grouped:
      grouped[line_key] = {
        "id": row["line_id"],
        "name": row["line_name"],
        "code": row["line_code"],
        "color": row["line_color"],
        "isActive": row["line_is_active"],
        "routeGroup": {}
      }
    route_group_key = row["route_group_id"]
    if route_group_key not in grouped[line_key]["routeGroup"]:
      grouped[line_key]["routeGroup"][route_group_key] = {
        "id": row["route_group_id"],
        "name": row["route_group_name"],
        "code": row["route_group_code"],
        "terminus": []
      }
    grouped[line_key]["routeGroup"][route_group_key]["terminus"].append(row["route_group_terminus"])
    if row["route_group_via"] is not None:
      if "via" not in grouped[line_key]["routeGroup"][route_group_key]:
        grouped[line_key]["routeGroup"][route_group_key]["via"] = []
      grouped[line_key]["routeGroup"][route_group_key]["via"].append(row["route_group_via"])
  for line in grouped.values():
    line["routeGroup"] = list(line["routeGroup"].values())
  return list(grouped.values())
