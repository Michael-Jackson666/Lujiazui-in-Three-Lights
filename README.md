<h1 align="center">浦江三时 · 陆家嘴</h1>

<p align="center"><em>Lujiazui in Three Lights</em></p>

<p align="center">
  <strong><a href="https://www.bilibili.com/video/BV1EDUUzVEZQ/">▶ 在哔哩哔哩观看完整短片 · 60 秒</a></strong>
</p>

<p align="center">
  <a href="https://www.bilibili.com/video/BV1EDUUzVEZQ/" title="在哔哩哔哩观看《浦江三时 · 陆家嘴》"><img src="images/03-dusk.webp" width="100%" alt="点击观看完整短片。夕阳下，黄浦江绕过陆家嘴，东方明珠在画面右侧亮起"></a><br>
  00:34 · 日落，黄浦江在三座塔身后转弯
</p>

<p align="center">
  <strong>三个时刻、三个视角、一座城市。</strong><br>
  白昼云影、华灯初上、夜晚璀璨。
</p>

从外滩望过去，上海中心、环球金融中心和金茂大厦挨得很近。走到三座楼中间，抬头还能看见多大一片天？

我用代码在 Blender 里搭起陆家嘴，拍了这部一分钟的 CG 短片。等天黑了，我沿着白天和黄昏走过的路线，又拍了一遍。

<p align="center">
  <a href="docs/production.md">七幅画面的机位</a>　·　<a href="src/">场景源码</a>　·　<a href="tools/build.py">重建脚本</a>
</p>

## 01　仰望

白云从一面玻璃游到另一面。天黑后，金色的灯带沿着上海中心一圈圈向上盘旋。

<p align="center">
  <a href="images/01-day.webp"><img src="images/01-day.webp" width="49%" alt="从三座塔楼之间垂直仰望，蓝天和白云映在玻璃幕墙上"></a>
  <a href="images/06-night.webp"><img src="images/06-night.webp" width="49%" alt="同一仰角的夜空下，金色窗灯沿上海中心弯曲的外墙向上延伸"></a><br>
  00:01 · 云影　／　00:46 · 金线
</p>

## 02　借景

从环球金融中心楼顶的梯形开口望去，恰好能看见东方明珠。入夜，连画框也亮了。

<p align="center">
  <a href="images/04-dusk.webp"><img src="images/04-dusk.webp" width="49%" alt="暮色中，环球金融中心楼顶的梯形开口框住远处的东方明珠"></a>
  <a href="images/05-night.webp"><img src="images/05-night.webp" width="49%" alt="深紫色的夜空中，东方明珠亮起，四周是发光的梯形边框"></a><br>
  00:22.16 · 余晖　／　00:50 · 紫光
</p>

## 03　隔江

回到外滩。白天，我顺着东方明珠望向塔尖。夜里，目光却落在了江面上那一抹紫色里。

<p align="center">
  <a href="images/02-day.webp"><img src="images/02-day.webp" width="49%" alt="从外滩隔江望向浦东，晴空下的东方明珠与陆家嘴三座高楼"></a>
  <a href="images/07-night.webp"><img src="images/07-night.webp" width="49%" alt="同一段天际线入夜，东方明珠的紫光和楼群的金色灯火倒映在黄浦江上"></a><br>
  00:06 · 晴空　／　00:57.5 · 倒影
</p>

## 在 Blender 里重建陆家嘴

我在 Codex 的协助下用 Python 搭建街区、设计运镜，再用 Blender Cycles 渲染。七幅画面均截自成片，可查看[封面原图](images/03-dusk.webp)，或点击上方三组对照图放大。

安装 Python 3 和 Blender 后，在仓库根目录运行这条命令，就能从封面机位开始。制作时使用 Blender 5.3.1。

```sh
python3 tools/build.py study --preview
```

打开 `scenes/Study.blend`，时间轴停在**第 721 帧**。按数字小键盘 **0** 切换相机视图。把时间轴拖到**第 437 帧**，就能从环球金融中心的开口望见东方明珠。

离线版使用 1K 天空，三套成片灯光使用按需下载的 4K 天空。

| 主题 | 核心源码 |
| --- | --- |
| 建筑 | [三座塔](src/landmarks.py) · [东方明珠](src/district.py) · [外滩钟楼](src/bund_detail.py) |
| 光影 | [三套灯光](src/sunlight.py) · [空气透视](src/air.py) · [江面与夕阳](src/polish.py) |
| 运镜 | [相机轨迹](src/cinematography.py) · [分镜顺序](src/story.py) |
| 后期 | [换光转场](src/bridge.py) · [时域滤波](src/steady.cpp) · [剪辑](src/encode.py) |

[机位表与制作步骤](docs/production.md)记录了七幅画面的焦距、帧号和完整剪辑顺序。仓库保留重建画面所需的核心源码与数据，省去预生成工程、视频、配乐文件和渲染缓存。

### 制作与署名

**上海 · 陆家嘴**　｜　60 秒 · 1920 × 1080 · 24 fps

- **配乐**　[《Omega》](https://www.scottbuckley.com.au/library/omega/) · Scott Buckley · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。片中对原曲做了节选、重排、交叉淡化与混音。
- **地图**　© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)（[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)）· © [OpenMapTiles](https://openmaptiles.org/) · [OpenFreeMap](https://openfreemap.org/)
- **天空**　[Poly Haven](https://polyhaven.com/) HDRI · Greg Zaal、Jarod Guest、Dimitrios Savva · [CC0](https://polyhaven.com/license)

[素材出处与授权范围](THIRD_PARTY.md)　·　[创作参考《Edinburgh Through the Lens》](https://github.com/w1379/Edinburgh-Through-the-Lens)
