"""Use K0 as the denominator and zero-deviation reference, not just a shifted axis."""
from pathlib import Path
B=Path(r'D:\工作\2.均匀性研究')
setup=(B/'06_代码与脚本/04_论文生成与排版/plot_volume_with_center_20261201.py').read_text(encoding='utf-8').split('centers={}')[0]
exec(compile(setup,'plot_setup','exec'))
plt.rcParams.update({'font.family':'Arial','font.size':10,'axes.unicode_minus':False,'axes.linewidth':.6,
                     'pdf.fonttype':42,'svg.fonttype':'none'})
data=[]
for r in rows:
    data.append(dict(distance_m=int(r['distance_m']),shape=r['shape'],
        dimensions=labels[names.index(r['model'])],volume_cm3=float(r['volume_cm3']),
        K0_Gy_per_source_photon=float(r['K0_Gy_per_source_photon']),
        Kmean_Gy_per_source_photon=float(r['Kmean_Gy_per_source_photon']),
        mean_minus_center_pct=100*(float(r['Kmean_Gy_per_source_photon'])/float(r['K0_Gy_per_source_photon'])-1)))
with (OUT/'体积平均值相对中心值偏差.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def panel(ax,d):
    ax.axhline(0,color='#882255',lw=1.1,ls=(0,(5,2)),label='Beam-axis center: 0%',zorder=2)
    for j,label in enumerate(labels):
        r=next(r for r in data if r['distance_m']==d and r['dimensions']==label)
        ax.scatter(r['volume_cm3'],r['mean_minus_center_pct'],marker=markers[j],color=colors[j],
                   s=55 if j<5 else 100,linewidths=.6,edgecolors='white',label=label,zorder=3)
    ax.set(xscale='log',xlim=(2,1500),ylim=(-.1,1.1),title=f'{d} m',xlabel='Sensitive volume (cm³)')
    ax.set_xticks([3,10,30,100,300,1000],labels=['3','10','30','100','300','1000'])
    ax.set_yticks([0,.2,.4,.6,.8,1.])
    ax.tick_params(labelsize=9);ax.grid(alpha=.2,lw=.45)
fig,axs=plt.subplots(1,3,figsize=(10,4.1),layout='constrained',sharey=True)
for ax,d in zip(axs,[1,2,3]):panel(ax,d)
axs[0].set_ylabel('Deviation from beam-axis center (%)')
h,l=axs[0].get_legend_handles_labels()
fig.legend(h,l,loc='outside lower center',ncol=3,fontsize=8.5,framealpha=.9,edgecolor='#cccccc')
for ext in ['png','pdf','svg']:fig.savefig(OUT/f'图4_敏感体积与平均值偏差_以中心值为零点.{ext}',dpi=320,bbox_inches='tight')
plt.close(fig)
for d in [1,2,3]:
    fig,ax=plt.subplots(figsize=(5.6,4.7),layout='constrained');panel(ax,d)
    ax.set_ylabel('Deviation from beam-axis center (%)')
    h,l=ax.get_legend_handles_labels()
    fig.legend(h,l,loc='outside lower center',ncol=2,fontsize=8,framealpha=.9,edgecolor='#cccccc')
    for ext in ['png','pdf','svg']:fig.savefig(OUT/f'{d}m_敏感体积与平均值偏差_以中心值为零点.{ext}',dpi=320,bbox_inches='tight')
    plt.close(fig)
(OUT/'以中心值为零点图说明.txt').write_text('纵轴为100×(Kmean−K0)/K0，单位%。K0为同源距中心1 cm×1 cm×1 cm网格的场值。紫红色水平虚线为中心值的零偏差；1 L等效球与五种敏感体均作为散点比较。横轴仍为体积，对数刻度。正值表示敏感区平均值高于中心值，负值表示低于中心值。各图采用同一纵轴范围。既改变参考值也改变归一化分母，并非仅将旧图纵坐标平移。原始结果及旧图保留。',encoding='utf-8')
for d in [1,2,3]:print(d,[(r['dimensions'],round(r['mean_minus_center_pct'],6)) for r in data if r['distance_m']==d])
