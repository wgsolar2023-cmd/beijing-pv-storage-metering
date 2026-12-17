import pandas as pd,numpy as np
a=pd.read_csv('source/nasa25.csv',skiprows=10);key='ALLSKY_SFC_SW_DWN'
print(len(a),a.min())
assert a[key].min()>=0
# Complete UTC years, annual sums versus local calendar years.
q=a.groupby('YEAR')[key].sum()/1000
d=pd.read_csv('annual.csv',index_col=0);d['NASA_UTC']=q
base=pd.read_csv('source/era5_series_2005_2023.csv',skiprows=8,encoding='latin1',low_memory=False)
b=base[base.time.str.match(r'^\d{8}:\d{4}$',na=False)];d['PVGIS_UTC']=b['G(i)'].astype(float).groupby(b.time.str[:4].astype(int)).sum()/1000
for name in ['NASA_UTC','PVGIS_UTC']:
 z=d.dropna(subset=[name]);print(name,len(z),z[name].mean(),z.GHI.mean(),(z.GHI/z[name]-1).mean(),z.GHI.corr(z[name]))
d.to_csv('checkweather.csv')
