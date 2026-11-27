# 初高中学段与家长付费补习

**PISA 2012 · 上海与台湾 · 工具变量复现包 v1.2.0**

同为 1996 年出生的在校生，8 月出生者比 9 月出生者更可能已经读到十年级。两个出生月的孩子参加家长付费校外班的比例相差多少？本包从 OECD 公开学生问卷重建两地样本，分别计算第一阶段、简约式、按实际年级比较的 OLS 和 Wald 工具变量估计。

[三页结果简报（PDF）](output/PISA_2012_Grade_Transition_Tutoring_Results.pdf) · [图 3　上海减台湾（矢量 PDF）](output/figures/figure_3_shanghai_minus_chinese_taipei.pdf) · [打开中文分析笔记本](PISA_2012_IV_Tutoring.ipynb) · [English methods and identification](docs/identification-audit.md)

| 2012 年主样本 | 上海 | 台湾 | 上海减台湾 |
|---|---:|---:|---:|
| 8 月 / 9 月出生的有效答卷 | 342 / 324 | 328 / 310 | — |
| 高中阶段在读率差，百分点 | +63.99 | +86.34 | −22.35 |
| 付费补习参与率差，百分点 | −22.47 | −8.23 | −14.23 |
| 按实际年级比较的 OLS，百分点 | −16.99 | −9.68 | −7.31 |
| 参与率 Wald IV，百分点［95% 抽样区间］ | −35.11［−46.63，−23.59］ | −9.54［−16.66，−2.41］ | **−25.57［−39.12，−12.03］** |
| 每周补习时数 Wald IV，小时［95% 抽样区间］ | −2.07［−2.82，−1.31］ | −1.17［−1.80，−0.53］ | **−0.90［−1.89，+0.08］** |

第一阶段和简约式均按 8 月减 9 月计算。主结果是学生填报的商业机构校外班时数是否大于零。时数本身另作次要结果，保留报告零小时的学生。OECD 数据代码 QCN 指上海，TAP 指 Chinese Taipei。两地分别估计。

最后一列用上海的估计减去台湾的估计，按未舍入值计算。两地独立抽样，各自用 80 套 Fay 重复权重估计方差，再将两地的方差相加。参与率 Wald 差值的标准误为 **6.91 个百分点**，双侧 **p = 0.000216**。每周时数 Wald 差值的标准误为 **0.50 小时**，双侧 **p = 0.0726**。这项地区比较是在查看两地结果后加入的，各区间和 p 值按单项检验报告。不同地区受入学界线影响而改变学段的学生可能有不同特征。

## 运行

解压整个 ZIP，在含有 `run_all.py` 的目录打开终端。测试环境为 CPython 3.12，代码使用 Python 3.11 及以上版本的标准库。先为当前 Python 环境安装依赖。

```bash
python -m pip install -r requirements.txt
python run_all.py
```

已装依赖时，第二条命令可直接离线运行。包内摘录保留两地全部 **11,223** 条公开学生记录及所需原始字段，包括 B 卷、特殊缺失码、最终权重和全部 80 个重复权重。程序重新构造样本并生成九张 CSV 表、三幅图（各有 PDF 与 PNG）、三页结果 PDF 和运行记录。在测试机器上，离线分析耗时数秒。Windows 可将上述命令中的 `python` 换成 `py -3.12`。

要从 OECD 国际学生原始文件完整重建，包括对包内摘录的逐字节核对，运行：

```bash
python run_all.py --from-oecd
```

