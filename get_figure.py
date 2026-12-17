"""Optional. Retrieve the published roof thumbnail and compare outlines locally."""
from pathlib import Path
from urllib.request import urlopen
import fitz,hashlib,json,io
import matplotlib.pyplot as plt
from PIL import Image
url='https://ghzrzyw.beijing.gov.cn/zhengwuxinxi/gzdt/sj/202603/P020260303628782793825.pdf'
src=Path('source/roof.pdf')
raw=src.read_bytes() if src.exists() else urlopen(url,timeout=120).read()
assert hashlib.sha256(raw).hexdigest()=='65c6c2fc863fb7c0c112ced85d3d918c5c1a9f55b7388fc7664a23c9908b04d3','Source changed. Check page and scale manually.'
d=fitz.open(stream=raw,filetype='pdf')
idx=next(item[0] for item in d[21].get_images() if item[2:4]==(853,334))
im=d.extract_image(idx)['image']
assert hashlib.sha256(im).hexdigest()=='fa4ad2af917eda194f5d7ce276c92230dbb5b80dca3d1db55617568d00c37bcf'
fig,ax=plt.subplots(figsize=(15,6))
ax.imshow(Image.open(io.BytesIO(im)))
for k,data in json.load(open('polygons.json')).items():
 ax.plot(*zip(*data['coordinates'][0]),label=k,lw=1.5)
ax.legend();ax.set_title('Beijing BMC Planning and Natural Resources, 2025 (29), p.20 Fig.2 | manual contours')
fig.savefig('outline_check.png',dpi=160,bbox_inches='tight')
