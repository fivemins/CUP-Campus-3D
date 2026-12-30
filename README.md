# CUP-Campus-3D

用 Python 代码在 Blender 里重建的**中国石油大学（北京）三维校园**。几何、材质和树木全部由脚本生成，没有使用第三方模型和贴图。

> 个人作品，**不是学校官方项目**。依据公开照片、航拍和卫星影像重建，照片里看不到的部分是推测，不能当测绘或工程资料使用。

![校园鸟瞰](docs/images/Campus_Aerial_South.jpg)

| | |
|---|---|
| ![图书馆](docs/images/Hero_Library.jpg) 图书馆 | ![第五教学楼](docs/images/Hero_Main.jpg) 第五教学楼 |
| ![第一食堂](docs/images/Campus_Canteen1.jpg) 第一食堂 | ![学生活动中心](docs/images/Campus_StudentCentre.jpg) 学生活动中心 |
| ![荷花池](docs/images/Campus_EastPond.jpg) 东校区荷花池 | ![北门](docs/images/Campus_NorthGate.jpg) 北校区北门 |

## 直接逛

1. 安装 [Blender 5.2](https://www.blender.org/download/) 或更新版本。
2. 在 [Releases](https://github.com/fivemins/CUP-Campus-3D/releases/latest) 页面下载 `cup_campus_3d.blend`（约 626 MB）并打开。
3. 把鼠标放在三维视图里，按 `` Shift + ` `` 进入漫游，用 W A S D 移动，Shift 加速，鼠标左键确认退出。
4. 按 `N` → 视图，或在集合 `06_Cameras` 里选一个机位，按 `Ctrl + 小键盘 0` 切换过去，`F12` 渲染。

植被有三万多个实例，视口里默认只显示外框，渲染时才完整显示。场景较大，建议内存 16 GB 以上，渲染用独立显卡。

## 从代码生成

需要 Windows：招牌文字用到系统自带的华文行楷、华文新魏、方正舒体、楷体、黑体、Arial 和 Times New Roman。仓库不包含字体文件，换系统时要自己替换 `scripts/` 里的字体路径。

```powershell
# 生成场景，约 8–15 分钟，得到 cup_campus_sample.blend
blender -b --factory-startup --python-exit-code 1 -P scripts/build.py

# 渲染：输出目录 尺寸倍数 采样 机位
blender -b cup_campus_sample.blend -P scripts/render.py -- out 0.5 24 Hero_Library,Campus_Pool
```

- 代码结构、坐标和单位：[docs/开发说明.md](docs/开发说明.md)
- 每一处的依据、可信度和误差：[docs/考证记录.md](docs/考证记录.md)
- 一镜到底游览视频的航线和渲染：`scripts/film_onetake.py`

## 许可

- **代码**（`scripts/`）：[MIT](LICENSE)
- **模型、图片和文档**（`.blend`、`docs/`、`assets/`）：[CC BY-NC 4.0](LICENSE-MODEL.md)，可以分享和修改，须署名，不能商用

这两份许可只覆盖作者自己的创作。**校名、校徽、建筑和雕塑的相关权利属于各自的权利人**，用于商业或可能让人误以为是官方内容的场合，请先取得许可。

发现哪里和实际不一样，欢迎提 Issue；附上能公开的照片或说明位置最有帮助。
