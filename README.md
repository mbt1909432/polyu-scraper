# PolyU Programme Scraper

自动抓取香港理工大学（PolyU）所有授课型硕士专业信息，包含申请截止日期、学院、语言要求等。

## 功能

- 自动抓取 66+ 个授课型硕士专业
- 提取三轮申请截止日期（Early / Main / Extended Round）
- 提取 IELTS/TOEFL 要求、学制、学费
- 输出标准 JSON 格式，可直接导入数据库

## 安装

```bash
pip3 install requests beautifulsoup4 playwright
python3 -m playwright install chromium

# Linux 服务器
sudo yum install -y atk cups-libs gtk3 libXcomposite alsa-lib pango libXdamage libXrandr nss
```

## 使用

```bash
python3 polyu_scraper.py
```

输出：`polyu_programs.json`

## 数据结构

```json
{
  "university": "香港理工大学",
  "faculty": "会计与金融-AF",
  "program_name": "MSc in Accountancy",
  "deadlines": {
    "early_round": "2025-10-15",
    "main_round": "2026-01-15",
    "extended_round": "2026-04-30"
  },
  "requirements": {
    "ielts_min": 6.5
  },
  "urls": {
    "program_page": "https://www.polyu.edu.hk/...",
    "apply": "https://www38.polyu.edu.hk/eAdmission/"
  },
  "scraped_at": "2026-03-06"
}
```

## 技术说明

港理工官网使用 JS 动态渲染，需要 Playwright 驱动真实浏览器（Chromium）才能获取完整专业列表。
详细技术文档见飞书：https://feishu.cn/docx/YoXidrv40o5kpLxGXAfcVW3TnLb

## License

MIT
