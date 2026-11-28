from collections import defaultdict
import heapq

from fastapi import APIRouter, Depends
from sqlalchemy import text
from service.database import get_db

router = APIRouter()

INF = float("inf")


@router.get("/getDirection", tags=["v2"], deprecated=False)
def get_direction(stationStartId: int, stationEndId: int, db=Depends(get_db)):
  sqlGetLineStation = text("""
    SELECT
      s.id AS station_id,
      ls.id AS line_station_id
    FROM line_station ls
    JOIN station s ON s.id = ls.station_id
    WHERE s.id = :stationStartId OR s.id = :stationEndId
  """)
  resultGetLineStation = [row._asdict() for row in db.execute(sqlGetLineStation, {"stationStartId": stationStartId, "stationEndId": stationEndId})]

  grouped = defaultdict(list)
  for row in resultGetLineStation:
    grouped[row["station_id"]].append(
      row["line_station_id"]
    )

  sqlGetDirection = text("""
    SELECT
      c.*
    FROM connection c
  """)
  resultGetDirection = [row._asdict() for row in db.execute(sqlGetDirection)]

  graph = defaultdict(list)
  for row in resultGetDirection:
    graph[row["start_line_station_id"]].append(
        (row["end_line_station_id"], row["id"], row["duration"])
    )
    graph[row["end_line_station_id"]].append(
        (row["start_line_station_id"], row["id"], row["duration"])
    )

  startNodes = grouped[stationStartId]
  endNodes = grouped[stationEndId]
  routingResult = dijkstra(graph, startNodes, endNodes)

  lineStationIdList = [step["lineStationId"] for step in routingResult["path"]]

  sqlGetRoutingDetail = text("""
    SELECT 
      ls.id AS line_station_id, 
      ls.code AS line_station_code,
      ls.is_active AS line_station_is_active,
      s.id AS station_id,
      s.name_en AS station_name,
      l.name AS line_name,
      l.color AS line_color, 
      rg.code AS route_group_code, 
      rg.name AS route_group_name
    FROM line_station ls
    JOIN station s ON s.id = ls.station_id
    JOIN line l ON l.id = ls.line_id
    JOIN route_group rg ON rg.id = ls.route_group_id
    WHERE ls.id = ANY(:lineStationIdList);  
  """)
  resultGetRoutingDetail = {row.line_station_id: row._asdict() for row in db.execute(sqlGetRoutingDetail, {"lineStationIdList": lineStationIdList})}

  for step in routingResult["path"]:
    detail = resultGetRoutingDetail.get(step["lineStationId"])
    if detail:
      step.update(detail)

  totalStation = routingResult["totalStation"]
  for i, row in enumerate(routingResult["path"]):
    if i != 0:
      prevRow = routingResult["path"][i-1]
      if row['station_id'] == prevRow['stationId']:
        row['prevLineColor'] = 'white'
        routingResult["totalTransfer"] = routingResult["totalTransfer"] + 1
      else:
        row['prevLineColor'] = row['line_color']
    if i != totalStation - 1:
      nextRow = routingResult["path"][i+1]
      if row['station_id'] == nextRow['station_id']:
        row['nextLineColor'] = 'white'
      else:
        row['nextLineColor'] = row['line_color']
    row['lineStationId'] = row.pop('line_station_id')
    row['code'] = row.pop('line_station_code')
    row['isActive'] = row.pop('line_station_is_active')
    row['stationId'] = row.pop('station_id')
    row['name'] = row.pop('station_name')
    row['lineName'] = row.pop('line_name')
    row['routeGroupCode'] = row.pop('route_group_code')
    row['routeGroupName'] = row.pop('route_group_name')
    row.pop('line_color')

  return routingResult

def dijkstra(
  graph: dict[int, list[tuple[int, int]]],
  start_nodes: list[int],
  end_nodes: list[int],
):
  duration = {}
  previous = {}
  previous_edge = {}
  pq = []
  end_set = set(end_nodes)
  for start in start_nodes:
    duration[start] = 0
    heapq.heappush(pq, (0, start))
  while pq:
    current_duration, current = heapq.heappop(pq)
    if current_duration > duration[current]:
      continue
    if current in end_set:
      route = []
      node = current
      while True:
        route.append({
          "lineStationId": node,
          "edgeId": previous_edge.get(node),
          "cumulativeDuration": duration[node],
        })
        if node not in previous:
          break
        node = previous[node]
      route.reverse()
      route = duplicate_station_on_pattern(route)
      return {
        "totalDuration": current_duration,
        "totalStation": len(route),
        "totalTransfer": 0,
        "path": route
      }
    for neighbor, edge_id, weight in graph.get(current, []):
      new_duration = current_duration + weight
      if new_duration < duration.get(neighbor, INF):
        duration[neighbor] = new_duration
        previous[neighbor] = current
        previous_edge[neighbor] = edge_id
        heapq.heappush(
          pq,
          (new_duration, neighbor),
        )
  return None
def duplicate_station_on_pattern(path):
  result = []
  duplicated = False
  for i, item in enumerate(path):
    new_item = item.copy()
    if duplicated:
      new_item["cumulativeDuration"] += 5
    result.append(new_item)
    is_forward_pattern = (
      i > 0
      and i < len(path) - 1
      and path[i - 1]["lineStationId"] == 116
      and item["lineStationId"] == 86
      and path[i + 1]["lineStationId"] == 85
    )
    is_reverse_pattern = (
      i > 0
      and i < len(path) - 1
      and path[i - 1]["lineStationId"] == 85
      and item["lineStationId"] == 86
      and path[i + 1]["lineStationId"] == 116
    )
    if is_forward_pattern or is_reverse_pattern:
      duplicated_item = item.copy()
      duplicated_item["cumulativeDuration"] += 5
      result.append(duplicated_item)
      duplicated = True
  return result
