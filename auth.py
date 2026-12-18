from flask import Blueprint, request, jsonify
import sqlite3

auth_bp = Blueprint('auth', __name__)

# 注册接口
@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return jsonify({"code":400, "msg":"用户名和密码不能为空"}), 400

    conn = sqlite3.connect("consume.db")
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO user(username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        return jsonify({"code":200, "msg":"注册成功"})
    except sqlite3.IntegrityError:
        return jsonify({"code":400, "msg":"用户名已存在"}),400
    finally:
        conn.close()

# 登录接口
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return jsonify({"code":400, "msg":"用户名和密码不能为空"}),400

    conn = sqlite3.connect("consume.db")
    cur = conn.cursor()
    cur.execute("SELECT id FROM user WHERE username=? AND password=?", (username, password))
    row = cur.fetchone()
    conn.close()
    if row:
        return jsonify({"code":200, "msg":"登录成功", "user_id": row[0]})
    else:
        return jsonify({"code":401, "msg":"账号或密码错误"}),401
