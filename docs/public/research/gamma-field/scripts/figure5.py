from plot_common import *
rows=read('position_scans.csv');styles=['-','--','-.',':',(0,(5,1,1,1)),'-']
fig,axs=plt.subplots(2,3,figsize=(6.5,4.6),layout='constrained',sharey=True)
for row,direction in enumerate(['x','z']):
    for col,d in enumerate([1,2,3]):
        ax=axs[row,col]
        for n,label in enumerate(LABELS):
            rr=[r for r in rows if int(r['distance_m'])==d and int(r['region'])==n and r['direction']==direction and r['status']=='valid']
            ax.plot([int(r['offset_cm']) for r in rr],[float(r['position_bias_pct']) for r in rr],color=COLORS[n],ls=styles[n],lw=.85,label=label)
        ax.set(xlim=(-10*d,10*d),ylim=(-60,5),xticks=[-10*d,-5*d,0,5*d,10*d],yticks=[-60,-40,-20,0],xlabel=('Horizontal' if row==0 else 'Vertical')+' offset (cm)',ylabel='Relative change (%)' if col==0 else '')
        if row==0:ax.set_title(f'{d} m',fontsize=9)
        ax.tick_params(labelsize=8);ax.grid(alpha=.2,lw=.45)
h,l=axs[0,0].get_legend_handles_labels();fig.legend(h,l,loc='outside lower center',ncol=3,fontsize=7.5,framealpha=.9,edgecolor='#cccccc');save(fig,5)
