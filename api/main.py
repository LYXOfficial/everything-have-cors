from urllib.parse import unquote
import httpx

def handler(request):
    # 取 path，path 格式类似：/https:/example.com/path
    path = request.path  # 形如 "/https:/example.com/xxx"

    # 去掉第一个斜杠，得到类似 "https:/example.com/xxx"
    target = path[1:]

    # URL中 https:/ 变成 https://
    # 这里补全一个斜杠，避免 https:/ 这种情况
    if target.startswith("https:/") and not target.startswith("https://"):
        target = target.replace("https:/", "https://", 1)
    elif target.startswith("http:/") and not target.startswith("http://"):
        target = target.replace("http:/", "http://", 1)

    try:
        # 用 httpx 异步请求目标地址
        with httpx.Client(follow_redirects=True) as client:
            resp = client.get(target)

        # 返回内容，并添加 CORS 头
        headers = {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, Authorization",
            **{k: v for k, v in resp.headers.items() if k.lower() not in ["content-encoding", "content-length", "transfer-encoding", "connection"]},
        }

        return {
            "statusCode": resp.status_code,
            "headers": headers,
            "body": resp.content,
            "isBase64Encoded": True  # 避免二进制内容乱码
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "body": f"Error: {str(e)}"
        }
