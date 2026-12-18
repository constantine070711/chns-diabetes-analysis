<p align="center">
  <img src="docs/assets/readme-banner.png" alt="CHNS 2009 成人糖尿病相关因素分析：变量核验、多因素关联分析、内部验证与敏感性分析" width="100%">
</p>

<h1 align="center">CHNS 成人糖尿病相关因素分析</h1>

<p align="center">
  以真实调查数据为起点，呈现从研究问题、统计建模到结果解释的完整过程。
</p>

<p align="center">
  <a href="#quickstart">快速复现</a> ·
  <a href="#contributions">项目贡献</a> ·
  <a href="#findings">核心发现</a> ·
  <a href="docs/methods.md">研究方法</a> ·
  <a href="docs/findings.md">详细结果</a>
</p>

| **8,560 人** | **924 例** | **8,408 人** | **0.790** |
| :---: | :---: | :---: | :---: |
| 成人分析样本 | 糖尿病病例 · 10.79% | 主模型完整病例 | 内部验证集 AUC |

基于中国健康与营养调查（CHNS）2009 年成人样本，使用 Python 探索人口特征、肥胖及血脂指标与糖尿病患病的关联。项目从**课程提供的清洗后宽表**出发，完成变量核查、可解释建模、模型评价和六个额外分析场景，提供对应的数据、代码与研究结果。

> **阅读提示**：本项目研究调查时点的患病关联。数据缺少糖尿病分型信息，因此统一使用“糖尿病”描述结局；模型表现需结合校准结果及同一调查内的验证范围理解。

<a id="questions"></a>

## 研究围绕三个问题展开

1. **哪些因素有关联？** 年龄、肥胖和血脂等指标与糖尿病患病呈现怎样的关系？
2. **调整之后还成立吗？** 同时考虑其他变量后，哪些关联仍有统计证据？
3. **换一种分析设定呢？** 改变结局定义、肥胖指标或分析人群后，结论是否稳定？

<a id="contributions"></a>

## 项目团队完成了什么

| 分析环节 | 具体工作与分析判断 | 查看材料 |
| --- | --- | --- |
| **01 · 明确分析口径** | 映射字段、核对教育编码，构建年龄单位与教育哑变量；逐行校验综合结局与医生诊断、化验规则的一致性。 | [变量字典](data/variable_dictionary.csv) |
| **02 · 估计调整后关联** | 从基线描述与单因素分析进入固定变量集的 Logistic 回归，报告 OR、95% CI，并用 VIF 检查共线性。 | [主模型](results/main_model.csv) |
| **03 · 检验模型表现** | 联合评价 ROC/AUC、Bootstrap 区间与校准，按结局分层开展 70/30 内部验证。 | [模型评价图](figures/fig4_model_evaluation.png) |
| **04 · 检查结果稳健性** | 用腰围替代 BMI、更换结局定义、排除已诊断者并开展性别分层，比较六个额外场景中的方向与区间。 | [敏感性结果](results/sensitivity_results.csv) |

分析决策、代码与结果可以相互核对：**[研究方法](docs/methods.md) / [分析代码](analysis/run_analysis.py) / [全部结构化结果](results/results.json)**。数据采集与原始多表清洗归原数据提供方，项目贡献从课程清洗数据的分析准备与核查开始。

<a id="findings"></a>

## 核心发现

### 调整后关联：年龄、肥胖与血脂

<p align="center">
  <img src="figures/fig3_adjusted_or_forest.png" alt="多因素 Logistic 回归森林图：各因素的调整后优势比与 95% 置信区间" width="900">
</p>

<p align="center">
  <sub>点表示调整后 OR，线段表示 95% CI；虚线为 OR = 1，横轴采用对数坐标。</sub>
</p>

- **主要关联**：年龄、BMI、甘油三酯和 LDL-C 与患病呈正向关联，HDL-C 呈负向关联。主模型同时调整性别、教育、高血压和曾经吸烟等变量。
- **稳健性**：年龄和肥胖指标的关联在各场景中较稳定；部分血脂指标的统计证据随结局定义或人群选择变化。
- **解释范围**：OR 表示患病优势比，其变化不能直接解释为患病概率的同比例变化或因果效应。

<details>
<summary><strong>展开查看：主要关联的 OR 与 95% CI</strong></summary>

| 因素 | 比较单位 | 调整后 OR（95% CI） |
| --- | --- | --- |
| 年龄 | 每增加 5 岁 | 1.276（1.236–1.317） |
| BMI | 每增加 1 kg/m² | 1.130（1.106–1.155） |
| 甘油三酯 | 每增加 1 mmol/L | 1.379（1.317–1.444） |
| HDL-C | 每增加 1 mmol/L | 0.772（0.609–0.979） |
| LDL-C | 每增加 1 mmol/L | 1.184（1.095–1.280） |

完整变量、P 值及模型结果见 [main_model.csv](results/main_model.csv)。

</details>

### 模型评价：同时看区分度与校准

| 完整病例 AUC | 内部验证集 AUC | Hosmer–Lemeshow |
| :---: | :---: | :---: |
| **0.783** | **0.790** | **P = 0.040** |
| 95% CI 0.767–0.798 | 95% CI 0.760–0.817 | 提示校准仍有不足 |

模型在同一次调查内具有一定区分能力，预测概率与观察频率仍存在校准偏差。验证集来自一次分层随机拆分，没有外部验证。

