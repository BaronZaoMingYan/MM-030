# Student-t VFI 论文网站

双击 `index.html` 即可在本地打开。所有页面内容、插图、视频和交互都从本地加载，无需安装依赖或启动服务器。首页的 Public Results 按钮会打开主文第一页给出的 Google Drive 结果文件，页脚的设计参考链接也会打开外部网站。

## 发布

`student-t-vfi-site.zip` 是这一版网站的发布快照。解压后，将内含的文件和文件夹按原有层级放进静态站点的发布目录，让 `index.html` 位于该目录顶层即可。页面支持部署到 GitHub Pages 的项目子路径。

发布包仅包含以下内容，未收录旧版视频、视频工程、渲染中间文件或原始数据目录。

- `index.html`、`style.css`、`app.js` 和 `benchmarks.js`
- `assets/` 下的插画、视频封面、论文图和插帧对比 PNG
- `files/` 下的主文和 BibTeX
- `intro-demo/outputs/Student_t_Overview.mp4` 这一份 72 秒的英文成片，封面为 `assets/overview-poster.jpg`

如修改了页面，可直接发布上述文件。已有 ZIP 不会自动同步修改。公开前请确认稿件、视频和示例图可以对外发布。

## 维护

- 网站使用 Student-t VFI 作为页面简称，主文使用 `files/paper.pdf`。
- 需要替换论文时，更新 `files/paper.pdf`。正式发表后同步更新 `files/citation.bib` 和 `index.html` 中的 `#bib` 文本，目前为手稿引用。代码、DOI 或预印本地址确认后，可在首页资源按钮中补充。
- `benchmarks.js` 对应主文表 I 和表 II，每项保留 PSNR、SSIM 和来源标记。表格的浅蓝条表示数值在本列最小值和最大值之间的相对位置。绿色标示列最佳值。消融实验使用的训练和测试划分单独展示。
- 消融实验一直接展示主文 PDF 的图 7 和表 IV，图片为 `assets/figures/training-loss.png` 和 `assets/figures/ablation-table.png`，点击可放大。两张图片分别链接到页面内的 `#training-loss` 和 `#ab-scores` 位置。
- 对比图取自本地同一场景的插帧输出。车流、海鸥、帆船、人行横道、滑板场、绳索分别对应 `MulimgViewer` 里的 `0033`、`0027`、`0001`、`0145`、`0093` 和 `0194`。图片保留原始像素，拖动分界线和 2 倍放大均由浏览器完成。
- Motivation 展示图 1 的训练现象并提出问题。Overview 内嵌视频和方法图，英文字幕和章节时间写在 `app.js` 与 `index.html` 中。视频分镜、局部误差统计与渲染说明见 [视频工程](intro-demo/README.md)。
- 页面内部链接可直接使用 `#motivation`、`#overview`、`#film`、`#method`、`#compare`、`#results`、`#ablation` 或 `#cite`。
