from plot_common import *
rows=read('center_means.csv');markers=['s','^','v','o','D','*']
fig,axs=plt.subplots(1,3,figsize=(10,4.1),layout='constrained',sharey=True)
for ax,d in zip(axs,[1,2,3]):
    ax.axhline(0,color='#882255',lw=1.1,ls=(0,(5,2)),label='Beam-axis center: 0%')
    for n,label in enumerate(LABELS):
        r=next(r for r in rows if int(r['distance_m'])==d and int(r['region'])==n)
        ax.scatter(float(r['volume_cm3']),float(r['mean_minus_center_pct']),s=55 if n<5 else 100,color=COLORS[n],marker=markers[n],linewidths=.6,edgecolors='white',label=label,zorder=3)
    ax.set(xscale='log',xlim=(2,1500),ylim=(-.1,1.1),title=f'{d} m',xlabel='Sensitive volume (cm³)');ax.grid(alpha=.2,lw=.45)
    ax.set_xticks([3,10,30,100,300,1000],labels=['3','10','30','100','300','1000']);ax.set_yticks([0,.2,.4,.6,.8,1.]);ax.tick_params(labelsize=9)
axs[0].set_ylabel('Deviation from beam-axis center (%)')
h,l=axs[0].get_legend_handles_labels();fig.legend(h,l,loc='outside lower center',ncol=3,fontsize=8.5,framealpha=.9,edgecolor='#cccccc');save(fig,4)
