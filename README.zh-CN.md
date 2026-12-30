<div align="center">

# CAPS

**Capability-oriented Augmentation and Perturbation for Synthetic Supervision**

以能力为起点，以目标指导生成，以验证确认每道题的能力要求

<a href="README.md"><kbd> 🌐 English </kbd></a>　**简体中文**　<a href="https://huggingface.co/datasets/jerogo/CAPS"><kbd> 🤗 Hugging Face · 数据集 ↗ </kbd></a>

</div>

## 为什么发布 CAPS

**CAPS 是一种以能力为导向的跨领域通用合成训练数据生成框架。** 其核心思想是从我们希望模型获得的推理能力出发，反向设计题目，并显式验证每道新题是否真正需要目标能力。

CAPS 通过两个互补的阶段构建结构化的题目家族。**能力扩展（CE）** 在保留原题核心推理机制的基础上，引入一个解题者必须完成的新决策。**条件模糊测试（CF）** 通过系统性地扰动单个条件，探索推理策略的适用边界。

每道生成的题目都需要经过独立的正确性验证和受控的解题策略对照实验。我们验证原本有效的捷径是否恰好在目标推理能力成为必要条件的位置失效。

我们在**金融、医疗证据推理、数学、法律和编程**五个领域应用了 CAPS，现已在**全部五个领域**跑通从上游数据合成、中游验证与处理，到下游模型后训练和能力评测的完整闭环。在 `Qwen2.5-7B-Instruct` 上，仅使用全参数监督微调（SFT）即可在数学、金融、医疗和法律上取得显著的 pass@1 提升；在编程领域，通过同策略拒绝采样微调（On-Policy RFT）结合基于沙箱执行奖励与自适应 KL 约束的在线 DAPO-RLVR，同样相对基座实现了大幅正增益。

CAPS 方法的有效性和优越性已通过约 **7 万次 Agent 会话**、超过 **1,000 次 Agent 执行**以及 **120 万次模型 API 调用**得到验证，累计消耗约 **200 亿个 Token**。这些数据反映了整个项目的开发与验证规模。复现 CAPS 方法只需从**一道上游题**开始🚀。

<picture>
  <source media="(max-width: 720px)" srcset="assets/quote-zh-mobile.png">
  <img width="860" src="assets/quote-zh.png" alt="授人以鱼，不如授人以渔。   我们相信，随着生成成本不断下降，单份数据集会越来越容易获得。更有长期价值的，是一套经过严格验证、能持续产出高质量多领域数据的管线。这也是我们决定公开 CAPS 方法的原因。">
</picture>

本 GitHub 仓库开源 CAPS 数据生成方法。基于该方法构建的 **22,823 条（约 23K）五领域推理数据集**（源自 `463` 道源题，含 `3,675` 道母题与 `19,148` 道子题）**现已在 Hugging Face 免费开放下载**（`jerogo/CAPS`，入口见顶部按钮）。

## 已公开数据集与五域训练结果

### 五领域公开数据集（`jerogo/CAPS`）

| 领域 | 源题数 | 母题（CE） | 子题（CF） | 合计 |
| --- | ---: | ---: | ---: | ---: |
| 金融 | 90 | 720 | 4,571 | 5,291 |
| 法律 | 90 | 720 | 4,416 | 5,136 |
| 数学 | 93 | 744 | 3,863 | 4,607 |
| 医疗证据 | 100 | 771 | 3,705 | 4,476 |
| 编程（Code） | 90 | 720 | 2,593 | 3,313 |
| **五域合计** | **463** | **3,675** | **19,148** | **22,823** |

可直接通过 `datasets.load_dataset("jerogo/CAPS")` 加载。数据分为五个互不重叠的分区：`train`（17,808，默认训练区）、`medical`（4,384，附带文献材料）、`test`（248，留出数学题族）、`exceptions`（290，独立解答分歧的编程子题）与 `review`（93，审计留存项）。

### 下游后训练增益（`Qwen2.5-7B-Instruct`）

