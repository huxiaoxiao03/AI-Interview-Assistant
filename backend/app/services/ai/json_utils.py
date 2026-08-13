"""容错 JSON 解析：剥离 code fence、提取最外层对象/数组。"""

import json
import re


def extract_json(text: str) -> dict:
    """从模型输出中解析 JSON 对象。失败抛 ValueError。"""
    if not text:
        raise ValueError("模型返回为空")
    cleaned = text.strip()

    # 1) 剥离 ```json ... ``` 代码围栏
    fence = re.search(r"```(?:json)?\s*(.*?)```", cleaned, re.S | re.I)
    if fence:
        cleaned = fence.group(1).strip()

    # 2) 直接解析
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # 3) 取最外层 { ... } 再解析
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(cleaned[start : end + 1])
        except json.JSONDecodeError:
            pass

    raise ValueError(f"无法解析模型输出为 JSON: {text[:200]}")
