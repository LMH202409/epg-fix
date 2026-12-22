import gzip
import re
import requests

SRC_URL = "https://raw.githubusercontent.com/kuke31/xmlgz/main/e.xml.gz"
OUT_FILE = "e.xml.gz"
OUT_PLAIN = "e.xml"

resp = requests.get(SRC_URL, timeout=60)
resp.raise_for_status()

# 兼容上游返回明文的情况，避免 decompress 直接报错
try:
    xml_raw = gzip.decompress(resp.content).decode("utf-8")
except OSError:
    xml_raw = resp.content.decode("utf-8")

# 给央视编号补横杠：CCTV1 -> CCTV-1，CCTV13 -> CCTV-13……
xml_raw = re.sub(r'(id="CCTV)(\d+)', r"\1-\2", xml_raw)

with gzip.open(OUT_FILE, "wb") as fp:
    fp.write(xml_raw.encode("utf-8"))

# 额外输出一份明文，方便肉眼核对，也兼容工作流的 git add
with open(OUT_PLAIN, "w", encoding="utf-8") as fp:
    fp.write(xml_raw)

print("EPG 处理完成")
