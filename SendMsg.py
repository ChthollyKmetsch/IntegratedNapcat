import websocket
import json
import time
import ids
from FormatTime import getCurrentTime

def send_qq_message(target_type, target_id, message):
    """
    Args:
        target_type: "private" 私聊 / "group" 群组
        target_id: QQ号或群号
        message: 要发送的消息内容
    """

    ws_url = ids.ws_url
    # headers = {"Authorization": f"Bearer {ids.WS_TOKEN}"}
    
    try:
        # 连接WebSocket
        print(f"{getCurrentTime()} [SendMsg模块] 正在连接: {ws_url}")
        ws = websocket.create_connection(ws_url)
        print(f"{getCurrentTime()} [SendMsg模块] 成功连接到NapCatQQ")
        
        # 构造发送消息的请求
        if target_type == "private":
            # 发送私聊消息
            request_data = {
                "action": "send_private_msg",
                "params": {
                    "user_id": target_id,
                    "message": message
                }
            }
        elif target_type == "group":
            # 发送群聊消息
            request_data = {
                "action": "send_group_msg", 
                "params": {
                    "group_id": target_id,
                    "message": message
                }
            }
        else:
            print(f"{getCurrentTime()} [SendMsg模块] 错误：target_type 必须是 'private' 或 'group'")
            return False
        
        # 发送请求
        ws.send(json.dumps(request_data))
        print(f"{getCurrentTime()} [SendMsg模块] 已发送消息请求: 向用户 {target_id}({ids.findNickname(target_id)}) 发送消息: {message}")

        # 关闭连接
        ws.close()
        return True
        
    except Exception as e:
        print(f"{getCurrentTime()} [SendMsg模块] 发送消息失败: {e}")
        return False
    
def send_qq_message_with_at(target_type, target_id, message, at_id):
    """
    发送QQ消息并@某人
    
    Args:
        target_type: "private" 私聊 / "group" 群组
        target_id: QQ号或群号
        message: 要发送的消息内容
        at_id: 要@的QQ号
    """
    at_message = f"[CQ:at,qq={at_id}] {message}"
    return send_qq_message(target_type, target_id, at_message)


if __name__ == "__main__":
    send_qq_message("group", 792513228, "嘻嘻，你ak")
