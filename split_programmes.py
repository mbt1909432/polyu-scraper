"""
split_programmes.py
将 polyu_programs.json 拆分为每个专业独立的 JSON 文件
输出到 programmes/ 目录，每个文件含 verified 校验字段
"""
import json, re, os

os.makedirs("programmes", exist_ok=True)

with open("polyu_programs.json") as f:
    data = json.load(f)

for prog in data:
    name = prog.get("program_name", "unknown")
    dept = prog.get("faculty", "unknown")

    safe_name = re.sub(r'[^\w\s-]', '', name.lower())
    safe_name = re.sub(r'\s+', '-', safe_name.strip())[:60]
    safe_dept = re.sub(r'[^\w]', '-', dept.lower())[:20]
    filename = f"{safe_dept}_{safe_name}.json"

    # 加校验字段
    prog["verified"] = False
    prog["verified_at"] = None
    prog["verify_notes"] = None

    with open(f"programmes/{filename}", "w", encoding="utf-8") as f:
        json.dump(prog, f, ensure_ascii=False, indent=2)

print(f"✅ 生成 {len(data)} 个独立 JSON 文件 → programmes/")
