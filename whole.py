from model import *
a=pd.read_csv('monthly.csv').iloc[4:16]
assert a.month.iloc[0]=='2021-01'
boiler=a.heat.to_numpy()[df.index.month-1]/24
L['D']=np.ascontiguousarray(L['B']+L['R']+boiler)
P=369.36
g=np.minimum(.99*.996**(df.index.year.to_numpy()-2000)*F,1/1.2)
assert L['R'].min()>0
alpha=max(0,((P*g-L['A'])/L['R']).max())
print('no surplus alpha',alpha)
table=[]
for name in ['A','B','C','D']:
 x=L[name]; J=g>0
 table.append([name,x[df.index.year==2021].sum(),(x[J]/g[J]).min(),np.maximum(P*g-x,0).sum(),critical(name)[0],values(name,P)[0],alpha if name=='A' else None])
b=pd.DataFrame(table,columns=['case','load2021','max_no_surplus_kWp','surplus25_kWh','first_root_kWp','delta1_yuan','no_surplus_share'])
print(b.to_string(index=False))
b.to_csv('whole.csv',index=False)
