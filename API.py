import openai
import json
import FilesOp
from typing import Any, Dict
from FormatTime import getCurrentTime

API_KEY = "sk-CixyscqtKEQ8z1LT3uXGS4OovFUURdkJD5RjVYkTLdrWurtz"
def generateReply():
    # 指向第三方部署的 base URL
    openai.api_key = API_KEY
    openai.api_base = "https://aizex.top/v1"

    # 在本地文件读取初始提示词
    initialPrompt = ""
    with open("InitialPrompt.txt", "r", encoding="utf-8")  as f:
        initialPrompt = f.read()
        f.close()

    systemMessage = {"role": "system", "content": initialPrompt}

    historyList = FilesOp.loadHistory()
    historyList.insert(0, systemMessage)  # 把初始提示词放在最前面

    resp = openai.ChatCompletion.create(
        model = "gpt-5", 
        messages = historyList
    )
    respDict = openaiobject_to_dict(resp)
    return respDict['choices'][0]['message']['content'] # 返回字符串（回答）
    
def testAPI(prompt):
    FilesOp.saveToHistory("user", prompt)
    reply = generateReply()
    FilesOp.saveToHistory("assistant", reply)
    return reply

def openaiobject_to_dict(resp: Any) -> Dict:
    """
    把 OpenAI 返回的 OpenAIObject（或 dict）转换为标准 dict。
    假定响应结构可被序列化或对象支持 to_dict()。
    """
    # 优先使用官方的 to_dict（OpenAIObject 通常支持）
    if hasattr(resp, "to_dict") and callable(getattr(resp, "to_dict")):
        return resp.to_dict()

    # 已经是 dict 直接返回
    if isinstance(resp, dict):
        return resp

    # 尝试通过 json 序列化（为 OpenAIObject 和大多数对象提供兼容路径）
    try:
        return json.loads(json.dumps(resp, default=lambda o: getattr(o, "__dict__", str(o))))
    except Exception:
        # 最后兜底：把可枚举属性收集为 dict（尽量保守）
        result = {}
        for attr in dir(resp):
            if attr.startswith("_"):
                continue
            try:
                val = getattr(resp, attr)
            except Exception:
                continue
            if callable(val):
                continue
            result[attr] = val
        return result

if __name__ == "__main__":
    print(testAPI("你好，今天天气怎么样？"))