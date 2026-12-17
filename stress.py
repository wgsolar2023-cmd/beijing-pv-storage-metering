from model import *
from concurrent.futures import ProcessPoolExecutor
from scipy.optimize import minimize_scalar
def sub(n):
 data=[]; f=F.copy()
 for y in range(25):
  sl=slice(cuts[y],cuts[y+1]);f[sl]=np.minimum(.99*.996**y*f[sl],1/1.2)
 print(n,'noSurplus',np.min(L[n][f>0]/f[f>0]),flush=True)
 for k in range(19):
  fn=lambda p:-values(n,p,k)[1]
  x=minimize_scalar(fn,bounds=(0,369.36),method='bounded',options={'xatol':1e-6}).x
  for res in [10.26,.57]:
   idx=x/res
   pts=[res*j for j in set([0,round(369.36/res),int(idx),int(idx)+1]) if j*res<=369.36+1e-6]
   v,p=max((-fn(p),p) for p in pts)
   data.append([n,res,k,p,v])
 return data
def share(args):
 n,m=args
 def fn(a):
  L['tmp']=L[n]+a*L[m]
  sim.cache_clear()
  return values('tmp',369.36)[0]
 a=np.arange(101)/100
 ix=np.flatnonzero(np.diff(np.sign([fn(i) for i in a])))
 return [n,m,len(ix),brentq(fn,a[ix[0]],a[ix[0]+1]) if len(ix) else np.nan]
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:
  a=sum(pool.map(sub,'ABC'),[])
  for key,arr in [('early',L['Cearly']-L['A']),('late',L['Clate']-L['A'])]:L[key]=arr
 # share variants computed serially
 df2=pd.DataFrame(a,columns=['case','step','k','p','NPV']);df2.to_csv('step.csv',index=False)
 print(df2.loc[df2.groupby(['case','step']).NPV.idxmax()])
 rows=[share(z) for z in product(['A','flat','day','night'],['R','early','late'])]
 print(rows)
 pd.DataFrame(rows,columns=['public','house','nroot','share']).to_csv('mix_sensitivity.csv',index=False)
