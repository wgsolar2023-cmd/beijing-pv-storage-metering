from model import *
rows=[]
w,R=factors(.08,15)
for n in 'ABC':
 for m in range(37):
  p=m*10.26
  for k in range(19):
   z=sim(n,p,k)
   gain,value,_=values(n,p,k)
   di,ds,gen=z[:,:3].T@w
   for b in [0,.10,.15,.20,.3598]:
    assert b<=.9*.4883
    new=value+b*max(0,gen-di-ds/.9)
    rows.append([n,p,k,b,new,gain-b*ds/.9, .9*gain/ds if ds>1e-8 else np.nan])
df=pd.DataFrame(rows,columns=['case','P','k','price_out','NPV','retrofit_gain','break_even_export'])
df.to_csv('export.csv',index=False)
for (n,b),a in df.groupby(['case','price_out']):
 v=a[a.P>369];x=a.loc[a.NPV.idxmax()]
 print(n,b,round(x.P,1),x.k, v.loc[v.NPV.idxmax()].k,round(v.iloc[1].retrofit_gain),round(v.iloc[1].break_even_export,5))
