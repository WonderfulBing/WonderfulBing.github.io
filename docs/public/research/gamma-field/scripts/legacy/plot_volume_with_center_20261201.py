from pathlib import Path
import os,csv
B=Path(r'D:\工作\2.均匀性研究')
OUT=B/'04_后处理数据与分析/论文重绘图件_20261201/体积与平均值偏差'
OUT.mkdir(parents=True,exist_ok=True)
os.environ['MPLCONFIGDIR']=str(OUT/'matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
with (B/'04_后处理数据与分析/五种真实敏感区_中心体积平均表_20261130/中心体积平均_原始均值与系数.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
names=list(dict.fromkeys(r['model'] for r in rows))
labels=['Cube: 25.4×25.4×25.4 mm','Cuboid: 13×13×20 mm','Cuboid: 38×38×25 mm',
        'Cylinder: Ø25.4×25.4 mm','Cylinder: Ø76.2×76.2 mm','1 L sphere: Ø124.07 mm']
colors=['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00','#333333']
markers=['s','^','v','o','D','*']
centers={}
for d in [1,2,3]:
    rr=next(r for r in rows if int(r['distance_m'])==d and r['model']==names[-1])
    K0=float(rr['K0_Gy_per_source_photon']);ref=float(rr['Kmean_Gy_per_source_photon'])
    centers[d]=dict(distance_m=d,K0_Gy_per_source_photon=K0,sphere_mean_Gy_per_source_photon=ref,
                    center_deviation_from_sphere_pct=100*(K0/ref-1))
with (OUT/'束轴中心值与球形参考值比较.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(centers[1]));w.writeheader();w.writerows(centers.values())
plt.rcParams.update({'font.family':'Arial','font.size':10,'axes.unicode_minus':False,'axes.linewidth':.6,
                     'pdf.fonttype':42,'svg.fonttype':'none'})
def panel(ax,d):
    c=centers[d];ref=c['sphere_mean_Gy_per_source_photon'];bias=c['center_deviation_from_sphere_pct']
    ax.axhline(0,color='#999999',lw=.7,ls='--',zorder=1)
    ax.axhline(bias,color='#882255',lw=1.1,ls=(0,(5,2)),label='Beam-axis center grid value',zorder=2)
    ax.text(.04,bias+(-.04 if d==1 else .025),f'Center: {bias:+.3f}%',transform=ax.get_yaxis_transform(),color='#882255',fontsize=9,va='top' if d==1 else 'bottom',ha='left')
    for j,name in enumerate(names):
        r=next(r for r in rows if int(r['distance_m'])==d and r['model']==name)
        ax.scatter(float(r['volume_cm3']),100*(float(r['Kmean_Gy_per_source_photon'])/ref-1),
                   marker=markers[j],color=colors[j],s=55 if j<5 else 100,
                   linewidths=.6,edgecolors='white',label=labels[j],zorder=3)
    ax.set(xscale='log',xlim=(2,1500),ylim=(-1.08,.16),title=f'{d} m',xlabel='Sensitive volume (cm³)')
    ax.set_xticks([3,10,30,100,300,1000],labels=['3','10','30','100','300','1000'])
    ax.set_yticks([-1,-.8,-.6,-.4,-.2,0,.1])
    ax.tick_params(labelsize=9);ax.grid(alpha=.2,lw=.45)
    ax.text(.97,.23,f"K0 = {c['K0_Gy_per_source_photon']:.6g}\nGy/source photon",ha='right',va='bottom',fontsize=8,
            transform=ax.transAxes,bbox=dict(facecolor='white',edgecolor='none',alpha=.8))
fig,axs=plt.subplots(1,3,figsize=(10,4.1),layout='constrained',sharey=True)
for ax,d in zip(axs,[1,2,3]):panel(ax,d)
axs[0].set_ylabel('Deviation from 1 L sphere (%)')
h,l=axs[0].get_legend_handles_labels()
fig.legend(h,l,loc='outside lower center',ncol=3,fontsize=8.5,framealpha=.9,edgecolor='#cccccc')
for ext in ['png','pdf','svg']:fig.savefig(OUT/f'图4_敏感体积与平均值偏差_含中心值.{ext}',dpi=320,bbox_inches='tight')
plt.close(fig)
for d in [1,2,3]:
    fig,ax=plt.subplots(figsize=(5.6,4.7),layout='constrained');panel(ax,d)
    ax.set_ylabel('Deviation from 1 L sphere (%)')
    h,l=ax.get_legend_handles_labels()
    fig.legend(h,l,loc='outside lower center',ncol=2,fontsize=8,framealpha=.9,edgecolor='#cccccc')
    for ext in ['png','pdf','svg']:fig.savefig(OUT/f'{d}m_敏感体积与平均值偏差_含中心值.{ext}',dpi=320,bbox_inches='tight')
    plt.close(fig)
(OUT/'含中心值图说明.txt').write_text('紫红色虚线为束轴中心网格值K0相对同距离1 L球形平均值的偏差：100×(K0/Ksphere−1)。中心值来自原1 cm×1 cm×1 cm中心网格，不是数学上的无穷小点值。中心值作为水平参考线显示，横轴位置不代表它的敏感体积。彩色散点与此前图一致，图中纵轴全部采用同一球形参考值。图内同时标出K0绝对值，单位Gy/源光子。',encoding='utf-8')
print(centers)
