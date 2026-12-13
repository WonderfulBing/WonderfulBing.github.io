γ辐射场研究04复现包

1. 安装Python 3.11+，执行 python -m pip install -r requirements.txt
2. 在解压目录执行 python reproduce.py
3. 查看generated/data、generated/figures及numerical_verification.json。
该命令不启动MCNP。

仅重画：先python scripts/analyze.py，再python scripts/figureN.py。
原始脚本在scripts/legacy中，新入口已整理依赖并使用相对路径。

重跑输运：自己准备合法MCNP5与mcplib04核库；分别复制inputs/1m、2m、3m/input.i到新运行目录，在目录中执行：
mcnp5 i=input.i o=out.o r=run.r meshtal=mesh.txt
不要覆盖raw存档。核库DATAPATH与xsdir按本机配置；程序和核库不在包内。

图1、3为几何示意。图2、4、5是数据重绘版，不宣称像素与Word原图完全一致。paper/中稿内图片与全文为04稿依据。
五个公式的TeX在formulas/equations.tex，网页用矢量SVG呈现。
完整来源、限制、数值验证和公开前确认项见博客与docs/sources.json。

文件校验：python verify_files.py。该校验验证包内文件SHA256，不代表物理模型已被实验验证。