<details>
<summary><strong>展开查看：ROC 曲线与十分位校准图</strong></summary>

![完整病例与验证集 ROC，以及主模型十分位校准图](figures/fig4_model_evaluation.png)

左图比较完整病例与验证集的排序能力；右图比较主模型平均预测概率与实际患病率。完整结果与敏感性分析见[详细发现](docs/findings.md)。

</details>

**其他研究图表**：[样本纳入流程](figures/fig1_sample_flow.png) · [年龄与性别分组患病率](figures/fig2_prevalence.png) · [详细结果与讨论](docs/findings.md)

<a id="workflow"></a>

## 从数据到结论

```mermaid
flowchart TD
    A[课程提供的清洗后数据] --> B[字段映射 · 变量编码 · 结局核验]
    B --> C[样本描述与单因素分析]
    C --> D[完整病例多因素 Logistic 回归]
    D --> E[共线性、区分度与校准评价]
    D --> F[分层 70/30 内部验证]
    D --> G[六个敏感性与亚组场景]
    E --> H[结果表 · 核心图表 · 研究解释]
    F --> H
    G --> H
    classDef input fill:#EDF4F7,stroke:#7794A6,color:#17364B
    classDef model fill:#E4F1F0,stroke:#2F7C83,color:#17364B
    classDef output fill:#F8F1E8,stroke:#BC955F,color:#17364B
    class A,B,C input
    class D,E,F,G model
    class H output
```

<a id="quickstart"></a>

## 快速复现

已在 **Python 3.11** 环境完整运行，直接依赖版本已固定。克隆仓库后，选择对应系统的命令：

```bash
git clone https://github.com/constantine070711/chns-diabetes-analysis.git
cd chns-diabetes-analysis
```

<details open>
<summary><strong>Windows · PowerShell</strong></summary>

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe analysis/run_analysis.py
```

</details>

<details>
<summary><strong>macOS / Linux · Shell</strong></summary>

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python analysis/run_analysis.py
```

</details>

脚本读取仓库内 Excel，在 `results/` 更新 JSON 与 CSV，在 `figures/` 生成 PNG 与 SVG。随机种子已固定；更换数据或模型设定后，应同时更新结果表与图表。中文标签需要系统中文字体，推荐 Noto Sans CJK SC；仓库内也保留可直接浏览的图表。

<details>
<summary><strong>数值验证 · 六项独立统计库对照测试</strong></summary>

发布时六项测试全部通过，覆盖 Logistic 回归系数、标准误与预测值，并列分数下的 AUC/ROC、分布尾概率及组间检验；参考实现来自 statsmodels、scikit-learn 和 SciPy。

Windows PowerShell 使用上述虚拟环境执行：

```powershell
./.venv/Scripts/python.exe -m pip install -r requirements-validation.txt
./.venv/Scripts/python.exe -m unittest discover -s tests -v
```

macOS / Linux 将解释器路径替换为 `.venv/bin/python`。

数值测试验证统计实现的一致性，研究设计与适用范围仍需结合方法限制理解。

</details>

<a id="materials"></a>

## 研究材料

| 你想了解什么 | 从这里开始 |
| --- | --- |
| 研究怎么设计，变量如何定义？ | [研究方法与分析决策](docs/methods.md) |
| 完整结果和敏感性分析说明了什么？ | [详细研究发现](docs/findings.md) |
| 数据从哪里来，发布副本做了哪些处理？ | [数据说明](data/README.md) · [变量字典](data/variable_dictionary.csv) |
| 如何检查计算过程与所有结果？ | [分析脚本](analysis/run_analysis.py) · [结构化结果](results/results.json) · [统计表](results/) |

<details>
<summary><strong>展开仓库目录</strong></summary>

```text
chns-diabetes-analysis/
├── analysis/                    分析脚本与绘图辅助代码
├── data/                        Excel、来源说明与变量字典
├── results/                     JSON 结果与 CSV 统计表
├── figures/                     四张研究图表的 PNG / SVG
├── docs/                        方法、研究发现与首页素材
├── tests/                       统计实现的数值对照
├── requirements.txt             分析依赖
└── requirements-validation.txt  验证依赖
```

</details>

<a id="limitations"></a>

## 方法边界

- **研究设计**：横断面数据无法确定时间顺序，结论仅表示患病关联。
- **样本与年代**：数据来自 2009 年调查，未处理复杂抽样权重或聚类结构，不能作为当前全国患病率的无偏估计。
- **变量与建模**：缺少糖尿病分型、部分用药和生活方式信息；采用完整病例与连续变量线性项，可能存在错分、残余混杂及模型设定限制。
- **验证范围**：仅有同一次调查内的内部验证，校准仍有限；尚不足以支持个体诊断或未来发病预测。

完整假设、指标含义及限制见[方法说明](docs/methods.md)。

<a id="sources"></a>

## 数据来源与许可

调查来源：[China Health and Nutrition Survey（CHNS）](https://www.cpc.unc.edu/projects/china)。本项目使用课程提供的 CHNS 2009 成人清洗后宽表。发布副本替换了原始个人编号，移除了文件作者等元数据，测量值与结局编码保持不变，处理说明见 [data/README.md](data/README.md)。

代码采用 **[MIT License](LICENSE)**，不改变第三方调查数据的使用条件。复用或引用时，请同时注明 CHNS 数据来源及本仓库使用的版本或提交。

<p align="center">
  <sub>真实数据 · 可解释分析 · 可核查结果</sub>
</p>
