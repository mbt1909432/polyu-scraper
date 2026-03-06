import requests
from bs4 import BeautifulSoup
import json
import time
import re
from datetime import datetime

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# 各学院授课型硕士页面
DEPT_URLS = [
    ("会计与金融", "https://www.polyu.edu.hk/af/study/taught-postgraduate-programmes/"),
    ("计算机", "https://www.polyu.edu.hk/comp/"),
    ("数据科学与AI", "https://www.polyu.edu.hk/dsai/"),
    ("工程", "https://www.polyu.edu.hk/feng/"),
    ("商学院", "https://www.polyu.edu.hk/fb/"),
    ("设计", "https://www.polyu.edu.hk/sd/"),
    ("建筑与环境", "https://www.polyu.edu.hk/fce/"),
    ("健康与社会科学", "https://www.polyu.edu.hk/fhss/"),
    ("人文", "https://www.polyu.edu.hk/fh/"),
    ("理学院", "https://www.polyu.edu.hk/fs/"),
    ("酒店与旅游", "https://www.polyu.edu.hk/shtm/"),
]

def get_program_links(dept_name, dept_url):
    """从学院页面获取各专业链接"""
    try:
        resp = requests.get(dept_url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            print(f"  ❌ {dept_name}: HTTP {resp.status_code}")
            return []
        
        soup = BeautifulSoup(resp.text, "html.parser")
        links = []
        
        for a in soup.find_all("a", href=True):
            href = a.get("href", "")
            text = a.get_text(strip=True)
            
            # 找专业详情链接（包含master/msc/postgraduate的路径）
            if any(kw in href.lower() for kw in ["master", "msc", "postgraduate-diploma", "pg-diploma"]):
                if "polyu.edu.hk" in href:
                    full_url = href
                elif href.startswith("/"):
                    full_url = f"https://www.polyu.edu.hk{href}"
                else:
                    continue
                
                if text and len(text) > 5 and full_url not in [l["url"] for l in links]:
                    links.append({"name": text, "url": full_url, "dept": dept_name})
        
        print(f"  ✅ {dept_name}: 找到 {len(links)} 个专业链接")
        return links
        
    except Exception as e:
        print(f"  ❌ {dept_name}: {e}")
        return []


def scrape_program(prog_info):
    """抓取单个专业的详细信息"""
    url = prog_info["url"]
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            return None
        
        soup = BeautifulSoup(resp.text, "html.parser")
        page_text = soup.get_text(separator=" ", strip=True)
        
        program = {
            "university": "香港理工大学",
            "university_en": "The Hong Kong Polytechnic University",
            "faculty": prog_info["dept"],
            "program_name": prog_info["name"],
            "deadlines": {},
            "requirements": {},
            "urls": {
                "program_page": url,
                "apply": "https://www38.polyu.edu.hk/eAdmission/"
            },
            "scraped_at": datetime.now().strftime("%Y-%m-%d"),
        }
        
        # 专业名称（用 h1）
        h1 = soup.find("h1")
        if h1:
            program["program_name"] = h1.get_text(strip=True)
        
        # 截止日期抓取
        # 格式例：2025-10-15 或 15 Oct 2025 或 Oct 15, 2025
        date_patterns = [
            r"(\d{4}-\d{2}-\d{2})",
            r"(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4})",
        ]
        
        for pattern in ["Early Round", "Main Round", "Extended Round"]:
            key = pattern.lower().replace(" ", "_")
            # 找关键词附近的日期
            idx = page_text.find(pattern)
            if idx > 0:
                snippet = page_text[idx:idx+100]
                for dp in date_patterns:
                    m = re.search(dp, snippet)
                    if m:
                        program["deadlines"][key] = m.group(1)
                        break
        
        # 通用日期搜索（兜底）
        if not program["deadlines"]:
            all_dates = []
            for dp in date_patterns:
                all_dates.extend(re.findall(dp, page_text))
            if all_dates:
                program["deadlines"]["found_dates"] = all_dates[:5]
        
        # 语言要求
        ielts_m = re.search(r"IELTS[^0-9]*(\d\.\d)", page_text)
        if ielts_m:
            program["requirements"]["ielts_min"] = float(ielts_m.group(1))
        
        toefl_m = re.search(r"TOEFL[^0-9]*(\d{2,3})", page_text)
        if toefl_m:
            program["requirements"]["toefl_min"] = int(toefl_m.group(1))
        
        # 学制
        duration_m = re.search(r"(\d+)\s*[Yy]ear[s]?\s*\(Full.time\)", page_text)
        if duration_m:
            program["duration_ft"] = f"{duration_m.group(1)} year"
        
        # 学费
        fee_m = re.search(r"HK\$\s*([\d,]+)", page_text)
        if fee_m:
            program["tuition_fee"] = f"HK$ {fee_m.group(1)}"
        
        return program
        
    except Exception as e:
        return None


def main():
    print("🔍 港理工授课型硕士数据抓取开始\n")
    
    # Step 1: 收集所有专业链接
    all_programs = []
    for dept_name, dept_url in DEPT_URLS:
        print(f"📂 {dept_name}")
        links = get_program_links(dept_name, dept_url)
        all_programs.extend(links)
        time.sleep(1.5)
    
    print(f"\n共找到 {len(all_programs)} 个专业链接\n")
    
    # Step 2: 逐个抓取详情
    results = []
    for i, prog in enumerate(all_programs):
        print(f"[{i+1}/{len(all_programs)}] {prog['dept']} - {prog['name'][:40]}")
        detail = scrape_program(prog)
        if detail:
            results.append(detail)
            # 打印找到的截止日期
            if detail.get("deadlines"):
                print(f"  📅 截止: {detail['deadlines']}")
        time.sleep(1.5)
    
    # Step 3: 保存结果
    output_path = "/home/ec2-user/.openclaw/workspace/polyu_programs.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 完成！共抓取 {len(results)} 个专业")
    print(f"📁 保存到: {output_path}")
    
    # 简单统计
    with_deadlines = [r for r in results if r.get("deadlines") and "found_dates" not in str(r["deadlines"])]
    print(f"📊 有截止日期信息: {len(with_deadlines)} / {len(results)} 个专业")


if __name__ == "__main__":
    main()
