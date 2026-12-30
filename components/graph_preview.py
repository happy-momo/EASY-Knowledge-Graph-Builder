"""
完成页图谱可视化预览（pyvis 力导向图）

节点按实体类型着色，悬停显示名称/标签；
重复边去重后渲染，防止 LLM 抽取中的重复三元组撑爆画布。
"""

import html as _html
from typing import Dict

from pyvis.network import Network

# 实体类型 → 颜色（固定色板循环，与设计系统靛蓝/青色系协调）
_NODE_PALETTE = [
    "#4F46E5", "#0D9488", "#F59E0B", "#EF4444", "#8B5CF6",
    "#3B82F6", "#10B981", "#EC4899", "#6366F1", "#14B8A6",
]


def build_pyvis_html(graph_data: Dict, height: str = "500px") -> str:
    """
    构建 pyvis HTML 字符串

    Args:
        graph_data: fetch_graph 返回的 {'nodes': [...], 'edges': [...]}
        height: 画布高度 CSS 值

    Returns:
        完整 HTML 字符串
    """
    net = Network(height=height, width="100%", directed=True, notebook=False)
    net.barnes_hut(gravity=-8000, central_gravity=0.3, spring_length=120)

    label_colors: Dict[str, str] = {}
    for node in graph_data.get('nodes', []):
        label = node.get('label') or 'Unknown'
        if label not in label_colors:
            label_colors[label] = _NODE_PALETTE[len(label_colors) % len(_NODE_PALETTE)]
        props = node.get('properties') or {}
        node_text = _html.escape(str(props.get('name') or node.get('id', '')))
        net.add_node(
            node['id'],
            label=node_text,
            title=f"{node_text}（{label}）",
            color=label_colors[label],
            size=22,
        )

    seen_edges = set()
    for edge in graph_data.get('edges', []):
        key = (edge['source'], edge['target'], edge['relation'])
        if key in seen_edges:
            continue
        seen_edges.add(key)
        net.add_edge(edge['source'], edge['target'],
                     title=_html.escape(edge['relation']),
                     label=_html.escape(edge['relation']))

    return net.generate_html(notebook=False)


def render_graph_preview(graph_data: Dict, height: str = "500px"):
    """渲染图谱预览（内嵌 iframe）"""
    import streamlit.components.v1 as components
    html = build_pyvis_html(graph_data, height=height)
    components.html(html, height=560, scrolling=True)
