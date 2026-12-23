import gzip
import re
import requests

SRC_URL = "https://raw.githubusercontent.com/kuke31/xmlgz/main/e.xml.gz"

print("downloading EPG...")
resp = requests.get(SRC_URL, timeout=60)
resp.raise_for_status()

try:
    xml_raw = gzip.decompress(resp.content).decode("utf-8")
except:
    xml_raw = resp.content.decode("utf-8")

# 精确提取 ID 的逻辑
def get_new_id(name):
    s = name.strip().upper().replace(" ", "").replace("-", "").replace("\t", "")
    
    # 1. 央视特殊频道 (带+号或字母)
    if "CCTV5+" in s or "CCTV5PLUS" in s: return "CCTV-5+"
    if "CCTV4K" in s: return "CCTV-4K"
    if "CCTV8K" in s: return "CCTV-8K"
    
    # 2. 央视数字频道 (精准提取数字，绝不误伤)
    m = re.match(r"^CCTV(\d{1,2})", s)
    if m:
        return "CCTV-" + m.group(1)
        
    # 3. CETV 教育台 (提取 CETV1, CETV2 等)
    m = re.match(r"^CETV(\d{1,2})", s)
    if m:
        return "CETV-" + m.group(1)
        
    # 4. CGTN 外语台
    if s.startswith("CGTN"):
        return "CGTN"
        
    # 5. CCTV 付费频道 (如 CCTV娱乐, CCTV风云足球)
    if s.startswith("CCTV"):
        return name.strip()
        
    # 6. 卫视、地方台及其他中文频道
    original_name = name.strip()
    keywords = ["卫视", "频道", "卡通", "纪实", "科教", "影视", "财经", "体育", "生活", "新闻", "卡酷", "金鹰", "嘉佳", "三沙", "兵团", "中国交通"]
    for kw in keywords:
        if kw in original_name:
            return original_name
            
    return None

# 找出所有频道
channel_pattern = re.compile(r'<channel id="(.*?)">\s*<display-name[^>]*>(.*?)</display-name>', re.DOTALL)
channels = channel_pattern.findall(xml_raw)

print("checking channels...")
for old_id, name in channels:
    new_id = get_new_id(name)
    if new_id and old_id != new_id:
        print("fix:", name.strip(), old_id, "->", new_id)
        # 精准替换，只动标签里的 id，绝不碰别的字符
        xml_raw = re.sub(
            r'<channel id="' + re.escape(old_id) + r'">',
            '<channel id="' + new_id + '">',
            xml_raw
        )
        xml_raw = re.sub(
            r'channel="' + re.escape(old_id) + r'"',
            'channel="' + new_id + '"',
            xml_raw
        )

# 只保存明文 xml
with open("e.xml", "w", encoding="utf-8") as fp:
    fp.write(xml_raw)

print("done, e.xml saved")
