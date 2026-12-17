from shapely.geometry import Polygon,box,mapping
from shapely.affinity import scale
from shapely.ops import unary_union
import numpy as np,pandas as pd,json
# Manual outlines in the original 853 x 334 publication subfigure, origin top left.
R=Polygon([(14,123),(216,123),(216,80),(266,80),(266,123),(610,123),(610,80),(655,80),(655,123),(839,123),(839,291),(831,309),(811,325),(38,325),(21,314),(14,296)])
B=Polygon([(65,215),(111,215),(111,170),(187,170),(187,215),(378,215),(378,233),(498,233),(498,215),(688,215),(688,170),(811,170),(824,182),(824,215),(807,215),(807,287),(65,287)])
C=Polygon([(225,159),(263,159),(263,170),(376,170),(376,188),(403,188),(403,211),(470,211),(470,188),(498,188),(498,170),(612,170),(612,159),(653,159),(653,210),(497,210),(497,232),(379,232),(379,210),(242,210),(242,186),(225,186)])
assert R.contains(B) and R.contains(C) and C.intersection(B).area==0 and R.is_valid and C.is_valid and B.is_valid
print('pixel2',R.area,B.area,C.area,B.area/R.area,C.area/R.area)
for i in [2,4]:print(i,B.buffer(-i,join_style=2).area/R.buffer(i,join_style=2).area,B.buffer(i,join_style=2).area/R.buffer(-i,join_style=2).area)
json.dump({k:mapping(x) for k,x in zip(['roof','zone','path'],[R,B,C])},open('polygons.json','w'))
def fit(A,angle,margin,portrait,length=2.278,width=1.134):
 sc=(A/R.area)**.5; area=scale(B,sc,sc,origin=(0,0)).buffer(-margin,join_style=2)
 H,W=(length,width) if portrait else (width,length)
 r=np.radians(angle);d=H*np.cos(r);pitch=d+2.975*H*np.sin(r)
 x0,y0,x1,y1=area.bounds
 # rows from south to north; maximal disjoint horizontal strips using polygon edge breakpoints
 def row(y):
  ys=[y,y+d]+[v for u,v in area.exterior.coords if y<v<y+d]
  u=np.unique(ys);mid=(u[:-1]+u[1:])/2
  parts=box(x0,y,x1,y+d)
  # allowable horizontal intervals from the projection of the excluded pieces
  holes=parts.difference(area);xx=box(x0,y,x1,y+d)
  for item in getattr(holes,'geoms',[holes]):
   if item.is_empty or item.area<1e-10: continue
   x,_,a,_=item.bounds;xx=xx.difference(box(x,y-1,a,y+d+1))
  cells=[]
  for item in getattr(xx,'geoms',[xx]):
   if item.is_empty or item.area<1e-10:continue
   l,_,rr,_=item.bounds;N=int((rr-l+.02+1e-8)/(W+.02))
   cells.extend([box(l+i*(W+.02),y,l+i*(W+.02)+W,y+d) for i in range(N)])
  return cells
 opts=[]
 for offset in np.arange(0,min(pitch,y1-y0-d+1e-8),.02):
  cells=[]
  for y in np.arange(y1-d-offset,y0-1e-9,-pitch):cells+=row(y)
  opts.append(cells)
 cells=max(opts,key=len,default=[])
 assert all(area.buffer(1e-7).covers(c) for c in cells)
 assert abs(unary_union(cells).area-len(cells)*W*d)<1e-5
 return [list(np.array(c.bounds)/sc) for c in cells]
if __name__=='__main__':
 sets={};rows=[]
 for A in [500,550,600]:
  for ang in [10,20,30,40,51]:
   for m in [0,.2,.5]:
    for port in [0,1]:
     cells=fit(A,ang,m,port);key=f'{A}_{ang}_{m}_{port}';sets[key]=cells
     rows.append([A,ang,m,port,len(cells),len(cells)*.57,len(cells)*.57*20,len(cells)*.57*18])
 pd.DataFrame(rows,columns=['A','tilt','inset','portrait','count','kWp','20x_kWp','18x_kWp']).to_csv('layout.csv',index=False)
 json.dump(sets,open('cells.json','w'))
