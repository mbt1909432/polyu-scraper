# PolyU Programme Scraper

自动抓取香港理工大学（PolyU）所有授课型硕士专业信息，并通过 AI Agent 子任务对每个专业进行数据校验。

---

## 项目结构

```
polyu-scraper/
├── polyu_scraper.py        # 主爬虫脚本（Playwright + requests）
├── polyu_programs.json     # 全量专业数据（合并版）
├── programmes/             # 每个专业独立 JSON 文件（66个）
│   ├── 会计与金融_msc-in-accountancy.json
│   ├── 计算机_master-of-science-in-agentic-ai-systems.json
│   └── ...
├── requirements.txt
└── README.md
```

---

## 完整 Pipeline 说明

### 阶段一：数据抓取（polyu_scraper.py）

```
港理工各学院页面
      ↓
[Playwright] 渲染 JS 动态列表，提取专业 URL
      ↓
[requests] 访问每个专业详情页，提取：
  - 截止日期（Early/Main/Extended Round）
  - IELTS/TOEFL 要求
  - 学制、学费
      ↓
输出：polyu_programs.json（66个专业）
```

### 阶段二：数据拆分

每个专业生成独立 JSON 文件，存放在 `programmes/` 目录。

每个文件包含 `verified: false` 字段，等待 AI Agent 校验。

### 阶段三：AI Agent 子任务校验（Claude Code / OpenClaw SubAgent）

> **这是给 AI Agent 的任务说明**

每个 `programmes/*.json` 文件对应一个独立的校验任务：

1. 读取 JSON 文件
2. 访问 `urls.program_page` 对应的页面
3. 对比以下字段是否与页面内容一致：
   - `deadlines.early_round` / `main_round` / `extended_round`
   - `requirements.ielts_min`
   - `duration_ft`（学制）
   - `tuition_fee`（学费，如有）
4. 如有出入，更新 JSON 中的字段为最新值
5. 写入校验结果：
   - `verified: true`
   - `verified_at: "YYYY-MM-DD"`
   - `verify_notes: "字段X已更新：旧值→新值"` 或 `"数据一致"`

**Claude Code 调用方式（单个专业）：**
```bash
claude -p "读取 programmes/会计与金融_msc-in-accountancy.json，访问其中的 urls.program_page，对比截止日期和语言要求是否一致，更新 verified 字段" --allowedTools "Read,Write,Bash"
```

**OpenClaw 并行校验所有专业（sessions_spawn）：**
```python
# 在 OpenClaw 主 Agent 中运行
import os, json

programme_files = os.listdir("programmes/")

for filename in programme_files:
    sessions_spawn(
        task=f"读取 programmes/{filename}，访问 urls.program_page，校验截止日期和语言要求数据是否准确，更新 verified 字段",
        runtime="subagent",
        mode="run"
    )
```

---

## 数据字段说明

```json
{
  "university": "香港理工大学",
  "university_en": "The Hong Kong Polytechnic University",
  "faculty": "会计与金融-AF",
  "program_name": "MSc in Accountancy",
  "deadlines": {
    "early_round": "2025-10-15",
    "main_round": "2026-01-15",
    "extended_round": "2026-04-30"
  },
  "requirements": {
    "ielts_min": 6.5,
    "toefl_min": 80
  },
  "duration_ft": "1 year",
  "tuition_fee": "HK$ 145,000",
  "urls": {
    "program_page": "https://www.polyu.edu.hk/af/study/...",
    "apply": "https://www38.polyu.edu.hk/eAdmission/"
  },
  "scraped_at": "2026-03-06",
  "verified": false,
  "verified_at": null,
  "verify_notes": null
}
```

---

## 安装与运行

```bash
# 1. 安装依赖
pip3 install -r requirements.txt
python3 -m playwright install chromium

# Linux 服务器额外依赖
sudo yum install -y atk cups-libs gtk3 libXcomposite alsa-lib pango libXdamage libXrandr nss xorg-x11-server-Xvfb

# 2. 运行爬虫
python3 polyu_scraper.py

# 3. 拆分为独立文件
python3 split_programmes.py
```

---

## 扩展到其他港校

同样的方式可以抓取：

```python
UNIVERSITIES = {
    "港大（HKU）":   "https://admissions.hku.hk/tpg/",
    "港科大（HKUST）": "https://prog.ust.hk/pg/",
    "港中文（CUHK）": "https://www.gs.cuhk.edu.hk/admissions/programmes/taught",
    "港城大（CityU）": "https://www.cityu.edu.hk/pg/taught-postgraduate-programmes.htm",
    "港浸会（HKBU）": "https://pg.hkbu.edu.hk/",
}
```

---

## 复刻 Pipeline（给其他 OpenClaw 实例）

1. `git clone https://github.com/mbt1909432/polyu-scraper`
2. 安装依赖（见上）
3. 运行 `polyu_scraper.py` 生成数据
4. 运行 `split_programmes.py` 拆分文件
5. 用 OpenClaw `sessions_spawn` 并行启动子 Agent 对每个文件做校验
6. 所有 `verified: true` 后，数据可导入 ApplyPilot 数据库

技术文档：https://feishu.cn/docx/YoXidrv40o5kpLxGXAfcVW3TnLb

---

## License

MIT
