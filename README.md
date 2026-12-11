# 🧬 GDL-3D-Modeling · PEFC 气体扩散层三维随机建模

> 考虑**纤维重叠**与**非球形粘连剂桥接**的质子交换膜燃料电池（PEFC）气体扩散层（GDL）三维随机结构建模。

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557c)
![Tecplot](https://img.shields.io/badge/Export-Tecplot-orange)

<p align="center">
  <img src="docs/images/no_overlap_binder.png" width="85%" alt="GDL 三维模型：纤维 + 粘连剂">
</p>

## ✨ 特性

- 🎲 随机生成三维碳纤维网络（随机方向、盒体裁剪，可复现随机种子）
- 🔀 支持**纤维允许重叠 / 禁止重叠**两种堆叠方式
- 🧪 在纤维接触点处生成**粘连剂桥接**（非球形，沿纤维接触区域包覆）
- 📤 导出 Tecplot `.dat` 数据，并可调用 Tecplot 360 批量渲染 2D / 3D 视图

## 🖼️ 四种模型对比

| | 无粘连剂 | 有粘连剂 |
|:--:|:--:|:--:|
| **纤维不重叠** | ![](docs/images/no_overlap_no_binder.png) | ![](docs/images/no_overlap_binder.png) |
| **纤维重叠** | ![](docs/images/overlap_no_binder.png) | ![](docs/images/overlap_binder.png) |

### 🔍 粘连剂局部细节

<p align="center"><img src="docs/images/binder_detail.png" width="80%" alt="粘连剂细节"></p>

### 🎨 Tecplot 渲染

| 不重叠·有粘连剂 3D | 不重叠·有粘连剂 2D | 重叠·有粘连剂 3D |
|:--:|:--:|:--:|
| ![](docs/tecplot/no_overlap_binder_3d.png) | ![](docs/tecplot/no_overlap_binder_2d.png) | ![](docs/tecplot/overlap_binder_3d.png) |

## 🧭 建模流程

<p align="center"><img src="docs/images/flowchart.png" width="70%" alt="建模流程图"></p>

## 📁 目录结构

```text
.
├── scripts/
│   ├── fiber_geometry.py      # 几何核心：随机方向、线段裁剪、最近点、圆柱/粘连剂网格、Tecplot 导出
│   ├── 不重叠无粘连剂.py       # 案例 1
│   ├── 不重叠有粘连剂.py       # 案例 2
│   ├── 重叠无粘连剂.py         # 案例 3
│   ├── 重叠加粘连剂.py         # 案例 4
│   ├── detail_binder_view.py  # 粘连剂局部放大图
│   └── render_tecplot.py      # 调用 Tecplot 360 批量渲染
├── docs/                      # README 展示图片
```

## 🚀 快速开始

```powershell
pip install -r requirements.txt
cd scripts
python 不重叠有粘连剂.py
```

运行后在当前目录生成 `.dat`（Tecplot 数据）与 `.png` 预览图。
默认参数（见各脚本顶部）：计算域 `300 × 300 × 155`，纤维半径 `1.0`，粘连剂半径 `2.4`，随机种子固定，结果可复现。

> `render_tecplot.py` 依赖本地安装的 Tecplot 360，请先修改脚本中的 `TEC360` / `PREPLOT` 路径。


## 📚 论文

完整论文见 [paper/thesis.pdf](paper/thesis.pdf)（已移除含姓名的封面页）。