| 领域 | 后训练方式 | 基座 | CAPS（ours） | 增益 |
| --- | --- | ---: | ---: | ---: |
| 数学 | 全参数 SFT | 113 / 180 (62.8%) | **134 / 180** (74.4%) | **+11.7 pp** |
| 编程（Code） | LoRA RFT + 在线 DAPO-RLVR | 16 / 100 (16.0%) | **22 / 100** (22.0%) | **+6.0 pp** |
| 金融 | 全参数 SFT | 10 / 100 (10.0%) | **35 / 100** (35.0%) | **+25.0 pp** |
| 医疗证据 | 全参数 SFT | 28 / 100 (28.0%) | **61 / 100** (61.0%) | **+33.0 pp** |
| 法律 | 全参数 SFT | 72 / 100 (72.0%) | **84 / 100** (84.0%) | **+12.0 pp** |

## 从一道题看两次关键判断

一块长 6 米、宽 4 米的长方形地垫，周长是 20 米。把所有边的长度相加，就能得到正确答案。

| 阶段 | 题目 | 关键判断 |
| --- | --- | --- |
| **能力扩展（CE）** | 将一块宽 9 米、高 7 米的地垫和一块宽 8 米、高 5 米的地垫左右紧贴，底边对齐。沿外边界贴一圈胶带，需要多少米？ | 周长相加是 58 米。两块地垫之间有 5 米接缝，在周长之和里算了两次，实际只需 **48 米**。解题者必须判断哪些边还露在外面。 |
| **条件变异（CF）** | 只将较小的地垫沿接缝向上平移 4 米，其他条件不变。 | 若仍扣除两次小地垫的整条侧边，就会答 48 米。此时两边只在高度 4 至 7 米之间重合，接缝长 3 米，所以需要 **52 米**。 |

CE 保留源题中的一个推理步骤，并加入一项必须完成的新判断。CF 从已验收的母题出发，每次只变更一个条件。写子题前，先明确预测答案如何变化、哪个判断保持不变、需要新增什么证据，或问题能否唯一作答。

两条策略都要能解对上一级题目。到了新题，只有修正后的策略应当成功，两份作答的首次实质分歧还必须落在预设的判断上。每一版都要经过独立盲解、匿名评分和复核。只有通过验收的母题才能继续派生子题。具体流程见 [Skill](skills/caps/SKILL.md)，两版共用[准入判定代码](caps/pipeline.py)。

## 运行 CAPS

在仓库根目录使用 Python 3.10 或更高版本。两种实现都只依赖标准库。运行 `python -B -m unittest` 可进行离线测试。

| 版本 | 如何分工 | 入口 |
| --- | --- | --- |
| **Agent 版** | Skill 指导不同上下文中的 Agent 分工，本地程序逐步核验交接结果。 | [caps-problem-setter](skills/caps-problem-setter/SKILL.md) · [agent.py](agent.py) |
| **API 版** | Python 按角色发送提示词，通过兼容 Chat Completions 的服务调用出题模型和审核模型。 | [api.py](api.py) · [提示词](caps/prompts.py) |

### Agent 版

直接加载我们实际使用的[出题 Skill 英文版（caps-problem-setter）](skills/caps-problem-setter/SKILL.md)。其中包含[同源多题设计](skills/caps-problem-setter/references/sibling-generation.md)、[准入台账](skills/caps-problem-setter/references/run-record.md)、[完整母子题实例](skills/caps-problem-setter/references/worked-family.md)、[源题双策略前置核验](skills/caps-problem-setter/references/ce-preflight.md)和[专项能力配对](skills/caps-problem-setter/references/capability-pairs.md)。普通 CE 和 CF 还可选用[本地运行器](skills/caps/SKILL.md)管理交接和回放。

原 Skill 整批默认每源 8 道母题，每道准入母题再派生 8 道子题。运行器的小规模示例默认一母一子，完整规模加 `--parents 8 --children 8`。原版检查器的测试命令为 `python -B -m unittest discover -s skills/caps-problem-setter/scripts`。

**先离线跑完一个题族。** [完整示例](skills/caps/references/worked-family.md)演示一母一子的 15 次交接，再用三个有意设置的反例解释拒收原因。演练使用预设回复，调用实际的准入判定程序。

```sh
python skills/caps/scripts/rehearse.py
```

