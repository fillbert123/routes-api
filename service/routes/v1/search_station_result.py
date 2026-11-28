from fastapi import APIRouter, Depends
from sqlalchemy import text
from service.database import get_db

router = APIRouter()


@router.get("/getSearchStationResult/{query}", tags=["v1"], deprecated=True)
def get_search_station_result(query: str, db=Depends(get_db)):
  sql = text("""             
    SELECT 
	    s.id station_id,
      s.name_en station_name,
      ls.code line_code,
      l.color line_color
    FROM station s
    JOIN line_station ls ON ls.station_id = s.id
    JOIN line l ON l.id = ls.line_id
    WHERE LOWER(s.name_en) LIKE LOWER(:query)
    ORDER BY l.id;
  """)
  result = [row._asdict() for row in db.execute(sql, {"query": '%' + query + '%'})]
  grouped = {}
  for row in result:
    key = (row["station_id"], row["station_name"])
    if key not in grouped:
      grouped[key] = {
        "station_id": row["station_id"],
        "station_name": row["station_name"],
        "interchanges": []
      }
    grouped[key]["interchanges"].append({
      "line_station_code": row["line_code"],
      "line_color": row["line_color"]
    })
  data = list(grouped.values())
  return data
