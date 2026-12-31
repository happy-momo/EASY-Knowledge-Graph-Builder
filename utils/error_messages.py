"""
用户友好的错误文案映射

供 app.py 与各组件共用，避免循环导入。
"""

import streamlit as st

# 常见错误关键词 → 用户友好提示
_ERROR_MAP = [
    ("ConnectionError", "无法连接到服务器，请检查网络连接和 API 地址是否正确"),
    ("Timeout", "连接超时，请检查网络状态或增大超时时间"),
    ("RateLimit", "请求频率超限，请稍后重试"),
    ("Authentication", "认证失败，请检查 API Key 是否正确"),
    ("Unauthorized", "认证失败，请检查 API Key 是否正确"),
    ("401", "认证失败，请检查 API Key 是否正确"),
    ("403", "权限不足，请检查 API Key 是否有对应权限"),
    ("404", "接口地址不存在，请检查 API 端点 URL"),
    ("Neo4j", "数据库连接失败，请检查 Neo4j 地址、用户名和密码"),
    ("SSL", "SSL 连接失败，请检查网络环境或联系服务商"),
    ("DNS", "DNS 解析失败，请检查网络连接"),
    ("YAML", "配置格式错误，请检查 YAML 语法"),
    ("JSONDecode", "数据解析失败，请检查 LLM 返回格式"),
]


def friendly_error(error) -> str:
    """将技术错误信息映射为友好提示"""
    for keyword, friendly in _ERROR_MAP:
        if keyword.lower() in str(error).lower():
            return friendly
    return "操作执行出错，请检查配置和网络连接后重试"


def show_error(friendly_message: str, technical_detail=None):
    """
    显示友好错误消息 + 可折叠的技术详情

    Args:
        friendly_message: 用户友好的错误描述
        technical_detail: 原始技术错误信息（在折叠区域中显示）
    """
    st.error(friendly_message)
    if technical_detail:
        with st.expander("查看技术详情"):
            st.code(str(technical_detail), language="text")
