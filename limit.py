"""Fixed export cap with battery dispatch. Compare against the same export cap without storage."""
from model import *
from scipy.optimize import linprog
from scipy.sparse import diags,eye,hstack
from concurrent.futures import ProcessPoolExecutor
P=369.36
def run(year):
 sl=slice(cuts[year],cuts[year+1]);a=P*np.minimum(.99*.996**year*F[sl],1/1.2)-L['A'][sl]
 n=len(a);eta=np.sqrt(.9);cap=.9*257*(1-.01*(year%15))
 S=np.maximum(a,0);H=np.maximum(-a,0);I=eye(n)
 mat=hstack([-eta*I,-eta*I,I/eta,diags([np.ones(n),-np.ones(n-1)],[0,-1])],format='csr')
 cost=np.r_[np.zeros(n),np.full(n,.20),np.full(n,-.4883),np.zeros(n)]
 aub=hstack([I,I,I*0,I*0],format='csr')
 rows=[]
 for ratio in [0,.05,.10,.20,.30,.50,1.]:
  lim=P/1.2*ratio;free=np.maximum(S-lim,0);sale=S-free
  up=np.r_[np.minimum(free,125),np.minimum(sale,125),np.minimum(H,125),np.full(n-1,cap),0]
  opt=linprog(cost,A_eq=mat,b_eq=np.zeros(n),A_ub=aub,b_ub=np.full(n,125.),bounds=np.c_[np.zeros(4*n),up],method='highs')
  assert opt.success
  f,s,d,_=opt.x.reshape(4,n).sum(axis=1)
  assert abs((f+s)*.9-d)<1e-5
  rows.append([year+2000,ratio,lim,f,s,d,-opt.fun])
 return rows
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:
  rows=sum(pool.map(run,range(25)),[])
 t=pd.DataFrame(rows,columns='year fraction limit_kW from_curtail from_sale discharge gross_yuan'.split())
 t.to_csv('limit_annual.csv',index=False)
 w,R=factors(.08,15);Z=257*(640*R+10*w.sum())
 out=[]
 for r,g in t.groupby('fraction'):
  out.append([r,g.limit_kW.iloc[0],g.from_curtail.mean(),g.from_sale.mean(),g.discharge.mean(),g.gross_yuan@w-Z])
 u=pd.DataFrame(out,columns='fraction limit_kW from_curtail from_sale discharge gain'.split())
 assert np.allclose(u.gain.iloc[0],values('A',P)[0],atol=.01)
 assert abs(u.gain.iloc[-1]-(values('A',P)[0]-.20*(sim('A',P)[:,1]@w)/.9))<.01
 assert (np.diff(u.gain)<=.0001).all()
 u.to_csv('limit.csv',index=False)
 print(u.to_string(index=False))
