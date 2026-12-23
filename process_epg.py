import gzip
import re
import requests

SRC_URL = "https://raw.githubusercontent.com/kuke31/xmlgz/main/e.xml.gz"
OUT_FILE = "e.xml.gz"
OUT_PLAIN = "e.xml"

print("📥 正在下载 EPG...")
resp = requests.get(SRC_URL, timeout=60)
resp.raise_for_status()

try:
    xml_raw = gzip.decompress(resp.content).decode("utf-8")
except:
    xml_raw = resp.content.decode("utf-8")

# --- 核心修正逻辑开始 ---

# 1. 定义所有央视和卫视的匹配规则（按优先级排序，越具体的放前面）
CHANNEL_RULES = [
    # 央视特殊频道
    (["CCTV5+", "CCTV-5+", "CCTV5plus"], "CCTV-5+"),
    (["CCTV16", "CCTV-16"], "CCTV-16"),
    (["CCTV4K", "CCTV-4K"], "CCTV-4K"),
    (["CCTV8K", "CCTV-8K"], "CCTV-8K"),
    # 央视数字频道 (1-17)
    (["CCTV1", "CCTV-1", "央视1"], "CCTV-1"),
    (["CCTV2", "CCTV-2", "央视2"], "CCTV-2"),
    (["CCTV3", "CCTV-3", "央视3"], "CCTV-3"),
    (["CCTV4", "CCTV-4", "央视4"], "CCTV-4"),
    (["CCTV5", "CCTV-5", "央视5"], "CCTV-5"),
    (["CCTV6", "CCTV-6", "央视6"], "CCTV-6"),
    (["CCTV7", "CCTV-7", "央视7"], "CCTV-7"),
    (["CCTV8", "CCTV-8", "央视8"], "CCTV-8"),
    (["CCTV9", "CCTV-9", "央视9"], "CCTV-9"),
    (["CCTV10", "CCTV-10", "央视10"], "CCTV-10"),
    (["CCTV11", "CCTV-11", "央视11"], "CCTV-11"),
    (["CCTV12", "CCTV-12", "央视12"], "CCTV-12"),
    (["CCTV13", "CCTV-13", "央视13"], "CCTV-13"),
    (["CCTV14", "CCTV-14", "央视14"], "CCTV-14"),
    (["CCTV15", "CCTV-15", "央视15"], "CCTV-15"),
    (["CCTV17", "CCTV-17", "央视17"], "CCTV-17"),
    # 省级卫视
    (["湖南卫视", "芒果台"], "湖南卫视"),
    (["浙江卫视", "蓝台"], "浙江卫视"),
    (["江苏卫视", "荔枝台"], "江苏卫视"),
    (["东方卫视", "番茄台"], "东方卫视"),
    (["北京卫视"], "北京卫视"),
    (["深圳卫视"], "深圳卫视"),
    (["广东卫视"], "广东卫视"),
    (["山东卫视"], "山东卫视"),
    (["四川卫视"], "四川卫视"),
    (["湖北卫视"], "湖北卫视"),
    (["安徽卫视"], "安徽卫视"),
    (["东南卫视"], "东南卫视"),
    (["河南卫视"], "河南卫视"),
    (["河北卫视"], "河北卫视"),
    (["辽宁卫视"], "辽宁卫视"),
    (["黑龙江卫视"], "黑龙江卫视"),
    (["天津卫视"], "天津卫视"),
    (["重庆卫视"], "重庆卫视"),
    (["云南卫视"], "云南卫视"),
    (["贵州卫视"], "贵州卫视"),
    (["广西卫视"], "广西卫视"),
    (["江西卫视"], "江西卫视"),
    (["山西卫视"], "山西卫视"),
    (["陕西卫视"], "陕西卫视"),
    (["甘肃卫视"], "甘肃卫视"),
    (["青海卫视"], "青海卫视"),
    (["宁夏卫视"], "宁夏卫视"),
    (["新疆卫视"], "新疆卫视"),
    (["西藏卫视"], "西藏卫视"),
    (["内蒙古卫视"], "内蒙古卫视"),
    (["吉林卫视"], "吉林卫视"),
    (["海南卫视"], "海南卫视"),
]

# 2. 找出所有频道的 id 和 name 的对应关系
channel_pattern = re.compile(r'<channel id="(.*?)">(.*?)</channel>', re.DOTALL)
channels = channel_pattern.findall(xml_raw)

print(f"🔍 发现 {len(channels)} 个频道，正在智能修正 ID...")

# 3. 遍历每个频道，根据规则匹配正确的 ID
for old_id, name in channels:
    name_clean = name.strip().upper()
    new_id = None
    
    # 遍历规则字典
    for keywords, target_id in CHANNEL_RULES:
        for kw in keywords:
            if kw.upper() in name_clean:
                new_id = target_id
                break
        if new_id:
            break
            
    # 如果识别出了新 ID，且和旧 ID 不一样，就执行替换
    if new_id and old_id != new_id:
        print(f"  🔄 修正: {name.strip()} (ID: {old_id} -> {new_id})")
        
        # 【核心修复】使用正则精准替换，只替换标签里的 id，绝不碰其他字符
        # 替换 <channel id="旧ID"> 为 <channel id="新ID">
        xml_raw = re.sub(
            r'<channel id="' + re.escape(old_id) + r'">',
            f'<channel id="{new_id}">',
            xml_raw
        )
        
        # 替换 <programme channel="旧ID"> 为 <programme channel="新ID">
        xml_raw = re.sub(
            r'channel="' + re.escape(old_id) + r'"',
            f'channel="{new_id}"',
            xml_raw
        )

# --- 核心修正逻辑结束 ---

# 只保存明文 xml，彻底避免杀软误报
with open("e.xml", "w", encoding="utf-8") as fp:
    fp.write(xml_raw)

print("✅ EPG 处理完成，已生成新文件")
