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

# 精确数字提取：去掉空格和横杠后，只取 CCTV 后面的完整数字，绝不误伤
def norm_id(name):
    s = name.strip().upper().replace(" ", "").replace("-", "").replace("\t", "")
    if "CCTV5+" in s or "CCTV5PLUS" in s: return "CCTV-5+"
    if "CCTV4K" in s: return "CCTV-4K"
    if "CCTV8K" in s: return "CCTV-8K"
    m = re.match(r"^CCTV(\d{1,2})", s)
    if m:
        return "CCTV-" + m.group(1)
    return None

# 找出所有频道
channel_pattern = re.compile(r'<channel id="(.*?)">\s*<display-name[^>]*>(.*?)</display-name>', re.DOTALL)
channels = channel_pattern.findall(xml_raw)

print("checking channels...")
for old_id, name in channels:
    new_id = norm_id(name)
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

# 只保存明文 xml，避免杀软误报
with open("e.xml", "w", encoding="utf-8") as fp:
    fp.write(xml_raw)

print("done, e.xml saved")
