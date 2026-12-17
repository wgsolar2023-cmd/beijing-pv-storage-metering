import numpy as np, pandas as pd, matplotlib as mpl, matplotlib.pyplot as plt,json
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle,Polygon
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',size=9)
mpl.rcParams.update({'font.family':'DejaVu Serif','font.size':8.6,'axes.linewidth':.8,'svg.fonttype':'path','pdf.fonttype':42,'axes.unicode_minus':False,'lines.linewidth':2.05})
def ax1(h=2.45):
 fig,ax=plt.subplots(figsize=(6.6,h));fig.subplots_adjust(left=.12,bottom=.50/h,right=.974,top=1-.42/h)
 ax.tick_params(axis='both',direction='in',length=3.6);ax.set_axisbelow(True);ax.grid(axis='y',lw=.45,color='.84');return ax
def save(i):
 for fmt in ('png','svg','pdf'):plt.savefig('F%d.'%i+fmt,dpi=420)
 plt.close()
def labels(ax,x,y,n):
 ax.set_xlabel(x,fontproperties=font,labelpad=3);ax.set_ylabel(y,fontproperties=font,labelpad=4)
 if n:ax.legend(ncol=n,prop=font,frameon=False,loc='lower center',bbox_to_anchor=(.5,1.005),columnspacing=1.4)
a=pd.read_csv('monthly.csv').iloc[4:16];x=np.arange(1,13)
ax=ax1(2.25);base=0
for y,title,col,h in [(a.light,'楼内照明','white','///'),(a.lift,'电梯','.68',None),(a.other+a.pump,'其他及二次供水','.23',None)]:
 ax.bar(x,y/1000,bottom=base,color=col,hatch=h,edgecolor='black',lw=.7,label=title,width=.66);base=base+y/1000
ax.set_xticks(x);ax.set_ylim(0,3.5);ax.set_xlim(.35,12.65)
labels(ax,'月份','日均电量 / (MWh/d)',3);save(1)
p=json.load(open('polygons.json'));c=json.load(open('cells.json'))['550_30_0.2_1']
fig,ax=plt.subplots(figsize=(6.55,2.23));fig.subplots_adjust(left=.015,bottom=.015,right=.985,top=.855)
for k,col,hatch,label in zip(['roof','zone','path'],['white','#dedede','white'],[None,None,'////'],['屋面轮廓','光伏分区','疏散通道']):
 ax.add_patch(Polygon(p[k]['coordinates'][0],fc=col,ec='black',lw=.85,hatch=hatch,label=label))
for j,(x,y,u,v) in enumerate(c):ax.add_patch(Rectangle((x,y),u-x,v-y,fc='#585858',ec='black',lw=.65,label='组件投影' if not j else None))
ax.set(xlim=(5,850),ylim=(331,73),aspect='equal');ax.axis('off');ax.legend(frameon=False,ncol=4,prop=font,loc='lower center',bbox_to_anchor=(.5,.99),columnspacing=1.2);save(2)
d=pd.read_csv('curve.csv')
ax=ax1(2.55)
for n,m,s in [('A','o','照明与电梯 A'),('B','s','扩展公区 B'),('C','^','含住户 C')]:
 u=d[d.case==n];ax.plot(u.P,u.delta/10000,'k-',marker=m,markevery=7,ms=4.6,mfc='white',label=s)
ax.axhline(0,c='k',lw=.85);ax.set_xlim(0,1250);ax.set_xticks(np.arange(0,1201,200));ax.set_ylim(-28,19)
labels(ax,'光伏装机 / kWp','首柜净现值增量 / 万元',3);save(3)
ax=ax1(2.55)
d=pd.read_csv('share.csv')
u=d[np.isclose(d.P,369.36)]
q=pd.read_csv('bounds.csv').iloc[1]
ax.plot(u['share']*100,u.delta/1e4,'k-',marker='o',mfc='white',markevery=5,ms=3.8)
ax.axhline(0,c='.25',lw=.85);ax.set_xlim(0,100);ax.set_ylim(-29,19);ax.set_xticks(np.arange(0,101,10));ax.set_yticks([-25,-20,-15,-10,-5,0,5,10,15])
for z,l in [(100*q.econ,'首柜盈亏点'),(100*q.no_surplus,'无余电起点')]:
 ax.axvline(z,c='.2',lw=1.1,ls='--');ax.text(z+1,13,l+' %.2f%%'%z,fontproperties=font,va='center')
ax.scatter([100*q.econ,100*q.no_surplus],[0,u.delta.min()/1e4],color='k',s=22,zorder=5)
labels(ax,'纳入抵扣的住户负荷比例 / %','首柜净现值增量 / 万元',0);save(4)
d=pd.read_csv('base.csv');ax=ax1(2.6)
for k,m in [(0,'o'),(1,'s'),(3,'^')]:
 u=d[(d.case=='A')&(d.k==k)&(d.P<=369.361)];ax.plot(u.P,u.NPV/1e4,'k-',marker=m,mfc='white',markevery=3,ms=4.3,label=f'{k}柜')
ax.set_xlim(95,375);ax.set_ylim(-36,60);ax.set_xticks([100,150,200,250,300,350]);ax.axvline(215.46,color=".45",ls="--",lw=.8);ax.scatter([215.46],[50.32236],color="k",s=21,zorder=5)
labels(ax,'光伏装机 / kWp','项目净现值 / 万元',3);save(5)
g=pd.read_csv('grid.csv');g=g[g.case=='A']
fig,axes=plt.subplots(1,2,figsize=(6.5,2.18));fig.subplots_adjust(left=.127,right=.98,wspace=.31,top=.827,bottom=.235)
for ax,col,lab in zip(axes,['delta36','jointGain36'],['（a）固定装机','（b）联合选型']):
 z=g.groupby(['cost','rate'])[col].apply(lambda x:sum(x>1e-6)).unstack().values
 ax.set_xlim(-.5,2.5);ax.set_ylim(2.5,-.5)
 for i,j in np.ndindex((3,3)):ax.add_patch(Rectangle((j-.5,i-.5),1,1,facecolor=mpl.colormaps['Greys']((z[i,j]+6)/48),edgecolor='none'))
 for i,j in np.ndindex((3,3)):ax.text(j,i,str(z[i,j]),color='white' if z[i,j]>20 else 'black',fontsize=10,ha='center',va='center')
 ax.set_xticks(range(3),['5','8','10']);ax.set_yticks(range(3),['480','640','800']);ax.set_xlabel('折现率 / %',fontproperties=font,labelpad=1)
 ax.set_title(lab,fontproperties=font,pad=4);ax.tick_params(length=0)
axes[0].set_ylabel('储能单价 / (元/kWh)',fontproperties=font)
save(6)
