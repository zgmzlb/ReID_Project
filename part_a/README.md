# A 部分：数据与评测

## 交付内容

A 负责把同一批 Query/Gallery 固定下来，并让直接 VLM、Agent + ReID、真值路由 + ReID 三组方法读取相同的候选顺序。推荐正式实验每个场景 30–50 条 Query，每条固定 8 张候选（1 个正样本、7 个负样本）；联调先做 3–5 条。

目录建议如下：

```text
part_a/
  cases.jsonl       # 查询和候选图片路径，不能放正确答案
  answers.csv       # 评分用真值，不发给模型
  results.csv       # 各方法逐条输出
  evaluate.py       # Rank-1 评分器
```

## 文件格式

`cases.jsonl` 每行一条 Query：

```json
{"query_id":"Q01","query_path":"market/query/0002_c1s1_001051_00.jpg","gallery":[{"id":"G01","path":"market/bounding_box_test/0002_c3s1_000551_00.jpg"},{"id":"G02","path":"market/bounding_box_test/0010_c2s1_000123_00.jpg"}]}
```

`answers.csv` 仅供程序评分：

```csv
query_id,correct_id,query_modality
Q01,G01,rgb
```

`results.csv` 每个方法对每条 Query 一行；失败也要保留：

```csv
method,query_id,predicted_id,status,predicted_modality,tool
 direct,Q01,G01,ok,,
 agent_reid,Q01,G02,ok,rgb,rgb_reid
 truth_reid,Q01,G01,ok,rgb,rgb_reid
```

状态建议使用 `ok`、`invalid`、`api_error`、`unknown`、`tool_error`。任何非 `ok` 行都留在分母中并记为未命中。

## 评分

```bash
python part_a/evaluate.py \
  --answers answers.csv \
  --results results.csv \
  --out summary.csv
```

Rank-1 = 命中条数 / Query 总数。脚本同时输出 API/工具失败数；如果结果含 `predicted_modality`，还会输出 Agent 路由准确率。

## 采样与公平性检查

- Market-1501：Query 来自 `query/`，Gallery 来自 `bounding_box_test/`；正样本与 Query 使用不同摄像头，排除身份 `-1` 和 `0000`。
- SYSU-MM01：按测试身份划分；IR Query 用 `cam3/6`，RGB Gallery 用 `cam1/2/4/5`，并遵守作业规定的摄像头排除关系。
- 固定随机种子，先选正样本和负样本，再统一打乱并赋临时编号 G01…；三种方法必须读取同一个 `cases.jsonl`。
- `answers.csv` 与模型请求分离，模型只能看到图片字节和临时编号，不能看到身份标签或正确编号。
- 保存一份 manifest/日志，记录数据集、Query 数、候选数、随机种子、模型版本和 Prompt 版本。

## A 部分汇报要点（约 2 分钟）

1. 展示一条 Q01 及其 8 个候选，说明 1 个正样本、7 个负样本和固定随机顺序。
2. 解释 Query/Gallery 的跨摄像头约束，以及答案单独存放保证评测公平。
3. 展示三组方法使用同一清单，报告 `queries / hits / Rank-1 / failures`。
4. 展示一张错例图，指出是路由错误、检索排序错误，还是 API/工具调用失败。

## 官方数据集依据

- Market-1501 官方主页说明数据由 6 个摄像头采集，测试目录为 `bounding_box_test`，Query 目录含 3,368 张图；文件名中的 `c1`–`c6` 表示摄像头编号。作业中的小样本评测只从这些官方测试目录抽样，不重新划分训练身份。
- Market-1501 中以 `0000` 开头的是检测器误报 distractor；以 `-1` 开头的是 junk。A 部分的候选池应排除 `-1`，并按作业要求从抽样池排除 `0000`，避免把无效样本混入正负样本定义。
- SYSU-MM01 官方 README 规定：IR 摄像头为 3、6，RGB 摄像头为 1、2、4、5；all-search 使用全部 RGB 摄像头，且 camera 3 的 probe 不与 camera 2 匹配，因为两者位于同一地点。正式数据还应使用官方 `exp/test_id.txt` 测试身份划分。

参考：
- Market-1501 官方主页：https://zheng-lab-anu.github.io/Project/project_reid.html
- SYSU-MM01 官方 README：https://github.com/wuancong/SYSU-MM01/blob/master/README.md
