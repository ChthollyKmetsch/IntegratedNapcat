# ids.py template
# Rename this file to ids.py and fill in your actual values
ROOT = "YOUR_ROOT_ID"
SYH = "YOUR_SYH_ID"
MMT = "YOUR_MMT_ID"
QYM = "YOUR_QYM_ID"
BOT = "YOUR_BOT_ID"
GROUP = "YOUR_GROUP_ID"
WS_TOKEN = "YOUR_WS_TOKEN"
BOTS = ["YOUR_BOT_ID_1", "YOUR_BOT_ID_2"]
myMap = {
    "YOUR_ROOT_ID": "root_nickname",
    "YOUR_SYH_ID": "syh_nickname",
    # Add other mappings...
}
ws_url = "ws://127.0.0.1:3001"
# If using token in URL:
# ws_url = "ws://127.0.0.1:3001/?access_token=" + WS_TOKEN

def findNickname(id):
    return myMap.get(id, str(id))
