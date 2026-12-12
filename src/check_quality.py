"""Reusable skill helper. Exit 2 for bad data, 0 for valid data."""
from pathlib import Path
import importlib.util,json,argparse
import pandas as pd
spec=importlib.util.spec_from_file_location("prepare",Path(__file__).with_name("01_prepare.py"))
prepare=importlib.util.module_from_spec(spec);spec.loader.exec_module(prepare)

def check(path):
    try:
        frame=pd.read_csv(path,dtype={"stop_id":str})
        prepare.validate_stations(frame)
        return {"status":"pass","rows":len(frame),"unique_station_ids":frame.stop_id.nunique(),
                "message":"Required schema, uniqueness, capacity, coordinates and category checks passed."}
    except Exception as e:
        return {"status":"rejected","error":str(e),"action":"Stop before merging. Correct the source or document the unresolved issue."}

if __name__ == "__main__":
    p=argparse.ArgumentParser();p.add_argument("stations");p.add_argument("--output",required=True);a=p.parse_args()
    result=check(a.stations);Path(a.output).parent.mkdir(parents=True,exist_ok=True)
    Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False));raise SystemExit(0 if result["status"]=="pass" else 2)
