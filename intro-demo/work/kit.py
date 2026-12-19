from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
p=Path('../outputs/VFI_Technical_Film_Source.zip')
with ZipFile(p,'w',ZIP_DEFLATED,compresslevel=2) as z:
 for f in ['short.py','score.py','score.wav','intro.png','AB11.png','method.png']:
  z.write(f)
 for f in Path('motion').glob('*'):
  if f.stem.isdigit():
   if not (334<=int(f.stem)<=384 or int(f.stem)>=400):continue
  elif f.stem not in 'gt pred error mask pic13 pic3 pic5 pic9 pic21 pic39 pic26'.split():continue
  z.write(f)
 z.writestr('README.txt','''Student’s t · 72 秒技术短片
Windows / Python 3 / Pillow / OpenCV / NumPy / FFmpeg
需要系统字体 Arial、Georgia、微软雅黑、Consolas、Segoe UI、Bahnschrift。
在解压目录下执行 python short.py 生成分镜预览。执行 python short.py "FFmpeg.exe的完整路径" 输出到上一级的 outputs 文件夹，同名视频会被替换。
score.wav 为原创立体声配乐。执行 python score.py 可重新生成。
短片由 15 段构成，每段 120 帧，25 fps。主时间线在 short.py 的 main()。
素材与口径
滑板原始序列来自 SNU-FILM-L Extreme / YouTube_test / 0012。输入为 00384 和 00400，中间预测为 00392。开场及结尾连续镜头使用数据集原始帧，插帧结果标在画面中。
误差场基于预测与对应真实帧 RGB 通道绝对差的均值。mask 为数值最高的 5% 像素。线框地形经过平滑和高度缩放，表示误差的相对大小。
学生特征层和教师划分网格为示意，参数图取自图 2。梯度曲线对应式 7。样例对照取自图 8，基准和时序指标来自表 I、II 和图 6，按论文报告值制作。
结尾展示作者的 X-Test-L、Xiph-L 和 SNU-FILM-L 插帧结果，画面适配时有裁剪缩放。对外发布前请按各数据集的使用条款核对图像展示权限。'''.encode('utf-8-sig'))
with ZipFile(p) as z:print(len(z.namelist()),z.testzip())
