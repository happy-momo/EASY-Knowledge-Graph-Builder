"""
三元组导出工具（CSV / JSON）

CSV 使用 UTF-8 BOM 保证 Excel 打开中文不乱码；
属性列序列化为 JSON 字符串以保留嵌套结构。
"""

import json
import csv
import io
from typing import Dict, List
from datetime import datetime

CSV_COLUMNS = ['head', 'head_type', 'head_properties', 'relation',
               'tail', 'tail_type', 'tail_properties']


def export_csv(triples: List[Dict]) -> bytes:
    """导出为 CSV bytes（UTF-8 BOM）"""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_COLUMNS, extrasaction='ignore')
    writer.writeheader()
    for t in triples:
        row = {k: t.get(k, '') for k in CSV_COLUMNS}
        for prop_key in ('head_properties', 'tail_properties'):
            props = row[prop_key]
            row[prop_key] = json.dumps(props, ensure_ascii=False) if props else ''
        writer.writerow(row)
    return buf.getvalue().encode('utf-8-sig')


def export_json(triples: List[Dict]) -> bytes:
    """导出为完整结构 JSON bytes"""
    return json.dumps(triples, ensure_ascii=False, indent=2).encode('utf-8')


def export_filename(ext: str) -> str:
    """生成带时间戳的文件名 kg_triples_YYYYMMDD_HHMM.ext"""
    stamp = datetime.now().strftime('%Y%m%d_%H%M')
    return f"kg_triples_{stamp}.{ext}"
