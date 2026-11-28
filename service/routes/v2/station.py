from fastapi import APIRouter, Depends
from sqlalchemy import text
from service.database import get_db

router = APIRouter()


@router.get("/getStation/{stationId}", tags=["v2"], deprecated=False)
def get_station(stationId: int, db=Depends(get_db)):
  sqlGetStation = ""
  SPECIAL_LRT_STATION_ID = {104, 193, 194, 195, 196}
  SPECIAL_LRT_ROUTE_GROUP_ID = 13
  if(stationId in SPECIAL_LRT_STATION_ID):
    sqlGetStation = text("""
      SELECT DISTINCT ON (s2.id)
        s.id AS station_id,
        s.name_en AS station_name,
        s.name_zh station_name_zh,
        s.name_ta station_name_ta,
        s.abbreviation AS station_abbr,
        s.is_active AS station_is_active,
        l.id AS line_id,
        l.name AS line_name,
        l.code AS line_code,
        l.color AS line_color,
        l.is_active AS line_is_active,
        rg.id AS route_group_id,
        rg.name AS route_group_name,
        rg.code AS route_group_code,
        ls.is_active AS route_is_active,
        rs.route_id AS route_id,
        s.id AS current_station_id,
        s.name_en AS current_station_name,
        ls.code AS current_station_code,
        s2.id AS next_station_id,
        s2.name_en AS next_station_name,
        ls2.code AS next_station_code,
        s3.id AS end_station_id,
        s3.name_en AS end_station_name,
        ls3.code AS end_station_code
      FROM station s 
      JOIN line_station ls ON ls.station_id = s.id
      JOIN line l ON l.id = ls.line_id
      JOIN route_group rg ON rg.id = ls.route_group_id
      JOIN route_station rs ON rs.line_station_id = ls.id
      JOIN route_station rs2 ON rs2.stop_sequence = rs.stop_sequence + 1 AND rs2.route_id = rs.route_id
      JOIN line_station ls2 ON ls2.id = rs2.line_station_id
      JOIN station s2 ON s2.id = ls2.station_id
      JOIN route r ON r.id = rs2.route_id
      JOIN line_station ls3 ON ls3.id = r.end_station_id
      JOIN station s3 ON s3.id = ls3.station_id
      WHERE s.id = :stationId AND rs.is_active = true
      ORDER BY s2.id, rs.stop_sequence DESC;
    """)
  else:
    sqlGetStation = text("""
      SELECT DISTINCT ON (rs.route_id)
        s.id AS station_id,
        s.name_en AS station_name,
        s.name_zh station_name_zh,
        s.name_ta station_name_ta,
        s.abbreviation AS station_abbr,
        s.is_active AS station_is_active,
        l.id AS line_id,
        l.name AS line_name,
        l.code AS line_code,
        l.color AS line_color,
        l.is_active AS line_is_active,
        rg.id AS route_group_id,
        rg.name AS route_group_name,
        rg.code AS route_group_code,
        ls.is_active AS route_is_active,
        rs.route_id AS route_id,
        s.id AS current_station_id,
        s.name_en AS current_station_name,
        ls.code AS current_station_code,
        s2.id AS next_station_id,
        s2.name_en AS next_station_name,
        ls2.code AS next_station_code,
        s3.id AS end_station_id,
        s3.name_en AS end_station_name,
        ls3.code AS end_station_code
      FROM station s 
        JOIN line_station ls ON ls.station_id = s.id
        JOIN line l ON l.id = ls.line_id
        JOIN route_group rg ON rg.id = ls.route_group_id
        JOIN route_station rs ON rs.line_station_id = ls.id
        JOIN route_station rs2 ON rs2.stop_sequence = rs.stop_sequence + 1 AND rs2.route_id = rs.route_id
        JOIN line_station ls2 ON ls2.id = rs2.line_station_id
        JOIN station s2 ON s2.id = ls2.station_id
        JOIN route r ON r.id = rs2.route_id
        JOIN line_station ls3 ON ls3.id = r.end_station_id
        JOIN station s3 ON s3.id = ls3.station_id
      where s.id = :stationId AND rs.is_active = true
      ORDER BY rs.route_id, rs.stop_sequence DESC;
    """)

  resultGetStation = [row._asdict() for row in db.execute(sqlGetStation, {"stationId": stationId})]
  grouped = {}
  for row in resultGetStation:
    station_key = row["station_id"]
    if station_key not in grouped:
      grouped[station_key] = {
        "id": row["station_id"],
        "name": row["station_name"],
        "nameAlt": {
          "zh": row["station_name_zh"],
          "ta": row["station_name_ta"]
        },
        "abbr": row["station_abbr"],
        "isActive": row["station_is_active"],
        "line": {}
      }
    line_key = row["line_id"]
    if line_key not in grouped[station_key]["line"]:
      grouped[station_key]["line"][line_key] = {
        "id": row["line_id"],
        "name": row["line_name"],
        "code": row["line_code"],
        "color": row["line_color"],
        "isActive": row["line_is_active"],
        "routeGroup": {}
      }
    route_group_key = row["route_group_id"]
    if(route_group_key) not in grouped[station_key]["line"][line_key]["routeGroup"]:
      grouped[station_key]["line"][line_key]["routeGroup"][route_group_key] = {
        "id": row["route_group_id"],
        "name": row["route_group_name"],
        "code": row["route_group_code"],
        "isActive": row["route_is_active"],
        "currentStation": {
          "id": row["current_station_id"],
          "name": row["current_station_name"],
          "code": row["current_station_code"]
        },
      }
    
    LOOP_ROUTE_GROUP_ID = {6, 14, 15, 16, 17}
    if(route_group_key in LOOP_ROUTE_GROUP_ID):
      if(route_group_key == 6):
        if("previousStation" not in grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]):
          grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]["previousStation"] = {
            "id": row["next_station_id"],
            "name": row["next_station_name"],
            "code": row["next_station_code"],
            "terminus": {
              "id": [row["end_station_id"]],
              "name": [row["end_station_name"]]
            }
          }
        elif("nextStation" not in grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]):
          grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]["nextStation"] = {
            "id": row["next_station_id"],
            "name": row["next_station_name"],
            "code": row["next_station_code"],
            "terminus": {
              "id": [row["end_station_id"]],
              "name": [row["end_station_name"]]
            }
          }
      else:
        if("nextStation" not in grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]):
          grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]["nextStation"] = {
            "id": row["next_station_id"],
            "name": row["next_station_name"],
            "code": row["next_station_code"],
            "terminus": {
              "id": [row["end_station_id"]],
              "name": [row["end_station_name"]]
            }
          }
        elif("previousStation" not in grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]):
          grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]["previousStation"] = {
            "id": row["next_station_id"],
            "name": row["next_station_name"],
            "code": row["next_station_code"],
            "terminus": {
              "id": [row["end_station_id"]],
              "name": [row["end_station_name"]]
            }
          }
    elif(route_group_key != SPECIAL_LRT_ROUTE_GROUP_ID):
      sqlGetRouteGroupTerminus = text("""
        SELECT
          s.id AS terminus_id,
          s.name_en AS terminus_name,
          s2.id AS complete_terminus_id,
          s2.name_en AS complete_terminus_name
        FROM ROUTE_GROUP rg
        JOIN ROUTE r ON r.route_group_id = rg.id
        JOIN LINE_STATION ls ON ls.id = r.start_station_id
        JOIN STATION s ON s.id = ls.station_id
        JOIN LINE_STATION ls2 ON ls2.id = r.complete_start_station_id
        JOIN STATION s2 ON s2.id = ls2.station_id
        WHERE rg.id = :routeGroupId
        ORDER BY r.id ASC;
      """)

      resultRouteGroupTerminus = [row._asdict() for row in db.execute(sqlGetRouteGroupTerminus, {"routeGroupId": row["route_group_id"]})]
      startTerminus = resultRouteGroupTerminus[0]
      if(row["end_station_id"] == startTerminus['terminus_id']):
        grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]["previousStation"] = {
          "id": row["next_station_id"],
          "name": row["next_station_name"],
          "code": row["next_station_code"],
          "terminus": {
            "id": [startTerminus['terminus_id']],
            "name": [startTerminus['terminus_name']]
          }
        }

      endTerminus = resultRouteGroupTerminus[1]
      if(row["end_station_id"] == endTerminus['terminus_id']):
        grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]["nextStation"] = {
          "id": row["next_station_id"],
          "name": row["next_station_name"],
          "code": row["next_station_code"],
          "terminus": {
            "id": [endTerminus['terminus_id']],
            "name": [endTerminus['terminus_name']]
          }
        }
        
      branchTerminus = {}
      if(len(resultRouteGroupTerminus) == 3):
        branchTerminus = resultRouteGroupTerminus[2]
        if(row["end_station_id"] == branchTerminus['terminus_id']):
          grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]["branchStation"] = {
            "id": row["next_station_id"],
            "name": row["next_station_name"],
            "code": row["next_station_code"],
            "terminus": {
              "id": [branchTerminus['terminus_id']],
              "name": [branchTerminus['terminus_name']]
            }
          }
    else:
      REVERSE_FIGURE_STATION_ID = {196, 197, 198, 199, 200, 201, 202, 203}
      if(station_key in REVERSE_FIGURE_STATION_ID):
        if("nextStation" not in grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]):
          grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]["nextStation"] = {
            "id": row["next_station_id"],
            "name": row["next_station_name"],
            "code": row["next_station_code"],
            "terminus": {
              "id": [row["end_station_id"]],
              "name": [row["end_station_name"]]
            }
          }
        elif("previousStation" not in grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]):
          grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]["previousStation"] = {
            "id": row["next_station_id"],
            "name": row["next_station_name"],
            "code": row["next_station_code"],
            "terminus": {
              "id": [row["end_station_id"]],
              "name": [row["end_station_name"]]
            }
          }
      else:
        if("previousStation" not in grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]):
          grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]["previousStation"] = {
            "id": row["next_station_id"],
            "name": row["next_station_name"],
            "code": row["next_station_code"],
            "terminus": {
              "id": [row["end_station_id"]],
              "name": [row["end_station_name"]]
            }
          }
        elif("nextStation" not in grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]):
          grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]["nextStation"] = {
            "id": row["next_station_id"],
            "name": row["next_station_name"],
            "code": row["next_station_code"],
            "terminus": {
              "id": [row["end_station_id"]],
              "name": [row["end_station_name"]]
            }
          }
        elif("branchStation" not in grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]):
          grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]["branchStation"] = {
            "id": row["next_station_id"],
            "name": row["next_station_name"],
            "code": row["next_station_code"],
            "terminus": {
              "id": [row["end_station_id"]],
              "name": [row["end_station_name"]]
            }
          }

    root_route_group = grouped[station_key]["line"][line_key]["routeGroup"]
    if("branchStation" in root_route_group[route_group_key]):
      if("nextStation" in root_route_group[route_group_key]):
        if(root_route_group[route_group_key]["nextStation"]["id"] == root_route_group[route_group_key]["branchStation"]["id"]):
          root_route_group[route_group_key]["nextStation"]["terminus"]["id"].append(root_route_group[route_group_key]["branchStation"]["terminus"]["id"][0])
          root_route_group[route_group_key]["nextStation"]["terminus"]["name"].append(root_route_group[route_group_key]["branchStation"]["terminus"]["name"][0])
          root_route_group[route_group_key].pop("branchStation", None)
      elif("previousStation" in root_route_group[route_group_key]):
        if(root_route_group[route_group_key]["previousStation"]["id"] == root_route_group[route_group_key]["branchStation"]["id"]):
          root_route_group[route_group_key]["previousStation"]["terminus"]["id"].append(root_route_group[route_group_key]["branchStation"]["terminus"]["id"][0])
          root_route_group[route_group_key]["previousStation"]["terminus"]["name"].append(root_route_group[route_group_key]["branchStation"]["terminus"]["name"][0])
          root_route_group[route_group_key].pop("branchStation", None)
    if("nextStation" in root_route_group[route_group_key] and "previousStation" in root_route_group[route_group_key]):
      if(root_route_group[route_group_key]["nextStation"]["id"] == root_route_group[route_group_key]["previousStation"]["id"]):
        if(root_route_group[route_group_key]["nextStation"]["terminus"]["id"] != root_route_group[route_group_key]["previousStation"]["terminus"]["id"]):
          root_route_group[route_group_key]["nextStation"]["terminus"]["id"].append(root_route_group[route_group_key]["previousStation"]["terminus"]["id"][0])
          root_route_group[route_group_key]["nextStation"]["terminus"]["name"].append(root_route_group[route_group_key]["previousStation"]["terminus"]["name"][0])
        root_route_group[route_group_key].pop("previousStation", None)
    
    route_group = grouped[station_key]["line"][line_key]["routeGroup"][route_group_key]
    if("nextStation" in route_group and "branchStation" in route_group and "previousStation" not in route_group):
      route_group["previousStation"] = route_group["nextStation"]
      route_group["nextStation"] = route_group["branchStation"]
      route_group.pop("branchStation", None)
    
    if(station_key == 178 and "nextStation" in route_group and "branchStation" not in route_group and "previousStation" not in route_group):
      route_group["previousStation"] = route_group["nextStation"]
      route_group.pop("nextStation", None)  
  for station in grouped.values():
    station["line"] = [
      {
        **line,
        "routeGroup": list(line.get("routeGroup", {}).values())
      }
      for line in station.get("line", {}).values()
    ]
  return next(iter(grouped.values()))
