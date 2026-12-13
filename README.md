# 星幕巡游 · Starlit Parade

从一张插画制作两段 **8 秒无缝循环动画**。白鸽衔起蓝丝，纸牌掠过金边，八盏灯让高光沿着发梢和王冠移动。

**[在线观看与贴图对照](https://ling99ll.github.io/starlit-parade-blender/)**　·　[下载完整工程 ZIP](https://github.com/ling99LL/starlit-parade-blender/releases/download/v1.0.0/Starlit-Parade-v1.0.0.zip)　·　[下载独立 Blender 文件](https://github.com/ling99LL/starlit-parade-blender/releases/download/v1.0.0/Starlit-Parade.blend)

<p align="center">
  <a href="https://ling99ll.github.io/starlit-parade-blender/"><img src="docs/media/card.webp" width="38%" alt="星幕巡游，金边立体卡牌"></a>
  <a href="https://ling99ll.github.io/starlit-parade-blender/"><img src="docs/media/wall.webp" width="38%" alt="星幕巡游，满屏竖版壁纸"></a>
</p>

<p align="center">Blender 5.3.1　 /　 2.5D　 /　 30 fps　 /　 9∶16</p>

[金边绘卡 MP4](https://github.com/ling99LL/starlit-parade-blender/releases/download/v1.0.0/Starlit-Parade-Card.mp4)　·　[满屏壁纸 MP4](https://github.com/ling99LL/starlit-parade-blender/releases/download/v1.0.0/Starlit-Parade-Wallpaper.mp4)　·　[全部版本与校验值](https://github.com/ling99LL/starlit-parade-blender/releases)

## 先看成片

下载并解压完整工程后，双击 [循环预览.html](循环预览.html)。选「金边绘卡」或「满屏壁纸」可在同一播放位置切换镜头。浏览器若阻止自动播放，点视频的播放按钮即可。也可直接打开以下两个 MP4。

| 版本 | 画面 | 镜头 | 观看细节 |
| --- | --- | --- | --- |
| [金边绘卡](renders/Starlit-Parade-Card.mp4) | 1440 × 2560 | 透视，左右各 18° | 第 2 秒和第 6 秒左右转到两侧。右下角的白鸽会飞出金边。 |
| [满屏壁纸](renders/Starlit-Parade-Wallpaper.mp4) | 1080 × 1920 | 正交，左右各 11.5° | 略裁四周，取消画框与外部星轨，保留角色、丝带和烟花。 |

两版均为 9∶16、30 fps、8 秒、H.264、BT.709，无音轨。第 1 至 240 帧编码入片，第 241 帧仅用于检测接缝。开启播放器的单曲或单文件循环即可重复观看。

[卡面静帧](renders/Starlit-Parade.png) · [壁纸静帧](renders/Starlit-Vertical.png) · [白模研究](renders/Relief-study.png)

## 动画是怎样做出来的

1. [构建浮雕](scripts/relief.py)。将推断的深度写入几何节点，平滑深度跳变，再用局部约束保持手杖笔直、脸部轮廓稳定。
2. [拆分前景](scripts/flight.py)。用原画纹理制作三只白鸽和四张纸牌，控制翅膀形态和飞行轨迹。补底图填充它们移开后留下的空隙。
3. [布置舞台](scripts/stage.py)。金属边框和星轨使用独立几何，细丝带跟随鸽喙。八组烟花在城堡上空依次绽开。
4. [设置灯光与镜头](scripts/motion.py)。法线决定发丝和衣褶的受光方向，粗糙度控制高光的宽度。两个镜头共用同一条时间轴。

## 编辑工程

用 Blender 5.3.1 打开 [星幕巡游.blend](星幕巡游.blend)。两套场景共用原画、前景、灯光和动作，原图与四张贴图都内嵌在工程中。右上角的「场景」选择器可切换镜头。「说明」工作区内有中文操作说明。

- 默认打开为轻量实体预览。按空格查看运动，数字小键盘 0 返回相机。实体预览用补底图避免重复出现静止飞鸟，无法显示全部材质和灯光。成片保留原画纹理，只在移开的物体下面局部混入补底。
- 选中「01   星幕巡游   ·   插画浮雕」查看几何节点修改器。浮雕高度 0.51，平滑 64 次，法线强度 0.92，受光比例与粗糙度影响均为 1。将白模对照调至 1 可观察光照。将受光比例调至 0 可查看原色。
- 「00   总控」里的自定义属性可以调节卡牌的运镜、冷暖轮廓、珠光反射和斜向扫光。第 61、121、181 帧分别适合查看冷光、暖光与紫色轮廓光。
- 三只鸽子的翅膀由形态键驱动，蓝丝线为跟随鸟喙的曲线。四张牌有独立的升降、倾斜和转动。八组焰火和星芒按原画位置布置。
- 来源只有单幅正面插画。角色本体是有厚度变化的浮雕，背面和被遮挡的完整三维结构并未重建。过大的侧视角可能拉伸轮廓或露出补底边界。

## 原画与贴图

原画由项目方提供，编号 152028950。工程内的原画副本与输入文件 SHA-256 一致。四张辅助贴图均用内置 ImageGen 以该图为参考生成，[英文提示词](maps/prompts.txt)按用途列出。生成图为视觉估计，细小线条与原画可能存在局部偏差。

| 文件 | 分辨率 | 颜色空间与作用 |
| --- | --- | --- |
| [原画](maps/152028950_p0.jpg) | 2268 × 4032 | sRGB，主画面及前景纹理 |
| [深度](maps/depth.png) | 941 × 1672 | Non-Color，近白远黑，几何节点沿局部 Z 轴置换 |
| [法线](maps/normal.png) | 941 × 1672 | Non-Color，正 Y 向上，以画面正面为基准解码 |
| [粗糙度](maps/roughness.png) | 941 × 1672 | Non-Color，深色光滑，指数 1.31，重新映射至 0.18–0.88 |
| [补底](maps/clean.png) | 941 × 1672 | sRGB，在移走白鸽和纸牌的位置补充背景 |

深度图与原画共用归一化 UV。边缘、脸部、手与杖身另有局部高度约束。调整构图或替换原画时，需要同步修改 scripts/relief.py、flight.py 和 stage.py 中锚定于原画的轮廓及坐标。

## 渲染说明

工程保留 EEVEE 材质与合成节点，三张 PNG 静帧由 EEVEE 输出。两段 MP4 通过下方 CPU 流程导出。无需安装插件即可打开工程。

两段 MP4 使用项目内的 [CPU 渲染器](scripts/starlit.c)。Blender 每帧提供求值后的几何、形态键、变换、相机和八盏灯，starlit.c 完成三角形光栅化、深度测试、纹理采样、漫反射和镜面光照、辉光与色调映射。该渲染器针对本工程编写，金属高光、抗锯齿与辉光和 EEVEE 略有差别。任意新增的着色节点和改变拓扑的动画不会自动转换。

### 可选的 CPU 复现步骤

只看视频或编辑工程无需安装 Python 依赖。复现时在此目录打开 PowerShell，确保 Blender 5.3.1 和 Python 3.11 可从命令行调用。如果 Blender 未加入 PATH，将第一行的值改为实际 blender.exe 路径。帧缓存约占 4.2 GB。更改动画后请换用新的缓存目录，避免复用旧帧。

```powershell
$blender = 'blender'
$cache = Join-Path $env:TEMP ('Starlit-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $cache | Out-Null
python -m venv "$cache\tools"
$python = "$cache\tools\Scripts\python.exe"
& $python -m pip install numpy==2.4.6 av==18.1.1 ziglang==0.13.0
& $python -m ziglang cc -O3 -ffast-math -march=native -shared -o "$cache\starlit.dll" scripts/starlit.c
& $blender -b --factory-startup -t 4 "星幕巡游.blend" --python-exit-code 1 -P scripts/cpu.py -- --cache "$cache" --frames 1:241 --jobs 4
& $python scripts/encode.py --cache "$cache" --output "$cache\movies" --threads 2
```

重复执行渲染命令时会跳过已有的完整帧。只需要一个版本时，在最后两条命令末尾都加上 `--scene card` 或 `--scene wall`。编码器会防止覆盖已有成片。新视频位于缓存目录的 movies 子目录。

### 可选的工程重建与检查

以下命令使用相对路径生成新工程并检查内嵌贴图、驱动、浮雕和循环姿态。请选用尚未存在的输出文件名。无需重新调用图片生成服务。

```powershell
& $blender -b --factory-startup -t 2 --python-exit-code 1 -P scripts/build.py -- "重建版.blend"
& $blender -b --factory-startup -t 2 "重建版.blend" --python-exit-code 1 -P scripts/render.py -- renders preflight
```

## 工程验证

两段 MP4 均已逐帧解码验证，帧数、时间戳及分辨率正确。两个场景的第 1 帧与第 241 帧未压缩 RGB 逐字节相同。把单独的 .blend 放入不含贴图的目录后，第 1、121、241 帧的 CPU 复渲结果与原始输出完全一致。

## 授权与署名

代码采用 [MIT 许可](LICENSE)。原画、贴图、提示词、Blender 工程、视频及静帧的使用范围见[素材与署名](ASSET_NOTICE.md)。

同系列作品 · [红心与月相](https://github.com/ling99LL/hearts-and-moons-blender)
