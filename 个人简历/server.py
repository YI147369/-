import http.server
import json, urllib.request, ssl, os, mimetypes, traceback
import db
db.init_db()

try:
    import payments
    _pay_config = payments.load_config()
    _has_pay = True
except ImportError:
    payments = None
    _pay_config = None
    _has_pay = False
    print("[warn] payments 模块未安装，在线支付功能不可用，沙箱充值正常")

PORT = 8765
DIR = os.path.dirname(os.path.abspath(__file__))

def proxy_anthropic(key, body):
    req = urllib.request.Request(
        'https://api.anthropic.com/v1/messages',
        data=json.dumps({
            'model': 'claude-sonnet-4-20250514',
            'max_tokens': 8192,
            'temperature': body.get('temperature', 0.7),
            'messages': body['messages']
        }).encode(),
        headers={
            'Content-Type': 'application/json',
            'x-api-key': key,
            'anthropic-version': '2023-06-01'
        }
    )
    ctx = ssl.create_default_context()
    resp = urllib.request.urlopen(req, context=ctx)
    return resp.read()

def proxy_deepseek(key, body):
    req = urllib.request.Request(
        'https://api.deepseek.com/chat/completions',
        data=json.dumps({
            'model': 'deepseek-chat',
            'max_tokens': 8192,
            'temperature': body.get('temperature', 0.7),
            'messages': body['messages']
        }).encode(),
        headers={
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {key}'
        }
    )
    ctx = ssl.create_default_context()
    resp = urllib.request.urlopen(req, context=ctx)
    return resp.read()

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {args[0]}", flush=True)

    def do_GET(self):
        if (self.path.startswith('/api/') or self.path == '/api/plans'):
            return self._handle_api()

        path = 'index.html' if self.path == '/' else self.path.lstrip('/')
        filepath = os.path.join(DIR, path)
        if os.path.isfile(filepath):
            ct, _ = mimetypes.guess_type(filepath)
            with open(filepath, 'rb') as f:
                data = f.read()
            self.send_response(200)
            self.send_header('Content-Type', ct or 'application/octet-stream')
            self.end_headers()
            self.wfile.write(data)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if (self.path.startswith('/api/auth/') or
            self.path.startswith('/api/order/') or
            self.path.startswith('/api/callback/') or
            self.path.startswith('/api/credits/') or
            self.path == '/api/user/info' or
            self.path == '/api/plans'):
            return self._handle_api()

        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            provider = body.get('provider', 'deepseek')
            api_key = self.headers.get('x-api-key', '')
            print(f"Provider: {provider}, key: {api_key[:12]}...", flush=True)

            if provider == 'deepseek':
                data = proxy_deepseek(api_key, body)
            else:
                data = proxy_anthropic(api_key, body)

            print(f"API success ({len(data)} bytes)", flush=True)
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(data)
        except urllib.error.HTTPError as e:
            err_body = e.read().decode()
            print(f"API error {e.code}: {err_body}", flush=True)
            self.send_response(e.code)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(err_body.encode())
        except Exception as e:
            traceback.print_exc()
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode())

    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode())

    def _read_body(self):
        length = int(self.headers.get('Content-Length', 0))
        return json.loads(self.rfile.read(length))

    def _handle_api(self):
        try:
            # Only order/callback endpoints require the payments module
            _needs_pay = any(self.path.startswith(p) for p in (
                '/api/order/', '/api/callback/'
            ))
            if _needs_pay and not _has_pay:
                return self._send_json({"error": "支付模块未安装，该功能不可用"}, 503)
            if self.path == '/api/auth/register':
                body = self._read_body()
                username = body.get('username', '').strip()
                password = body.get('password', '').strip()
                if not username or not password:
                    return self._send_json({"error": "用户名和密码不能为空"}, 400)
                if len(username) < 2 or len(password) < 4:
                    return self._send_json({"error": "用户名至少2字符，密码至少4字符"}, 400)
                result = db.create_user(username, password)
                if result['ok']:
                    return self._send_json({"ok": True, "credits": 2})
                return self._send_json({"error": result['error']}, 409)

            elif self.path == '/api/auth/login':
                body = self._read_body()
                username = body.get('username', '').strip()
                password = body.get('password', '').strip()
                if not username or not password:
                    return self._send_json({"error": "用户名和密码不能为空"}, 400)
                result = db.verify_user(username, password)
                if result['ok']:
                    return self._send_json({"ok": True, "user": result['user']})
                return self._send_json({"error": result['error']}, 401)

            elif self.path.startswith('/api/user/info'):
                query = self.path.split('?', 1)[1] if '?' in self.path else ''
                params = dict(x.split('=') for x in query.split('&')) if query else {}
                username = params.get('username', '')
                if not username:
                    return self._send_json({"error": "缺少username"}, 400)
                user = db.get_user(username)
                if user:
                    return self._send_json({"ok": True, "user": user})
                return self._send_json({"error": "用户不存在"}, 404)

            elif self.path == '/api/plans':
                if _has_pay:
                    return self._send_json({"plans": _pay_config['plans']})
                return self._send_json({"plans": [
                    {"id": "tier_10", "name": "10 积分", "credits": 10, "amount_cents": 0},
                    {"id": "tier_30", "name": "30 积分", "credits": 30, "amount_cents": 0},
                    {"id": "tier_100", "name": "100 积分", "credits": 100, "amount_cents": 0},
                ]})

            elif self.path == '/api/order/create':
                body = self._read_body()
                username = body.get('username', '').strip()
                plan_id = body.get('plan_id')
                method = body.get('method', 'wechat')
                trade_type = body.get('trade_type', 'native')

                if not username:
                    return self._send_json({"error": "请先登录"}, 401)

                plan = next((p for p in _pay_config['plans'] if p['id'] == plan_id), None)
                if not plan:
                    return self._send_json({"error": "无效的套餐"}, 400)
                if method not in ('wechat', 'alipay'):
                    return self._send_json({"error": "不支持的支付方式"}, 400)
                if trade_type not in ('native', 'h5', 'wap'):
                    return self._send_json({"error": "不支持的交易类型"}, 400)

                result = payments.create_payment(_pay_config, plan, method, trade_type, username)
                if 'error' in result:
                    return self._send_json(result, 502)

                db.create_order(
                    order_id=result['order_id'],
                    username=username,
                    plan_id=plan_id,
                    credits=plan['credits'],
                    amount_cents=plan['amount_cents'],
                    method=method,
                    trade_type=trade_type,
                    pay_url=result.get('qr_url') or result.get('mweb_url') or ''
                )
                return self._send_json({
                    "order_id": result['order_id'],
                    "qr_url": result.get('qr_url'),
                    "mweb_url": result.get('mweb_url')
                })

            elif self.path.startswith('/api/order/status'):
                query = self.path.split('?', 1)[1] if '?' in self.path else ''
                params = dict(x.split('=') for x in query.split('&')) if query else {}
                order_id = params.get('order_id', '')
                username = params.get('username', '')
                if not order_id:
                    return self._send_json({"error": "缺少order_id"}, 400)

                order = db.get_order(order_id)
                if not order:
                    return self._send_json({"error": "订单不存在"}, 404)
                if order['username'] != username:
                    return self._send_json({"error": "无权查看此订单"}, 403)
                return self._send_json({"order_id": order['id'], "status": order['status']})

            elif self.path.startswith('/api/callback/wechat/mock'):
                # 沙箱模式：模拟支付成功
                query = self.path.split('?', 1)[1] if '?' in self.path else ''
                params = dict(x.split('=') for x in query.split('&')) if query else {}
                order_id = params.get('order_id', '')
                if order_id:
                    is_first = db.update_order_status(order_id, 'paid')
                    if is_first:
                        order = db.get_order(order_id)
                        if order:
                            db.add_credits(order['username'], order['credits'], 'recharge', order_id)
                return self._send_json({"ok": True})

            elif self.path.startswith('/api/callback/alipay/mock'):
                # 沙箱模式：模拟支付成功
                query = self.path.split('?', 1)[1] if '?' in self.path else ''
                params = dict(x.split('=') for x in query.split('&')) if query else {}
                order_id = params.get('order_id', '')
                if order_id:
                    is_first = db.update_order_status(order_id, 'paid')
                    if is_first:
                        order = db.get_order(order_id)
                        if order:
                            db.add_credits(order['username'], order['credits'], 'recharge', order_id)
                return self._send_json({"ok": True})

            elif self.path == '/api/callback/wechat':
                body = self.rfile.read(int(self.headers.get('Content-Length', 0)))
                verified = payments.verify_callback(_pay_config, 'wechat',
                    {k: self.headers.get(k, '') for k in self.headers.keys()}, body)

                if not verified:
                    return self._send_json({"code": "FAIL", "message": "签名验证失败"}, 400)

                data = json.loads(body) if body else {}
                order_id = data.get('out_trade_no', '')
                if order_id:
                    is_first = db.update_order_status(order_id, 'paid')
                    if is_first:
                        order = db.get_order(order_id)
                        if order:
                            db.add_credits(order['username'], order['credits'], 'recharge', order_id)
                return self._send_json({"code": "SUCCESS"})

            elif self.path == '/api/callback/alipay':
                body = self.rfile.read(int(self.headers.get('Content-Length', 0)))
                verified = payments.verify_callback(_pay_config, 'alipay', {}, body)

                if not verified:
                    return self._send_json({"code": "FAIL", "message": "签名验证失败"}, 400)

                import urllib.parse
                data = urllib.parse.parse_qs(body.decode()) if body else {}
                order_id = (data.get('out_trade_no', [''])[0] if isinstance(data.get('out_trade_no'), list) else data.get('out_trade_no', ''))
                trade_status = (data.get('trade_status', [''])[0] if isinstance(data.get('trade_status'), list) else data.get('trade_status', ''))
                if order_id and trade_status in ('TRADE_SUCCESS', 'TRADE_FINISHED'):
                    is_first = db.update_order_status(order_id, 'paid')
                    if is_first:
                        order = db.get_order(order_id)
                        if order:
                            db.add_credits(order['username'], order['credits'], 'recharge', order_id)
                return self._send_json({"msg": "success"})

            elif self.path == '/api/credits/recharge':
                body = self._read_body()
                username = body.get('username', 'local').strip()
                credits = int(body.get('credits', 0))
                if credits <= 0:
                    return self._send_json({"error": "充值积分必须大于0"}, 400)
                result = db.add_credits(username, credits, 'sandbox-recharge', 'direct')
                return self._send_json({"ok": True, "credits": result['credits'], "added": credits})

            elif self.path.startswith('/api/credits') and self.path != '/api/credits/deduct' and self.path != '/api/credits/recharge':
                query = self.path.split('?', 1)[1] if '?' in self.path else ''
                params = dict(x.split('=') for x in query.split('&')) if query else {}
                username = params.get('username', 'local')
                user = db.get_user(username)
                return self._send_json({"ok": True, "credits": user['credits'] if user else 0})

            elif self.path == '/api/credits/deduct':
                body = self._read_body()
                username = body.get('username', '').strip()
                delta = body.get('delta', 2)
                reason = body.get('reason', 'unknown')

                if not username:
                    return self._send_json({"error": "请先登录"}, 401)

                result = db.deduct_credits(username, delta, reason)
                if result['ok']:
                    return self._send_json({"ok": True, "credits": result['credits']})
                return self._send_json({"error": result['error'], "credits": result['credits']}, 402)

            elif self.path == '/api/admin/users':
                users = db.get_all_users()
                return self._send_json({"users": users, "order_count": db.get_order_count()})

            elif self.path == '/api/admin/credits':
                body = self._read_body()
                username = body.get('username', '').strip()
                credits = int(body.get('credits', 0))
                if not username:
                    return self._send_json({"error": "缺少username"}, 400)
                result = db.set_credits(username, credits)
                if result['ok']:
                    return self._send_json(result)
                return self._send_json(result, 404)

            else:
                return self._send_json({"error": "Not Found"}, 404)

        except Exception as e:
            traceback.print_exc()
            self._send_json({"error": str(e)}, 500)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, x-api-key')
        self.end_headers()

print(f'简历生成器已启动: http://localhost:{PORT}', flush=True)
http.server.HTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
