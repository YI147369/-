import os, json, hashlib, time
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
DB_PATH = os.path.join(DB_DIR, 'db.json')

_db = None

def _load():
    global _db
    if _db is not None:
        return _db
    if os.path.exists(DB_PATH):
        with open(DB_PATH, 'r', encoding='utf-8') as f:
            _db = json.load(f)
    else:
        _db = {"users": {}, "orders": {}}
    return _db

def _save():
    os.makedirs(DB_DIR, exist_ok=True)
    with open(DB_PATH, 'w', encoding='utf-8') as f:
        json.dump(_db, f, ensure_ascii=False, indent=2)

def _hash(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def init_db():
    db = _load()
    if "local" not in db["users"]:
        db["users"]["local"] = {
            "username": "local",
            "password_hash": _hash("local"),
            "credits": 3,
            "created_at": datetime.now().isoformat()
        }
        _save()

def create_user(username, password):
    db = _load()
    if username in db["users"]:
        return {"ok": False, "error": "用户名已存在"}
    db["users"][username] = {
        "username": username,
        "password_hash": _hash(password),
        "credits": 2,
        "created_at": datetime.now().isoformat()
    }
    _save()
    return {"ok": True}

def verify_user(username, password):
    db = _load()
    user = db["users"].get(username)
    if not user:
        return {"ok": False, "error": "用户不存在"}
    if user["password_hash"] != _hash(password):
        return {"ok": False, "error": "密码错误"}
    return {"ok": True, "user": {"username": username, "credits": user["credits"]}}

def get_user(username):
    db = _load()
    user = db["users"].get(username)
    if not user:
        return None
    return {"username": username, "credits": user["credits"], "created_at": user.get("created_at", "")}

def create_order(order_id, username, plan_id, credits, amount_cents, method, trade_type, pay_url):
    db = _load()
    db["orders"][order_id] = {
        "id": order_id,
        "username": username,
        "plan_id": plan_id,
        "credits": credits,
        "amount_cents": amount_cents,
        "method": method,
        "trade_type": trade_type,
        "pay_url": pay_url,
        "status": "pending",
        "created_at": datetime.now().isoformat()
    }
    _save()

def get_order(order_id):
    db = _load()
    return db["orders"].get(order_id)

def update_order_status(order_id, status):
    db = _load()
    order = db["orders"].get(order_id)
    if not order:
        return False
    is_first = order["status"] != "paid"
    order["status"] = status
    _save()
    return is_first

def add_credits(username, credits, reason, order_id):
    db = _load()
    user = db["users"].get(username)
    if not user:
        user = db["users"][username] = {
            "username": username,
            "password_hash": "",
            "credits": 0,
            "created_at": datetime.now().isoformat()
        }
    user["credits"] = user.get("credits", 0) + credits
    _save()
    return {"credits": user["credits"]}

def deduct_credits(username, delta, reason):
    db = _load()
    user = db["users"].get(username)
    if not user:
        return {"ok": False, "error": "用户不存在", "credits": 0}
    current = user.get("credits", 0)
    if current < delta:
        return {"ok": False, "error": "积分不足", "credits": current}
    user["credits"] = current - delta
    _save()
    return {"ok": True, "credits": user["credits"]}

def get_all_users():
    db = _load()
    users = []
    for username, u in db["users"].items():
        users.append({"username": username, "credits": u.get("credits", 0), "created_at": u.get("created_at", "")})
    return users

def set_credits(username, credits):
    db = _load()
    user = db["users"].get(username)
    if not user:
        return {"ok": False, "error": "用户不存在"}
    user["credits"] = max(0, credits)
    _save()
    return {"ok": True, "credits": user["credits"]}

def get_order_count():
    db = _load()
    return len(db.get("orders", {}))
