import asyncio
import websockets
import json
import ids
import FilesOp
import API
from random import randint
from FormatTime import getCurrentTime
from PokeInGroup import pokeInGroup
from SendMsg import send_qq_message
from SendMsg import send_qq_message_with_at

# 并发与超时配置
AI_CONCURRENCY = 4        # 同时允许的外部API并发数，根据机器与额度调整
AI_TIMEOUT_SECONDS = 30   # 单次生成回复超时（秒）

ai_semaphore = asyncio.Semaphore(AI_CONCURRENCY)

async def processMention(target_user_id: str, text: str):
    """
    在后台处理被@事件：写入 prompt、调用外部 API 生成回复并发送。
    使用线程池运行阻塞操作（FilesOp、API.generateReply、send_qq_message）以避免阻塞事件循环。
    """
    await ai_semaphore.acquire()
    try:
        # 把可能的阻塞 I/O（写文件等）放到线程池
        try:
            await asyncio.to_thread(FilesOp.saveToHistory, "user", text)
        except Exception as e:
            print(f"{getCurrentTime()} [MainMonitor] ⚠️ FilesOp.saveToHistory 失败: {e}")

        # 调用外部 API（阻塞）并设置超时
        try:
            reply = await asyncio.wait_for(
                asyncio.to_thread(API.generateReply),
                timeout=AI_TIMEOUT_SECONDS
            )
            print(reply)
        except asyncio.TimeoutError:
            reply = "抱歉，生成回复超时，请稍后再试。"
            print(f"{getCurrentTime()} [MainMonitor] ❌ 外部API调用超时（{AI_TIMEOUT_SECONDS}s）")
        except Exception as e:
            reply = "抱歉，生成回复时发生错误。"
            print(f"{getCurrentTime()} [MainMonitor] ❌ 外部API调用异常: {e}")

        # 发送回复（也放到线程池，防止 send_qq_message 阻塞）
        try:
            FilesOp.saveToHistory("assistant", reply)

            # reply 是 JSON 字符串，解析后提取内容发送
            finalMessageJson = json.loads(reply)
            with open("reply.json", "w", encoding="utf-8") as file:
                json.dump(finalMessageJson, file, ensure_ascii=False, indent=4)

            # 给人看的内容：text 部分
            replyContent = finalMessageJson.get("text")
            send_qq_message("group", ids.GROUP, replyContent)
            await asyncio.sleep(3)

            # 如果存在 request 部分，且 enable 为 True，则让群 AI 回答
            requestPart = finalMessageJson.get("request", {})
            if requestPart.get("enable", False):
                aiQuestion = requestPart.get("content", "")
                aiBotQQs = ids.BOTS
                selectedBotQQ = aiBotQQs[1]
                send_qq_message_with_at("group", ids.GROUP, aiQuestion, selectedBotQQ)
            
        except Exception as e:
            print(f"{getCurrentTime()} [MainMonitor] ❌ 发送回复失败: {e}")

    finally:
        ai_semaphore.release()

async def handle_napcat():
    ws_uri = ids.ws_url
    your_bot_qq_id = ids.BOT  # 你的机器人QQ号
    target_group_id = ids.GROUP
    # headers = {"Authorization": f"Bearer {ids.WS_TOKEN}"}
    textAcquired = ""
    
    print(f"{getCurrentTime()} [MainMonitor模块] 开始连接NapCatQQ...")
    async with websockets.connect(ws_uri) as websocket:
        print(f"{getCurrentTime()} [MainMonitor模块] ✅ 成功连接到NapCatQQ")
        
        async for message in websocket:
            try:
                # 解析接收到的JSON消息
                event_data = json.loads(message)
                with open("data.json", "w", encoding="utf-8") as file:
                    json.dump(event_data, file, ensure_ascii=False, indent=2)
                
                # 1. 判断是否为群聊消息
                if event_data.get('post_type') != 'message' or event_data.get('message_type') != 'group':
                    continue  # 跳过非群聊消息
                
                # 2. 判断是否来自特定的群
                if str(event_data.get('group_id')) != target_group_id:
                    continue  # 跳过非目标群的消息
                
                # 3. 解析消息段，判断是否被@
                message_segments = event_data.get('message', [])
                is_at_bot = False
                targetUserID = str(event_data.get("user_id"))
                
                for segment in message_segments:
                    if segment.get('type') == 'text':
                        textAcquired = str(segment.get('data', {}).get('text', ""))

                        if textAcquired == "打倒cks":
                            await asyncio.to_thread(FilesOp.deleteHistory)
                            print(f"{getCurrentTime()} [MainMonitor模块] 已清除对话历史记录。")
                            send_qq_message("group", ids.GROUP, "已经打倒cks了喵~")
                            break
                        
                        print(f"{getCurrentTime()} [MainMonitor模块] 收到消息: {textAcquired} 来自用户ID: {targetUserID}")
                    if segment.get('type') == 'at' and str(segment.get('data', {}).get('qq')) == str(your_bot_qq_id):
                        is_at_bot = True
                
                # 4. 如果被@了，则准备回复（尽量不在主协程中进行阻塞调用）
                if is_at_bot:
                    textAcquired = "@助教陆老师 " + textAcquired
                    asyncio.create_task(processMention(targetUserID, textAcquired))
                    
            except json.JSONDecodeError as e:
                print(f"{getCurrentTime()} [MainMonitor模块] ❌ 解析JSON消息失败: {e}")
            except KeyError as e:
                print(f"{getCurrentTime()} [MainMonitor模块] ❌ 消息格式异常，缺少字段: {e}")
            except Exception as e:
                print(f"{getCurrentTime()} [MainMonitor模块] ❌ 处理消息时发生未知错误: {e}")

if __name__ == "__main__":
    asyncio.run(handle_napcat())