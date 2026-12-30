# 时间间隔感知的时序图像扫描与分类

基于轻量 Mamba 风格选择性状态空间模块，对格拉姆角和场（GASF）时序图像开展**时间间隔感知对角扫描**、**自适应选带**与**双尺度不确定性融合**实验。

> 说明：本仓库实现的是轻量 Mamba 风格模块（PyTorch + CPU），不依赖 `mamba-ssm`、`torchvision` 或 CUDA。

## 仓库内容

| 路径 | 说明 |
| --- | --- |
| `train.py` | 主训练脚本（15 组模型 × 5 随机种子） |
| `model.py` | 轻量 Mamba 风格模块与双尺度扫描模型定义 |
| `dataio.py` | 数据读取与 GASF 图像编码 |
| `matched.py` | 固定三带的双尺度逐行 / 按间隔对照实验 |
| `analyze.py` / `bands.py` / `stats.py` | 相关性分析、选带统计与汇总 |
| `route_test.py` / `verify_matched.py` | 冻结模型干预实验与结果核验 |
| `plots.py` / `report.py` | 图表与报告生成脚本 |
| `TRAIN.ts` / `TEST.ts` | ItalyPowerDemand 数据集 |
| `ArrowHead_*.ts` | ArrowHead 数据集 |
| `BasicMotions_*.ts` | BasicMotions 数据集 |
| `runs/` | 完整训练日志、预测结果、CSV 与模型权重（`.pt`） |
| `summary.csv` / `matched.csv` / `bands.csv` / `routes.csv` | 实验汇总结果表 |
| `定稿/` | 课程论文（Word / PDF）与课程汇报（PPT / PDF） |
| `复现说明.txt` | 原始中文复现说明 |

## 环境与复现

- Python 3.13（64 位）
- Windows（CPU 即可运行）
- 主要依赖：`torch==2.7.1`、`numpy==2.2.6`

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 1. 直接核验已保存结果

```bash
python verify_matched.py
python stats.py
python route_test.py
```

### 2. 完整重新训练与分析

> 注意：重训会覆盖 `runs/` 与汇总 CSV 中的同名结果。

```bash
python train.py
python analyze.py
python matched.py
python route_test.py
python bands.py
python stats.py
python verify_matched.py
```

如需重绘图像或生成可编辑 Word 报告，请额外安装 `Pillow` 和 `python-docx` 后运行：

```bash
python plots.py
python report.py
```
