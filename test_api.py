import requests

API_KEY = "sk-9e6a2ddcaffd4682a5d2a763885d614d"
url = "https://api.deepseek.com/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}
data = {
    "model": "deepseek-chat",
    "messages": [{"role": "user", "content": "你好"}]
}

try:
    resp = requests.post(url, headers=headers, json=data, timeout=30)
    print("状态码:", resp.status_code)
    print("返回内容:", resp.text)
except Exception as e:
    print("请求异常:", e)