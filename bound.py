from model import *
d=pd.read_csv('design.csv')
v=pd.read_csv('share.csv')
g=pd.read_csv('grid.csv')
rows=[]
for m in [34,36,37,40]:
 P=m*10.26
 f=np.minimum(.99*.996**(df.index.year.to_numpy()-2000)*F,1/1.2)
 alpha=max(0,((P*f-L['A'])/L['R']).max())
 e=v[np.isclose(v.P,P)].root.mean()
 assert 0<e<alpha<1
 u=d[(d.case=='A')&(d.blocks==m)].iloc[0]
 t=g[g.case=='A']
 a=t['delta'+str(m)]>0;j=t['jointGain'+str(m)]>0
 z=sim('A',P,int(u.retrofit_k)).sum(axis=0)
 rows.append([m,P,e,alpha,alpha-e,int(u.retrofit_k),u.retrofit_gain,u.new_P,int(u.new_k),u.gain,u.regret,z[0]/z[2],(z[0]+z[1])/z[2],int(a.sum()),int(j.sum()),int((a&(~j)).sum()),int((~a&j).sum())])
out=pd.DataFrame(rows,columns='blocks P econ no_surplus gap retrofit_k retrofit_gain new_P new_k joint_gain regret direct_frac delivered_frac fixed_positive joint_positive fixed_only joint_only'.split())
print(out.round(6).to_string(index=False))
out.to_csv('bounds.csv',index=False)
for n in 'ABC':
 print(n,sim(n,369.36,1).mean(axis=0),values(n,369.36,0)[1],values(n,369.36,1))
 t=g[g.case==n];print((t[['delta34','jointGain34','delta36','jointGain36','delta37','jointGain37','delta40','jointGain40','delta120','jointGain120']]>0).sum().tolist(),((t.delta36>0)&(t.jointGain36==0)).sum())
 print(t.groupby('cost').jointGain36.apply(lambda s:sum(s>0)).to_list())
