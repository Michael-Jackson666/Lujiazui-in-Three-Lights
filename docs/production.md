# 从一张静帧回到机位

[回到作品首页](../README.md)　·　[场景源码](../src/)　·　[素材出处](../THIRD_PARTY.md)

首页按视角排图，短片按时间剪辑。想在 Blender 中复现一幅画面，先选时段，再跳到表里的场景帧。相机和焦距都已设好关键帧。

| 成片时间 | 静帧 | 时段 | 机位 | 场景帧 | 焦距 |
| --- | --- | --- | --- | ---: | ---: |
| 00:34 | [落日全景](../images/03-dusk.webp) | sunset | 08 向西 | 721 | 26 mm |
| 00:01 | [仰望 · 云影](../images/01-day.webp) | cloud | 02 天心 | 121 | 17 mm |
| 00:46 | [仰望 · 金线](../images/06-night.webp) | violet | 02 天心 | 145 | 17 mm |
| 00:22.16 | [借景 · 余晖](../images/04-dusk.webp) | sunset | 05 框景 | 437 | 41.49 mm |
| 00:50 | [借景 · 紫光](../images/05-night.webp) | violet | 05 框景 | 433 | 40.05 mm |
| 00:06 | [隔江 · 晴空](../images/02-day.webp) | cloud | 06 江面 | 529 | 21.46 mm |
| 00:57.5 | [隔江 · 倒影](../images/07-night.webp) | violet | 06 江面 | 517 | 21.61 mm |

影片从第 0 秒起算，Blender 从第 1 帧起算。机位 08 的动画从第 673 帧开始，剪到成片的第 32 秒。再走 48 帧，正好是落日封面。表中 00:22.16 对应成片从零计数的第 532 帧，实际时间约为 22.167 秒。

## 先看一个机位

在仓库根目录运行。外部 Python 只用标准库，场景脚本使用 Blender 自带的 Python、NumPy 和 Cycles。已在 macOS、Blender 5.3.1 上验证。脚本会从 `PATH` 和 macOS 默认安装位置寻找 Blender，也可将环境变量 `BLENDER` 指向可执行文件。

```sh
python3 tools/build.py study --preview
```

断网也能运行。打开 `scenes/Study.blend`，或直接查看 `renders/study/study-0721.png`。实体视图用于检查几何，按 **F12** 查看玻璃反射和灯光。预览图为 960 × 540、8 采样，工程保留 1920 × 1080 和 24 fps。

试着把场景帧从 385 拖到 480。相机在移动，东方明珠在开口中也会偏移。调整[第 05 号机位](../src/cinematography.py)中的位置、目标点和焦距，可以控制塔尖与边框之间的距离。

## 换一套光线

```sh
python3 tools/build.py all --fetch --preview
```

首次运行从 Poly Haven 下载三张 4K HDRI，共约 53 MiB。脚本核对[文件大小与 SHA-256](../data/skies.json)，再把天空打包进本地场景。生成的三个工程为 `scenes/Film-cloud.blend`、`scenes/Film-sunset.blend` 和 `scenes/Film-violet.blend`。

也可以只生成一个时段。例如 `python3 tools/build.py violet --fetch --frame 433 --preview` 直接拍摄紫色框景。脚本默认保留已有的同名工程。需要重新生成时，先另存手工修改，再加 `--replace`。

每个工程有 10 台相机，每台连续运动 96 帧。影片从每套光线里选了五个镜头，每个镜头 4 秒。

| 时段 | 第 1 镜 | 第 2 镜 | 第 3 镜 | 第 4 镜 | 第 5 镜 |
| --- | --- | --- | --- | --- | --- |
| 00–20 秒 · 白昼 | 02 天心 | 06 江面 | 10 钟楼 | 07 陆家嘴 | 05 框景 |
| 20–40 秒 · 薄暮 | 05 框景 | 04 云端 | 10 钟楼 | 08 向西 | 07 陆家嘴 |
| 40–60 秒 · 入夜 | 07 陆家嘴 | 02 天心 | 05 框景 | 10 钟楼 | 06 江面 |

第 20 秒的切点留在环球金融中心的开口里，第 40 秒的切点留在三塔正面。两次都从相邻时段[借用同一台动画相机](../src/bridge.py)，在切点前后各补 12 帧另一套光线。剪辑时用余弦曲线叠化，建筑保持对齐，全片仍是 1,440 帧。

## 可选的完整画面剪辑

只看模型和机位可以到此为止。下面的步骤会在本地生成数 GB 的序列，渲染耗时取决于设备。先生成三个 4K 天空工程，再运行以下命令。

```sh
python3 tools/film.py render
python3 tools/film.py edit --encode
```

- `render` 默认使用 CPU，支持 Apple Metal 的设备可以加 `--metal`。输出 1,440 张主画面和 48 张转场补帧。再次运行时会跳过完整帧。
- `edit` 用 [Blender 视频序列编辑器](../src/encode.py)生成 `scenes/Edit.blend`。`--encode` 另存 `exports/Lujiazui.mp4`，输出为 **60 秒无声画面**。原片音乐及修改记录见[配乐说明](../THIRD_PARTY.md)。
- 若要采用原片的减闪处理，在渲染结束后先运行 `python3 tools/film.py filter`，再用 `python3 tools/film.py edit --stable --encode` 完成剪辑。滤波需要 C++17 和 libpng，可通过 `pkg-config` 或 `PNG_HOME` 指定依赖。程序在每个镜头内部对齐相邻帧，避免把切点两侧的内容混在一起。

修改模型、材质或相机后，把相关的 `renders/full`、`renders/bridges` 和 `renders/stable` 旧帧移到备份目录再重渲。剪辑工程引用本地序列，需保留相对目录。
