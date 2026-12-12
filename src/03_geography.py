"""Convert the official TWD97 district boundary layer to WGS84 for offline maps."""
from pathlib import Path
import io, json, zipfile
import pandas as pd
import numpy as np
import shapefile
from pyproj import CRS, Transformer
from matplotlib.path import Path as PolygonPath

ROOT = Path(__file__).resolve().parents[1]

def main():
    with zipfile.ZipFile(ROOT / "data/raw/taipei_districts.zip") as z:
        stem = next(n[:-4] for n in z.namelist() if n.endswith(".shp"))
        reader = shapefile.Reader(shp=io.BytesIO(z.read(stem+".shp")),
            shx=io.BytesIO(z.read(stem+".shx")), dbf=io.BytesIO(z.read(stem+".dbf")), encoding="utf-8")
        transform = Transformer.from_crs(CRS.from_wkt(z.read(stem+".prj").decode()), "EPSG:4326", always_xy=True)
        features = []
        for sr in reader.iterShapeRecords():
            geom = sr.shape.__geo_interface__
            polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
            converted=[]
            for rings in polys:
                newrings=[]
                for ring in rings:
                    x,y=zip(*ring);lon,lat=transform.transform(x,y)
                    newrings.append([[round(a,7),round(b,7)] for a,b in zip(lon,lat)])
                converted.append(newrings)
            features.append({"type":"Feature","properties":{"district":sr.record.as_dict()["TNAME"]},
                "geometry":{"type":"MultiPolygon","coordinates":converted}})
    geo={"type":"FeatureCollection","features":features,
         "source":"臺北市政府民政局，臺北市區界圖_20220915；TWD97 轉 WGS84"}
    out=ROOT / "data/processed"
    (out / "district_boundaries.json").write_text(json.dumps(geo,ensure_ascii=False),encoding="utf-8")
    for name in ["stations.csv","station_summary.csv"]:
        df=pd.read_csv(out / name,dtype={"stop_id":str})
        points=df[["longitude","latitude"]].to_numpy(dtype=float)
        district=np.repeat("未配對行政區",len(df)).astype(object)
        for f in features:
            inside=np.zeros(len(df),dtype=bool)
            for rings in f["geometry"]["coordinates"]:
                this=PolygonPath(rings[0]).contains_points(points)
                for hole in rings[1:]: this &= ~PolygonPath(hole).contains_points(points)
                inside |= this
            district[inside]=f["properties"]["district"]
        df["district"]=district
        df.to_csv(out / name,index=False,encoding="utf-8-sig")
    print("Converted 12 official district boundaries; retained unassigned points for audit.")

if __name__ == "__main__": main()
