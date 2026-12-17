from model import *
rows=[];curves=[];cash=[]
for n in L:
 for fac in ([1,.92] if n in 'ABC' else [1]):
  roots=critical(n,factor=fac)
  b=[n,fac,*([roots[0] if roots else None,len(roots)])]
  for p in [205.2,369.36,410.4,820.8,1231.2]:
   v=np.array([values(n,p,k,factor=fac) for k in range(19)])
   b.extend([v[1,0],v[1,2],np.argmax(v[:,1])])
  print(n,fac,roots,np.round(b[4:],1),flush=True)
  rows.append(b)
  if n in 'ABC' and fac==1:
   for p in range(0,1501,10):
    curves.append([n,p,*values(n,float(p))])
   for p in np.arange(121)*18*.57:
    for k in range(19):
     v=values(n,p,k)
     cash.append([n,p,k,v[0],v[1],v[2] if k else np.nan])
pd.DataFrame(rows,columns=['case','factor','first_root','nroots']+[s+str(j) for j in [20,36,40,80,120] for s in ['delta','cmax','k']]).to_csv('scenarios.csv',index=False)
pd.DataFrame(curves,columns=['case','P','delta','NPV','cmax']).to_csv('curve.csv',index=False)
pd.DataFrame(cash,columns=['case','P','k','delta','NPV','cmax']).to_csv('base.csv',index=False)
