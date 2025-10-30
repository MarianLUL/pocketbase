from flask import Flask, request, Response, jsonify, render_template_string
import requests

app = Flask(__name__)
POCKETBASE_URL = 'http://pocketbase:8090'

INDEX_HTML = """
<!doctype html>
<html>
  <head><meta charset="utf-8"><title>PocketBase proxy</title></head>
  <body>
    <h1>PocketBase proxy</h1>
    <p>API proxy is available at <code>/api/*</code>.</p>
  </body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(INDEX_HTML)

# Simple proxy for /api/* -> POCKETBASE_URL/api/*
@app.route('/api/<path:path>', methods=['GET','POST','PUT','PATCH','DELETE','OPTIONS'])
def proxy_api(path):
    url = f"{POCKETBASE_URL}/api/{path}"
    headers = {k: v for k, v in request.headers if k.lower() != 'host'}
    resp = requests.request(
        method=request.method,
        url=url,
        headers=headers,
        params=request.args,
        data=request.get_data(),
        allow_redirects=False,
        cookies=request.cookies,
        timeout=10,
    )
    excluded_headers = ['content-encoding','content-length','transfer-encoding','connection']
    headers = [(name, value) for (name, value) in resp.raw.headers.items() if name.lower() not in excluded_headers] if getattr(resp, 'raw', None) else []
    return Response(resp.content, resp.status_code, headers)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
