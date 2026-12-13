from pose_sphere import *
from matplotlib.text import Text
plt.rcParams.update({'font.family':'Arial','font.size':7,'pdf.fonttype':42,'svg.fonttype':'none'})
fig=plt.figure(figsize=(7.2,4.92))
positions=[(x,y,.31,.43) for y in [.48,.025] for x in [.015,.345,.675]]
for i,(model,position) in enumerate(zip(models,positions)):
    ax=fig.add_axes(position,projection='3d')
    if i==5:sphere(ax)
    else:plot_one(ax,model,i)
    # These functions draw the original geometry; typography is set uniformly below.
    ax.title.set_position((.5,.98))
    for t in ax.texts:
        if t.get_text().startswith('长度'):
            # Avoid placing the enlarged English word across the dimension line.
            p=list(t.get_position_3d());p[2]-=.025*max(model[1:]);t.set_position_3d(p)
for t in fig.findobj(Text):
    s=t.get_text()
    for cn,en in [('1 L 球形电离室等效球','1 L equivalent air sphere'),('正方体','Cube'),('长方体','Cuboid'),
                  ('圆柱体','Cylinder'),('球心 C','Center C'),('中心 C','Center C'),
                  ('射束 +y','Beam +y'),('直径','Diameter'),('长度','Length'),('：',': '),('Φ','Ø')]:
        s=s.replace(cn,en)
    t.set_text(s);t.set_fontfamily('Arial');t.set_fontsize(7)
    if s.startswith('Diameter'):
        t.set_text(s.replace('Diameter ', 'Diameter\n'))
        t.set_ha('right')
    assert not any('\u4e00'<=c<='\u9fff' for c in s),s
    assert t.get_fontsize()==7
for ext in ['png','pdf','svg']:
    fig.savefig(OUT/f'figure3.{ext}',dpi=450)
plt.close(fig)
print(OUT)
