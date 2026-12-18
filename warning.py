from flask import Blueprint, request, jsonify
import sqlite3

warning_bp = Blueprint("warning", __name__)

# 三维风险计算、大额预警、冲动消费明细
@warning_bp.route("/risk", methods=["GET"])
def risk_calc():
    user_id = request.args.get("user_id", type=int)
    month = request.args.get("month")  # 格式 2026-12
    big_threshold = request.args.get("big_threshold", 500, type=float)
    if not user_id or not month:
        return jsonify({"code":400, "msg":"缺少user_id或month"}),400

    conn = sqlite3.connect("consume.db")
    cur = conn.cursor()
    # 当月全部账单
    cur.execute('''
        SELECT id, amount, category, consume_time, mood, remark
        FROM consume
        WHERE user_id=? AND strftime('%Y-%m', consume_time)=?
        ORDER BY consume_time
    ''', (user_id, month))
    bills = cur.fetchall()
    conn.close()

    bill_list = []
    big_count = 0
    impulse_list = []
    total_month = 0
    for b in bills:
        item = {
            "id":b[0], "amount":b[1], "category":b[2],
            "consume_time":b[3], "mood":b[4], "remark":b[5]
        }
        total_month += b[1]
        if b[1] >= big_threshold:
            big_count += 1
            impulse_list.append(item)
        bill_list.append(item)

    # 简单风险等级（课程设计够用，后面你们可以自己调公式）
    if big_count >= 3 or total_month > 8000:
        level = "高风险"
    elif big_count >= 1 or total_month > 4000:
        level = "中风险"
    else:
        level = "低风险"

    return jsonify({
        "code":200,
        "level": level,
        "month_total": total_month,
        "big_consume_count": big_count,
        "impulse_detail": impulse_list
    })

# 月末花销预测
@warning_bp.route("/predict", methods=["GET"])
def predict_budget():
    user_id = request.args.get("user_id", type=int)
    month = request.args.get("month")
    budget = request.args.get("budget", 5000, type=float)
    if not user_id or not month:
        return jsonify({"code":400, "msg":"缺少user_id或month"}),400

    conn = sqlite3.connect("consume.db")
    cur = conn.cursor()
    cur.execute('''
        SELECT SUM(amount), COUNT(id), strftime('%d', consume_time)
        FROM consume
        WHERE user_id=? AND strftime('%Y-%m', consume_time)=?
    ''', (user_id, month))
    row = cur.fetchone()
    conn.close()

    sum_now = row[0] if row[0] else 0
    day_now = int(row[2]) if row[2] else 1
    day_total = 30
    # 按日均推算整月
    if day_now == 0:
        predict = sum_now
    else:
        predict = sum_now / day_now * day_total

    over = predict > budget
    return jsonify({
        "code":200,
        "spent": sum_now,
        "predict_total": round(predict,2),
        "budget": budget,
        "is_over": over
    })
