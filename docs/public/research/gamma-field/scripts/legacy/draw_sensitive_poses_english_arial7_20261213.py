"""Six-panel sensitive-region geometry, English labels in Arial 7 pt.

Uses the geometry functions in the two original drawing scripts in this folder.
Exports at 7.2 x 4.92 inches; retain that size to retain 7 pt typography.
"""
from pathlib import Path
import os
B=Path(r'D:\工作\2.均匀性研究')
output=B/'04_后处理数据与分析/敏感体三维摆放_英文Arial7pt_20261213'
output.mkdir(parents=True,exist_ok=True)
os.environ['MPLCONFIGDIR']=str(output/'matplotlib')
source=B/'06_代码与脚本/01_绘图与建模示意/draw_sensitive_poses_with_sphere_20261201.py'
exec(compile(source.read_text(encoding='utf-8').split('\nfig=plt.figure(figsize=(12,8.2))')[0],str(source),'exec'))
OUT=output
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
    fig.savefig(OUT/f'五种敏感体与1L等效球_三维摆放_English_Arial7pt.{ext}',dpi=450)
plt.close(fig)
print(OUT)
