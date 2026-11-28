from fastapi import APIRouter, Depends
from sqlalchemy import text
from service.database import get_db

router = APIRouter()


@router.get("/getRouteGroup/{routeGroupId}", tags=["v2"], deprecated=False)
def get_route_group(routeGroupId: int, db=Depends(get_db)):
  sql = text("""
    SELECT
      rg.id AS route_group_id,
      rg.name AS route_group_name,
      rg.code AS route_group_code,
      l.color AS route_group_color,
      r.is_active AS route_group_is_active,
      r.id AS route_id,
      s.name_en AS route_current_terminus_start_name,
      s.abbreviation AS route_current_terminus_start_abbr,
      s2.name_en AS route_current_terminus_end_name,
      s2.abbreviation AS route_current_terminus_end_abbr,
      s3.name_en AS route_complete_terminus_start_name,
      s3.abbreviation AS route_complete_terminus_start_abbr,
      s4.name_en AS route_complete_terminus_end_name,
      s4.abbreviation AS route_complete_terminus_end_abbr,
      s5.name_en AS route_via_name,
      s5.abbreviation AS route_via_abbr
    FROM ROUTE r
    LEFT JOIN ROUTE_GROUP rg ON rg.id = r.route_group_id
    LEFT JOIN LINE l ON l.id = rg.line_id
    LEFT JOIN LINE_STATION ls ON ls.id = r.start_station_id
    LEFT JOIN STATION s ON s.id = ls.station_id
    LEFT JOIN LINE_STATION ls2 ON ls2.id = r.end_station_id
    LEFT JOIN STATION s2 ON s2.id = ls2.station_id
    LEFT JOIN LINE_STATION ls3 ON ls3.id = r.complete_start_station_id
    LEFT JOIN STATION s3 ON s3.id = ls3.station_id
    LEFT JOIN LINE_STATION ls4 ON ls4.id = r.complete_end_station_id
    LEFT JOIN STATION s4 ON s4.id = ls4.station_id
    LEFT JOIN LINE_STATION ls5 ON ls5.id = r.via_station_id
    LEFT JOIN STATION s5 ON s5.id = ls5.station_id
    WHERE rg.id = :routeGroupId
    ORDER BY r.id ASC;
  """)

  result = [row._asdict() for row in db.execute(sql, {"routeGroupId": routeGroupId})]
  grouped = {}
  for row in result:
    route_group_key = row["route_group_id"]
    if route_group_key not in grouped:
      grouped[route_group_key] = {
        "id": row["route_group_id"],
        "name": row["route_group_name"],
        "code": row["route_group_code"],
        "color": row["route_group_color"],
        "isActive": row["route_group_is_active"],
        "route": []
      }
    routeData = {
      "id": row["route_id"],
      "currentTerminus": {
        "start": {
          "name": row["route_current_terminus_start_name"],
          "abbr": row["route_current_terminus_start_abbr"]
        },
        "end": {
          "name": row["route_current_terminus_end_name"],
          "abbr": row["route_current_terminus_end_abbr"]
        }
      },
      "completeTerminus": {
        "start": {
          "name": row["route_complete_terminus_start_name"],
          "abbr": row["route_complete_terminus_start_abbr"]
        },
        "end": {
          "name": row["route_complete_terminus_end_name"],
          "abbr": row["route_complete_terminus_end_abbr"]
        }
      }
    }
    if row["route_via_name"] is not None:
      routeData["via"] = {
        "name": row["route_via_name"],
        "abbr": row["route_via_abbr"]
      }
    if routeGroupId == 6:
      if row["route_id"] == 11:
        routeData["loopDirection"] = {
          "name": "clockwise",
          "abbr": "CW"
        }
      if row["route_id"] == 12:
        routeData["loopDirection"] = {
          "name": "anticlockwise",
          "abbr": "ACW"
        }
    grouped[route_group_key]["route"].append(routeData)
  for group in grouped.values():
    if group["route"]:
      group["route"].append(group["route"].pop(0))

  return next(iter(grouped.values()))
