from pathlib import Path
import os,json
B=Path(r'D:\工作\2.均匀性研究')
OUT=B/'04_后处理数据与分析/论文重绘图件_20261201/五种敏感体三维摆放'
OUT.mkdir(parents=True,exist_ok=True)
os.environ['MPLCONFIGDIR']=str(OUT/'matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':12,'axes.unicode_minus':False,'pdf.fonttype':42,'svg.fonttype':'none'})
BLUE='#7BA7C4'; FRONT='#E9B85D'; EDGE='#26485D'; BEAM='#D06916'
models=[('正方体',25.4,25.4,25.4),('长方体',13,20,13),('长方体',38,25,38),('圆柱体',25.4,25.4,25.4),('圆柱体',76.2,76.2,76.2)]

def dim(ax,p,q,label,shift=(0,0,0)):
    p=np.array(p);q=np.array(q);v=q-p
    ax.plot(*np.array([p,q]).T,color=EDGE,lw=.8)
    for start,direction in [(p,v),(q,-v)]:
        ax.quiver(*start,*direction,length=.15,normalize=False,color=EDGE,arrow_length_ratio=.5,linewidth=.7)
    mid=(p+q)/2+np.array(shift)
    ax.text(*mid,label,fontsize=11,ha='center',va='center',color=EDGE)

def plot_one(ax,model,idx):
    ax.computed_zorder=False
    shape,dx,dy,dz=model
    hx,hy,hz=np.array([dx,dy,dz])/2
    M=max(dx,dy,dz);t=.12*M
    if shape!='圆柱体':
        v=np.array([[-hx,-hy,-hz],[hx,-hy,-hz],[hx,hy,-hz],[-hx,hy,-hz],[-hx,-hy,hz],[hx,-hy,hz],[hx,hy,hz],[-hx,hy,hz]])
        faces=[[v[i] for i in ids] for ids in [[0,1,5,4],[1,2,6,5],[2,3,7,6],[0,4,7,3],[4,5,6,7],[0,3,2,1]]]
        ax.add_collection3d(Poly3DCollection(faces,facecolors=[FRONT]+[BLUE]*5,edgecolors=EDGE,alpha=.55,linewidths=.9))
        dim(ax,(-hx,-hy-t,-hz-t),(hx,-hy-t,-hz-t),f'x：{dx:g} mm',shift=(0,-t,-t/2))
        dim(ax,(hx+t,-hy,-hz-t),(hx+t,hy,-hz-t),f'y：{dy:g} mm',shift=(t,0,-t/2))
        dim(ax,(-hx-t,-hy,-hz),(-hx-t,-hy,hz),f'z：{dz:g} mm',shift=(-2*t,-t,0))
        ax.set_title(f'({chr(97+idx)}) {shape}\n{dx:g} × {dz:g} × {dy:g} mm',fontsize=13,pad=0,linespacing=1.5)
    else:
        R=dx/2
        theta=np.linspace(0,2*np.pi,100)
        th,yy=np.meshgrid(theta,[-hy,hy])
        ax.plot_surface(R*np.cos(th),yy,R*np.sin(th),color=BLUE,alpha=.42,shade=True,linewidth=0)
        for y,color in [(-hy,FRONT),(hy,BLUE)]:
            rim=np.c_[R*np.cos(theta),np.full_like(theta,y),R*np.sin(theta)]
            ax.add_collection3d(Poly3DCollection([rim],facecolor=color,edgecolor=EDGE,alpha=.50,linewidths=.8))
        dim(ax,(-R-t,-hy,-R),(-R-t,-hy,R),f'直径 {dx:g} mm',shift=(-2*t,-t,0))
        dim(ax,(R+t,-hy,-R-t),(R+t,hy,-R-t),f'长度 {dy:g} mm',shift=(2*t,0,-t))
        ax.set_title(f'({chr(97+idx)}) 圆柱体\nΦ{dx:g} × {dy:g} mm',fontsize=13,pad=0,linespacing=1.5)
    # The source-facing face is at negative local y; photon propagation is +y.
    ax.quiver(0,-hy-.65*M,0,0,.50*M,0,color=BEAM,arrow_length_ratio=.17,linewidth=2)
    ax.text2D(.04,.17,'射束 +y',color=BEAM,ha='left',va='center',fontsize=12,transform=ax.transAxes)
    ax.plot([0,0],[-hy,hy+.22*M],[0,0],color=BEAM,ls='--',lw=1)
    ax.scatter([0],[0],[0],s=22,color='#B22528',depthshade=False,zorder=10)
    ax.text(0,0,.14*M,'中心 C',color='#B22528',fontsize=11,ha='center',zorder=11)
    ax.set(xlim=(-.95*M,.95*M),ylim=(-hy-.82*M,hy+.35*M),zlim=(-.85*M,.85*M))
    ax.set_box_aspect((1.9,(2*hy/M+1.17),1.7),zoom=1.12)
    ax.view_init(elev=24,azim=-57)
    ax.set_axis_off()

fig=plt.figure(figsize=(12,8.2))
# Equal-size panels: three boxes on top, two cylinders centered below.
positions=[(.015,.48,.31,.43),(.345,.48,.31,.43),(.675,.48,.31,.43),
           (.18,.025,.31,.43),(.51,.025,.31,.43)]
for i,(model,position) in enumerate(zip(models,positions)):
    plot_one(fig.add_axes(position,projection='3d'),model,i)
for ext in ['png','pdf','svg']:fig.savefig(OUT/f'五种敏感体_三维摆放示意.{ext}',dpi=260,bbox_inches='tight')
plt.close(fig)
for i,model in enumerate(models):
    fig=plt.figure(figsize=(6,5.6),layout='constrained');plot_one(fig.add_subplot(111,projection='3d'),model,i)
    for ext in ['png','svg']:fig.savefig(OUT/f'{i+1:02d}_{model[0]}_三维摆放.{ext}',dpi=220,bbox_inches='tight')
    plt.close(fig)
(OUT/'摆放尺寸.json').write_text(json.dumps([dict(shape=m[0],x_mm=m[1],y_mm=m[2],z_mm=m[3],beam_axis='+y',center='reference point') for m in models],ensure_ascii=False,indent=2),encoding='utf-8')
print(OUT/'五种敏感体_三维摆放示意.png')
