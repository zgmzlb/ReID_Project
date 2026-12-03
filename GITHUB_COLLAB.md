# ReID 项目协作说明

## 使用方式

1. 每个人先 clone 仓库。
2. 在仓库根目录下本地放置 `Market-1501/` 数据集目录；数据集不上传 GitHub。
3. `cases.jsonl` 中的图片路径是相对于 `Market-1501/` 的路径。
4. B、C 使用同一份 `cases.jsonl`，分别提交自己的结果文件。

## 结果文件

- B 提交 `results_direct.csv`，`method=direct`。
- C 提交 `results_reid.csv`，包含 `agent_reid` 和 `truth_reid`。
- 失败请求也要保留对应行，状态填写 `api_error`、`unknown` 或 `tool_error`。

## 提交命令

```bash
git pull origin main
git add cases.jsonl part_a/ GITHUB_COLLAB.md
 git commit -m "add fixed evaluation case"
git push origin main
```

提交结果时使用独立文件，避免同时修改同一个 `results.csv`：

```bash
git add results_direct.csv   # B
# 或
git add results_reid.csv     # C
git commit -m "add direct VLM results"
git push origin main
```

A 最后合并结果并运行：

```bash
python - <<'PY'
import csv
files = ['results_direct.csv', 'results_reid.csv']
rows=[]
for f in files:
    with open(f, encoding='utf-8-sig', newline='') as h:
        rows.extend(csv.DictReader(h))
with open('results.csv','w',encoding='utf-8',newline='') as h:
    w=csv.DictWriter(h, fieldnames=rows[0].keys())
    w.writeheader(); w.writerows(rows)
PY
python part_a/evaluate.py --answers answers.csv --results results.csv --out summary.csv
```
