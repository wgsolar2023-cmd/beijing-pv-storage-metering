import model as m
import pandas as pd,numpy as np
from concurrent.futures import ProcessPoolExecutor
def solve(h):
 old=m.cuts.copy()
 m.cuts[:]=np.r_[0,np.roll(np.diff(old),-h).cumsum()]
 m.F=np.roll(m.F,-old[h]);m.sim.cache_clear()
 rows=[]
 for name in 'ABC':
  m.L['rot'+name]=np.roll(m.L[name],-old[h])
  choices=[]
  for j in range(37):
   p=10.26*j
   prev=-np.inf
   for k in range(19):
    d,v,_=m.values('rot'+name,p,k)
    choices.append([p,k,d,v])
    if v<=prev:break
    prev=v
  x=max(choices,key=lambda t:t[3]);s=max((z for z in choices if abs(z[0]-369.36)<1e-6),key=lambda t:t[3])
  pv=max(z[3] for z in choices if z[1]==0)
  rows.append([2000+h,name,s[1],s[2],x[0],x[1],x[3],pv,x[3]-pv])
 m.cuts[:]=old;m.F=np.roll(m.F,old[h]);m.sim.cache_clear()
 return rows
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:
  z=sum(pool.map(solve,range(25)),[])
 a=pd.DataFrame(z,columns=['start','case','retrofit_k','retrofit_gain','new_P','new_k','new_NPV','pv_NPV','gain'])
 print(a.groupby('case')[['retrofit_k','retrofit_gain','new_P','new_k','gain']].agg(['min','max']).to_string())
 a.to_csv('rotation.csv',index=False)
