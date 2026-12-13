from plot_common import *
from matplotlib.colors import ListedColormap
fig,axs=plt.subplots(2,3,figsize=(8,5.2),layout='constrained')
edges=np.arange(72)-35.5
for col,d in enumerate([1,2,3]):
    a=np.load(ROOT/f'generated/data/field_{d}m.npz');K=a['K'][:,10,:];ratio=K/K[35,35];mask=abs(ratio-1)<=.05
    ax=axs[0,col];ax.pcolormesh(edges,edges,mask.T,cmap=ListedColormap(['#eff2f5','#285e87']),vmin=0,vmax=1,shading='flat',rasterized=True)
    ax.plot(0,0,'+',color='#D55E00',ms=5);ax.set(title=f'{d} m',xlabel='x (cm)',ylabel='z (cm)' if col==0 else '',aspect='equal',xlim=(-35.5,35.5),ylim=(-35.5,35.5))
    ax=axs[1,col];ax.plot(np.arange(71)-35,ratio[:,35],color=COLORS[0],lw=.9,label='H');ax.plot(np.arange(71)-35,ratio[35,:],color=COLORS[1],ls='--',lw=.9,label='V')
    ax.set(xlim=(-35,35),ylim=(0,1.1),xlabel='Offset (cm)',ylabel='K/K0' if col==0 else '');ax.grid(alpha=.2);ax.legend(fontsize=8)
save(fig,2)
