from model import *
from concurrent.futures import ProcessPoolExecutor
w=pd.read_csv('weekly_digitized.csv')
Q=L['R'].reshape(-1,24).sum(axis=1,keepdims=True)
def run(z):
 n,h=z
 v=np.resize(np.roll(w[f'fig{n}_MW'].to_numpy(),-h),len(F)).reshape(-1,24)
 Y=(Q*v/v.sum(axis=1,keepdims=True)).ravel()
 assert np.max(np.abs(Y.reshape(-1,24).sum(axis=1,keepdims=True)-Q))<1e-6
 def fun(a):
  L['test']=L['A']+a*Y
  sim.cache_clear()
  return values('test',369.36)[0]
 u=np.linspace(0,1,11)
 ss=[fun(i) for i in u]
 roots=np.where(np.diff(np.sign(ss)))[0]
 assert len(roots)==1
 j=roots[0]
 return [n,h,brentq(fun,u[j],u[j+1],xtol=1e-7),ss[-1],np.maximum((369.36*np.minimum(.99*.996**(df.index.year.to_numpy()-2000)*F,1/1.2)-L['A'])/Y,0).max()]
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:
  t=pd.DataFrame(pool.map(run,product([6,7],range(168))),columns=['figure','offset','share','delta_full','no_surplus_share'])
 print(t.groupby('figure').agg(['min','max']).to_string())
 t.to_csv('weektest.csv',index=False)
