"""Fetch only CC0 Poly Haven scans, verify their published sizes and prepare local UE textures."""
from pathlib import Path
import sys, requests, io, concurrent.futures, time

cache=Path(__file__).resolve().parents[2]/"MyProject/Saved/Strip76"
cache.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(cache/"lib"))
from PIL import Image, ImageOps

scans = dict(Road="asphalt_02",Lot="worn_asphalt",Walk="brushed_concrete",Stone="red_sandstone_wall",
             Plaster="white_plaster_02",Marble="terrazzo_tiles",Rock="rocky_terrain_02",
             Sand="rocky_trail_02",Metal="painted_metal_shutter",Bark="bark_willow_02")

def get(url):
    for i in range(3):
        try:
            r=requests.get(url,headers={"User-Agent":"Strip76 environment asset preparation"},timeout=45)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if i==2: raise
            time.sleep(i+1)

def prepare(pair):
    key,slug=pair
    maps={"D":"Diffuse","N":"nor_dx","R":"Rough"}
    res="2k" if key in ("Road","Walk","Stone","Plaster","Lot","Sand","Rock") else "1k"
    info=None
    for channel,kind in maps.items():
        path=cache/f"T_{key}_{channel}.png"
        if path.exists(): continue
        if info is None: info=get("https://api.polyhaven.com/files/"+slug).json()
        data=info[kind][res]["jpg"]
        assert data["url"].startswith("https://dl.polyhaven.org/")
        raw=get(data["url"]).content
        assert len(raw)==data["size"]
        im=Image.open(io.BytesIO(raw)).convert("RGB")
        if channel=="R":
            im=ImageOps.grayscale(im).convert("RGB")
        im.save(path,compress_level=2)
        print(key,kind,im.size,flush=True)

if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        jobs={pool.submit(prepare,pair):pair for pair in scans.items()}
        for job in concurrent.futures.as_completed(jobs):
            if job.exception(): print("Failed",jobs[job],job.exception())
