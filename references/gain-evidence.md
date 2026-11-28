# 增益证据与公平对照（使用增益 + 创新增益）

本题的使用增益与创新增益不靠文字自述，而靠**可复算的对照数字**。本节规定口径与产出方式。

## 一、公平对照口径（质量增益）

- **同输入**：同一 `case.json` + 同一论文 PDF/文本层，`scope` 一致。
- **同术语表口径**：基础 Agent 与加载 Skill 的 Agent 使用同一份 `term_base`（如有）；无 `term_base` 时，Skill 生成的术语表即口径依据。
- **同评分脚本**：两份 `result.json` 都用本 Skill 的 `check_terms / check_segments / check_literals / check_relations` 算出四项指标，避免“自报分数”与“第三方分数”口径打架。

四项指标（0–1）：术语一致率、段落完整率、字面量保留率、关系保留率。

```bash
python3 scripts/compare_baseline.py \
  --baseline /path/to/baseline_result.json \
  --skill /app/output/result.json \
  --out work/comparison.json
```

`comparison.json` 给出 baseline/skill/delta 三列与摘要（如 `term_consistency +0.08`、`segment_completeness +0.10`）。缺失指标记 `null`，不臆造。

## 二、效率增益的量化口径

基础 Agent 通常要手工完成：分段整理、逐段查术语、对照排版、逐段校对。本 Skill 用脚本替代：

| 手工步骤 | 自动化 | 产物 |
|-|-|-|
| 建立段号清单、跨页/跨栏接续 | 按 `segmentation.md` 一次建 `inventory.json` | 段号与原文 1:1 |
| 逐段查术语、统一译名 | 义项级 `terms.tsv` 锁定 + `check_terms.py` 全篇校验 | 一致率数字 |
| 逐段校对数字/单位/引用/公式 | `check_literals.py` + `check_relations.py` | 保留率数字 + 失败明细 |
| 手工汇总核验 | `build_verification.py` 一次生成 | `verification` 对象 |

效率增益按“省去的手工步骤数”记录，不虚报绝对耗时（真实耗时要由运行日志给出，不能伪造）。

## 三、创新点与价值边界

1. **术语表强制约束 + 全篇回填**：术语表不是提示词里的口头约束，而是 `check_terms.py` 逐段执行的硬校验；歧义义项用 `context_clues` 消歧。价值边界：基础 Agent 会同一词前后译法漂移，本方法用脚本兜底。
2. **跨页/跨栏接续 + 上下文携带**：`segmentation.md` 规定 `cont_from` 合并与按栏阅读顺序；批量翻译携带紧邻上文 1–2 段译文。
3. **段落级对齐 + 数字/公式/引用保护**：`check_literals.py` 对图表编号、方括号引用、作者-年份、关系符号+数字做硬校验，单位与上标做软校验。
4. **关系保留软校验**：`check_relations.py` 对否定/限定/因果/让步/指代做类别级检查，未命中进 `human_confirm`。
5. **结果结构契约**：`check_contract.py` 保证 `output_contract` 字段与段级必填字段完备，`success` 与硬校验一致。

价值边界：以上是**可机械检查的部分**；语义等价改写、领域义项最终确认、OCR 图片转写仍需人工复核，脚本不替代专家审校。这套口径面向英文源、中文目标，换语言需切换线索词典与单位表。

## 四、证据存档

正式运行的 `result.json.verification` 即四项指标的唯一权威来源；`compare_baseline.py` 是它的对照视图。本地回归证据见仓库 `VALIDATION.md`，平台正式案例结果由平台记录，参赛者不自造分数。
