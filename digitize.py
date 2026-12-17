from pathlib import Path
import hashlib,io,fitz,numpy as np,pandas as pd
from PIL import Image
from urllib.request import urlopen
p=Path('source/haidian.pdf')
buf=p.read_bytes() if p.exists() else urlopen('https://www.hjgcjsxb.org.cn/cn/article/pdf/preview/10.12153/j.issn.1674-991X.20220426.pdf',timeout=80).read()
assert hashlib.sha256(buf).hexdigest()=='fb65bdbf8f39914adfa17fd6a73491fc6647457d35e721b22a98a819e0a9de42'
doc=fitz.open(stream=buf,filetype='pdf')
pic=doc.extract_image(next(obj[0] for obj in doc[4].get_images() if obj[2:4]==(3780,1692)))['image']
a=np.array(Image.open(io.BytesIO(pic)).convert('RGB'),float)
palette=np.array([[74,117,168],[176,76,74],[146,174,89],[116,91,146],[74,156,178],[255]*3])
rows=[]
for m in range(19):
 x=round(499+68.4*m)
 q=a[:574,x-7:x+8]
 classes=np.argmin(np.linalg.norm(q[:,:,None,:]-palette,axis=-1),axis=2)
 from scipy.ndimage import median_filter
 classes=median_filter(classes,size=(3,1))
 cuts=[579]+[np.median(574-np.argmax(classes[::-1]>i,axis=0)) for i in range(5)]
 heights=-np.diff(cuts)
 assert heights.min()>=0 and 90<heights.sum()<540
 rows.append([str(pd.Period('2020-09')+m),x]+cuts+list(heights/544*10000))
d=pd.DataFrame(rows,columns=['month','x','zero','top1','top2','top3','top4','top5','light','lift','other','pump','heat'])
d.to_csv('monthly.csv',index=False)
print(d.iloc[:,[0,1,3,4,5,6,7]].to_string(index=False))