使用自己的源题时，可查阅[角色交接与记录](skills/caps/references/handoffs.md)、[母题设计](skills/caps/references/expansion.md)、[子题变异](skills/caps/references/conditional-fuzzing.md)、[验收与返修](skills/caps/references/verification.md)和[五域核查指南](skills/caps/references/domains.md)。已有会话请在创建时使用的代码版本中续跑。

使用本地运行器时，用内置几何题启动一母一子的任务。

```sh
python agent.py init demo 1 --output runs/agent
```

命令会输出一份任务文件的路径。将该文件单独交给新上下文中的执行者。把回复保存为 `reply.json`，其中包含原样返回的 `request_id` 和按任务字段填写的 `items` 数组。逐次提交回复，直到程序返回汇总文件的位置。

```sh
python agent.py step runs/agent --reply reply.json
```

省略 `--reply` 可找回当前任务。完成后运行 `python agent.py step runs/agent --replay` 复核全部交接记录。执行者和上下文隔离由 Agent 环境提供，本地程序不调用模型。

### API 版

先离线预览第一份设计请求和预计调用量。

```sh
python api.py demo 1 writer reviewer --parents 1 --children 1 --dry-run
```

正式运行时，通过本机环境变量 `CAPS_ENDPOINT` 和 `CAPS_TOKEN` 提供带版本路径的服务地址和访问凭据。客户端会追加 `/chat/completions`。审核模型可单独使用 `CAPS_REVIEW_ENDPOINT` 和 `CAPS_REVIEW_TOKEN`。审核服务使用不同的远程地址时，需独立提供凭据。将 `writer` 和 `reviewer` 替换为实际模型标识。

```sh
python api.py demo 1 writer reviewer --parents 1 --children 1 --max-calls 20 --output runs/api
```

这条命令会把源题材料发送给所配服务，可能产生费用。若首稿全部通过，一母一子需调用 15 次。API 版默认每个来源规划 8 道母题，每道准入母题再规划 8 道子题，首稿全部通过时每源调用 435 次。只生成母题时加 `--children 0`。格式重试、返修和仲裁都计入调用上限。

原命令可断点续跑。加 `--replay` 可离线复核已保存的回执。遇到已发出但未记录回复的请求，程序会暂停以避免重复发送。运行目录应保存在本机。

## 使用自己的源题

将 `demo` 换成 UTF-8 编码的 JSON 或 JSONL 文件，后一参数填写要处理的来源数。下面是一条训练来源的写法。

```json
{"source_id":"s1","domain":"math","split":"train","question":"一个正方形的面积是 36 平方米。求周长并说明理由。","official_answer":"24 米"}
```

必填字段为 `source_id` 和 `question`。可选字段有 `domain`、`split`、`materials`、`official_answer` 和 `version`。用 `--holdout held.jsonl` 指定留出题面和来源编号。生成前应按整个题族划分训练集和评测集。文本匹配可能漏掉语义相同的改写题。请仅使用有权处理的材料。

| 输出文件 | 内容 |
| --- | --- |
| `public.jsonl` | 给学生看的题目编号和题面 |
| `accepted.jsonl` | 准入题、答案、来源谱系和核验记录索引 |
| `decisions.jsonl` | 各次尝试、核验依据和判定 |
| `summary.json` | 首稿、返修、准入、空缺及技术失败统计 |

回放通过后运行 `python export.py runs/api runs/train.jsonl`，Agent 版将输入目录换为 `runs/agent`。导出程序核对准入记录，只把明确标为 `train` 的来源后代写成用户与助手的问答对。内置示例属于开发集，因此导出的训练条数为零。

## 实验范围

这里提供生成、筛选和训练数据导出的复现代码。模型权重、训练语料和各基准的评测程序另行管理。不同领域的下游实验流程存在差异：金融、法律和编程（冻结 TACO Medium `22/100`）按报告评测集选轮；其中编程方向严格仅凭未见 9 源 72 题开发集无偏选出的检查点在 TACO Medium 上仍取得 `19/100`，在 72 题开发集上达 `14/72`（基座 `8/72`）。医疗证据采用 694 训 / 77 验划分，数学（`134/180`，首答 `132/180`）包含 2 次解码重试成功。编程方向在本仓库中采用书面推演和证明，程序不会执行模型提交的代码。即使上下文相互隔离，同一个模型也可能重复犯错，训练前仍需核查领域证据。
