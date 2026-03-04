import json
from FormatTime import getCurrentTime

historyFile = "historyChat.json"

def _ensure_history_list(obj):
    return obj if isinstance(obj, list) else []

# 保存对话到文件
def saveToHistory(role, content):
    try:
        # 读取现有历史，容错 JSON 错误或非列表内容
        try:
            with open(historyFile, 'r', encoding='utf-8') as file:
                history = json.load(file)
                history = _ensure_history_list(history)
        except FileNotFoundError:
            history = []
        except json.JSONDecodeError:
            # 文件损坏，重置为空列表
            history = []

        # 确保 content 可被 JSON 序列化，否则转为字符串
        try:
            json.dumps(content)
            stored_content = content
        except (TypeError, OverflowError):
            stored_content = str(content)

        # 添加新的对话
        history.append({"role": role, "content": stored_content, "timestamp": getCurrentTime()})

        # 将更新后的历史记录写回文件
        with open(historyFile, 'w', encoding='utf-8') as file:
            json.dump(history, file, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"{getCurrentTime()} [FilesOp模块] Error saving to history: {e}")

# 从文件加载历史记录（始终返回 list）
def loadHistory():
    try:
        with open(historyFile, 'r', encoding='utf-8') as file:
            history = json.load(file)
            return _ensure_history_list(history)
    except FileNotFoundError:
        # 创建文件并返回空列表
        with open(historyFile, 'w', encoding='utf-8') as file:
            json.dump([], file)
        return []
    except json.JSONDecodeError:
        # 文件内容无法解析，重置并返回空列表
        with open(historyFile, 'w', encoding='utf-8') as file:
            json.dump([], file)
        return []
    except Exception as e:
        print(f"{getCurrentTime()} [FilesOp模块] Error loading history: {e}")
        return []
    
def deleteHistory():
    try:
        with open(historyFile, 'w', encoding='utf-8') as file:
            json.dump("", file)
        print(f"{getCurrentTime()} [FilesOp模块] 历史记录已清空")
    except Exception as e:
        print(f"{getCurrentTime()} [FilesOp模块] Error deleting history: {e}")

'''
def addPrompt(prompt):
    saveToHistory("user", prompt)
'''