这会下载约 233 MB 的国际数据压缩包和 SAS 字段说明到 `data/raw/`，核对两份文件的 SHA-256，按原始字节位置提取两地记录，并核对解压后 CSV 的 SHA-256。程序逐行读取国际文件。若已从 OECD 下载这两个文件，可指定其所在文件夹，例如 `python run_all.py --from-oecd --raw-dir "/path/to/raw"`。[官方数据下载页](https://www.oecd.org/en/data/datasets/pisa-2012-database.html)

要核对已经生成的成品，可运行 `python run_all.py --verify-only`。每次估计都将主样本人数、估计值、区间、窗口敏感性和答题诊断等 **86 个数值**与先前独立运行的笔记本基准对照。两个结果变量在两地的 Wald 比值都逐一与加权 IV 矩方程核对，包括每一套重复权重。小数校验容许的差异为报告末位的一半。

沪台两项 Wald 差值另用含地区交互项的 IV 模型核对。标准误在每次只替换一个地区权重的 160 次重复估计中得到独立验证。

## 阅读结果

| 位置 | 内容 |
|---|---|
| `output/PISA_2012_Grade_Transition_Tutoring_Results.pdf` | 英文结果简报，含主表、三幅图、补习时数和识别条件 |
| `output/tables/main_estimates.csv` | 两地的第一阶段、简约式、OLS、Wald IV。`system=QCN_minus_TAP` 各行给出沪台差值、标准误、95% 区间及双侧 p 值 |
| `output/tables/birth_month.csv` | 全部 12 个出生月的样本人数、学校数、高中阶段在读率、补习参与率和周时数 |
| `output/tables/sample_flow.csv`、`form_routing.csv` | 样本从原始记录到主分析的变化，以及 A/B/C 卷的有效、缺失和不适用记录 |
| `output/tables/windows.csv` | 每侧 1 至 4 个月的均值对比，以及每侧至少 2 个月时的分侧线性拟合 |
| `output/tables/window_contrasts.csv` | 同一窗口和拟合方法下，两地的参与率 Wald 估计及“上海减台湾”的差值、标准误、95% 区间和双侧 p 值 |
| `output/tables/adjusted.csv` | 在相同完整样本上比较未调整和调整性别、ESCS 与问卷版本的估计 |
| `output/tables/balance_placebos.csv`、`response_bounds.csv` | 性别与家庭背景差异、相邻同侧月份对比、答题率和二元简约式的缺失界限 |
| `output/figures/` | 图 1 按出生月画两地的高中在读率和补习参与率。图 2 画各地在不同窗口下的 Wald 估计。图 3 直接画上海减台湾的 Wald 差值，A 栏涵盖参与率的七种规格，B 栏为 8、9 月主窗口的每周补习时数。PDF 可用于排版，PNG 可直接插入幻灯片 |
| `output/logs/run.json`、`output/checksums.sha256` | 实际运行所用输入、版本、校验结果及每个输出文件的 SHA-256 |

## 研究口径

出生月只有月度精度。主估计比较 8、9 月两个相邻出生组；把 Wald 比值解释为学段的局部因果效应，需要入学规则近似外生、学段变化满足单调性、排除限制成立，并考虑在校及答题样本的选择。较早入学带来的班级相对年龄和长期补习习惯是排除限制的具体风险。上海升学阶段的随迁学生流动也可能改变两组的构成。区间衡量抽样不确定性。研究设计、权重公式和指标定义见下列文件。

- [变量与单位](docs/variable-dictionary.md)
- [原始数据来源、引文与复用条件](docs/data-source-ledger.md)
- [估计方法、局部因果解释与最近文献](docs/identification-audit.md)
- [与原笔记本的关系及新增分析](docs/deviations.md)

## Reproduction in brief

From the extracted project root, install `requirements.txt` and run `python run_all.py` for the offline analysis. Run `python run_all.py --from-oecd` for the complete reconstruction from the international archive. Use `--output-dir` to write results to a different directory. The bundled extract is restricted to the study fields but includes every released student row for both systems. The executed notebook provides a second implementation of the pilot estimators. Running its cells requires a Jupyter Python kernel. All batch outputs are deterministic for the released data and tested environment apart from run metadata that records the chosen input route and software versions. Exact tested dependency versions are in [environment/python312-lock.txt](environment/python312-lock.txt). The root manifest fingerprints the distributed files.
