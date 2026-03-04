import websocket
import json
from FormatTime import getCurrentTime
import ids

def pokeInGroup(groupID, targetID):
    # NapCatQQ的WebSocket服务器地址
    ws_url = ids.ws_url

    # headers = {"Authorization": f"Bearer {ids.WS_TOKEN}"}

    try:
        # 连接WebSocket
        ws = websocket.create_connection(ws_url)
        print(f"{getCurrentTime()} [PokeInGroup模块] 成功连接到NapCatQQ")
        requestData = {
            "action": "group_poke",
            "params": {
                "group_id": groupID,
                "user_id": targetID
            }
        }
        # 发送请求
        ws.send(json.dumps(requestData))
        print(f"{getCurrentTime()} [PokeInGroup模块] 已发送消息请求: 向用户 {targetID} ({ids.findNickname(targetID)})戳一戳")
        
        # 关闭连接
        ws.close()
        return True
        
    except Exception as e:
        print(f"{getCurrentTime()} [PokeInGroup模块] 群聊戳一戳失败: {e}")
        return False

# 使用示例
if __name__ == "__main__":
    pokeInGroup(ids.GROUP, ids.SYH)
