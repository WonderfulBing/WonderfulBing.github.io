from pose_base import *
diameter=2*(3*1_000_000/(4*np.pi))**(1/3)
models=models+[('1 L等效空气球',diameter,diameter,diameter)]
def sphere(ax):
    ax.computed_zorder=False
    M=diameter;R=M/2;t=.12*M
    u=np.linspace(0,2*np.pi,65);v=np.linspace(0,np.pi,33)
    uu,vv=np.meshgrid(u,v)
    xx=R*np.sin(vv)*np.cos(uu);yy=R*np.sin(vv)*np.sin(uu);zz=R*np.cos(vv)
    from matplotlib.colors import to_rgba
    fc=np.empty(xx.shape+(4,));fc[yy<0]=to_rgba(FRONT,.48);fc[yy>=0]=to_rgba(BLUE,.48)
    ax.plot_surface(xx,yy,zz,facecolors=fc,linewidth=0,shade=False,antialiased=True)
    ax.plot_wireframe(xx,yy,zz,rstride=8,cstride=8,color=EDGE,linewidth=.4,alpha=.3)
    dim(ax,(-R-t,0,-R),(-R-t,0,R),f'直径 {diameter:.2f} mm',shift=(-2*t,-t,0))
    ax.quiver(0,-R-.65*M,0,0,.50*M,0,color=BEAM,arrow_length_ratio=.17,linewidth=2)
    ax.text2D(.04,.17,'射束 +y',color=BEAM,ha='left',va='center',fontsize=12,transform=ax.transAxes)
    ax.plot([0,0],[-R,R+.22*M],[0,0],color=BEAM,ls='--',lw=1)
    ax.scatter([0],[0],[0],s=22,color='#B22528',depthshade=False,zorder=10)
    ax.text(0,0,.14*M,'球心 C',color='#B22528',fontsize=11,ha='center',zorder=11)
    ax.set_title(f'(f) 1 L 球形电离室等效球\nΦ{diameter:.2f} mm',fontsize=13,pad=0,linespacing=1.5)
    ax.set(xlim=(-.95*M,.95*M),ylim=(-R-.82*M,R+.35*M),zlim=(-.85*M,.85*M))
    ax.set_box_aspect((1.9,2.17,1.7),zoom=1.12)
    ax.view_init(elev=24,azim=-57);ax.set_axis_off()