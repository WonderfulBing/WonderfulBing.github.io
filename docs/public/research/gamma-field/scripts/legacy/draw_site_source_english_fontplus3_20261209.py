"""Rebuild Figure 1 from its geometry generator; English labels, all text +3 pt."""
from pathlib import Path
import ast,os
B=Path(r'D:\工作\2.均匀性研究')
OUT=B/'04_后处理数据与分析/场地与源装置_字体增大3磅_20261209'
OUT.mkdir(parents=True,exist_ok=True)
os.environ['MPLCONFIGDIR']=str(OUT/'matplotlib')
source=B/'06_代码与脚本/01_绘图与建模示意/draw_site_source.py'
code=source.read_text(encoding='utf-8').split("for suffix in ['png','pdf','svg']:")[0]
code='\n'.join('OUT=Path('+repr(str(OUT))+')' if line.startswith('OUT=Path(') else line for line in code.splitlines())
exec(compile(code,str(source),'exec'))
translation=B/'08_历史验证与排版检查/排版检查与历史工作文件/submission_20261121/english_figures.py'
tree=ast.parse(translation.read_text(encoding='utf-8'))
mapping=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='mapping' for t in n.targets))
from matplotlib.text import Text
if fig._suptitle:fig._suptitle.remove()
for t in fig.findobj(Text):
    value=t.get_text()
    t.set_text(mapping.get(value,'\n'.join(mapping.get(line,line) for line in value.split('\n'))))
    text=t.get_text()
    for axis in 'XYZ':text=text.replace(axis+'（m）',axis+' (m)').replace(axis+'（cm）',axis+' (cm)')
    t.set_text(text);t.set_fontfamily('Arial');t.set_fontsize(t.get_fontsize()+3)
# Keep the enlarged multiline annotations clear of the surrounding geometry.
for ax in axes.flat:
    for t in ax.texts:
        if t.get_text().startswith('Virtual cone apex'):
            t.set_position((-274,157));t.set_fontsize(11)
        elif t.get_text()=='Six W-alloy diaphragms':
            t.set_position((-241,173))
        elif t.get_text().startswith('Diaphragm 6 outlet'):
            t.set_position((-216,148.5))
        elif t.get_text().startswith('Inner R ='):
            t.set_position((-1.7,3.5))
for suffix in ['png','pdf','svg']:
    fig.savefig(OUT/f'图1_场地与源装置纵剖面_字体增大3磅.{suffix}',dpi=300,bbox_inches='tight',pad_inches=.15)
plt.close(fig)
print(OUT/'图1_场地与源装置纵剖面_字体增大3磅.png')
