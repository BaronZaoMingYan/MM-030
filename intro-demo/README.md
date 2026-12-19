# 视频插帧论文动画

## 当前网页版本

[英文成片](outputs/Student_t_Overview.mp4) 共 72 秒，1920 × 1080，25 fps。沿用原配乐，无旁白。[分镜预览](work/overview-storyboard.jpg) 和 [英文字幕](outputs/Student_t_Overview.en.srt) 可分别打开。

| 时间 | 画面 |
| --- | --- |
| 00:00 | 第 384、400 帧作为输入，合成第 392 帧。 |
| 00:04.8 | 比较预测和真值。用同一滑板画面展示普通误差（ordinary errors）与极端误差（extreme errors）在训练中的变化，提出如何平衡两类误差贡献的问题。 |
| 00:16.2 | 继续追踪两个 16×16 区域的像素如何落到直方图里，对照中位数和第 95 百分位。 |
| 00:26.4 | 在相同横轴下比较高斯分布和 Student’s t 分布的密度、负对数似然与梯度。 |
| 00:42 | 局部统计拟合、参数蒸馏、推理时移除双头。 |
| 00:52.8 | 对齐比较滑板运动员抬起的手臂以及滑板与坡面的接触区域。三栏分别为 RIFE、Ours 和 Ground truth。 |
| 01:01.8 | 基准测试 PSNR 汇总，再回到滑板运动片段收尾。 |

## 误差与分布

全部实拍画面来自 SNU-FILM-L Extreme 的 YouTube_test/0012。第 392 帧的真值为 `work/motion/gt.png`。训练前后的预测分别为 `before.png` 和 `pred.png`，对应同一次实验的 pretrained 和 best_evaluation 下第 0133 个样本（从零计数）。第 9 秒展示此阶段微调前后的误差。两个局部区域持续用于训练前后对照、逐像素统计和参数拟合。论文图 1 和图 3 的原始取样位置与视频不同。

方法图中的参数图以该实验保存的检查点对第 384 和 400 帧重新推理得到。两幅参数图各自按对数值的第 1 至第 99 百分位着色。为保持训练前后对照一致，视频的预测图使用已存档的第 392 帧输出。局部对比使用 `rife.png`、`pred.png` 和 `gt.png` 的相同坐标与缩放比例。

对每个像素先计算 RGB 向量差 e，再取欧氏长度 r。画面以 8 位 RGB 的数值单位显示。同一行的 256 个点对应 256 个像素，横轴每组宽 4。百分位由原始 r 值计算，不经过分箱。坐标从左上角的零点起算。

| 区域 | 左上角 (x, y) | 中位数 | 第 95 百分位 | 拟合 θ | 拟合 ν |
| --- | --- | --- | --- | --- | --- |
| A | (640, 368) | 6.164 | 13.454 | 13.19 | 6.04 |
| B | (752, 352) | 6.364 | 103.957 | 6.67 | 0.85 |

第 95 百分位之比约为 7.73，画面显示 7.7 倍。这个比值只描述此处的两块区域。拟合沿用论文的散布矩阵 θI₃，按 24 个候选自由度分别迭代估计尺度，选平均负对数似然最低的一组。若将 RGB 归一化至 [0,1]，则 r 除以 255，θ 除以 255²，ν 不变。

00:26.4 起采用 θ = 1 和 ν = 4 演示模型原理。图中显示三维向量密度相对值 p(e)/p(0)，接着是相对最小值的损失增量和对误差的梯度幅值。前面的点阵直方图统计标量 r 的观测频数，两者含义不同。00:42 的参数表重新使用上述实测区域。右侧曲面固定 θ = 1，单独演示 ν 的作用。

## 消融实验一

消融实验一在网页中以静态论文插图展示。图 7 取自 `files/paper.pdf` 第 9 页，表 IV 取自第 8 页，均保留原版图题和表题。视频中不包含这一段。

## 重新渲染

从本目录运行以下 PowerShell 命令，依次生成分镜图、MP4 和网页封面。直接渲染只需原有的 `work/motion` 目录和 `work/score.wav`。如需重新提取滑板参数图和实验输出，可先通过 vfimamba 环境运行 `work/skateboard.py`，该步骤依赖原始实验目录、检查点及 GPU。

    & 'C:\Users\y\miniconda3\envs\rife\python.exe' work/overview.py
    & 'C:\Users\y\miniconda3\envs\rife\python.exe' work/overview.py --render

网页英文字幕保存在上一级的 `app.js`，章节时间保存在 `index.html`。改动分镜时请同步更新网页、独立字幕和发布包。

## 旧版

前一版为 outputs/VFI_Technical_Film.mp4（72 秒，1080p，25 fps）。分镜预览见 work/verified.png。

在 work 目录运行 short.py 可生成分镜预览。渲染命令如下，重新渲染会覆盖同名成片。

    & 'C:\Users\y\miniconda3\envs\rife\python.exe' short.py 'C:\Users\y\miniconda3\envs\rife\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe'

配乐为 score.wav，生成脚本为 score.py。滑板与其他实验素材在 motion 中。两个源码压缩包保存在 outputs 中。

初版为 outputs/Student-t_VFI.mp4，包含中文讲解。初版脚本为 work/film.py，说明见 work/README.txt。
