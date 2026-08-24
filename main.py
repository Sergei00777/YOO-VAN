from flask import Flask, render_template, request, jsonify
import os
import json
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'yuvan-secret-key-2026'

# ===== МАРШРУТЫ =====

@app.route('/')
def index():
    """Главная страница (вся информация здесь)"""
    return render_template('index.html')

# ===== ОБРАБОТКА ФОРМ =====

@app.route('/submit-credit', methods=['POST'])
def submit_credit():
    try:
        data = {
            'name': request.form.get('name', ''),
            'phone': request.form.get('phone', ''),
            'amount': request.form.get('amount', ''),
            'term': request.form.get('term', ''),
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        with open('applications.json', 'a', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
            f.write('\n')
        return jsonify({
            'success': True,
            'message': 'Ваша заявка принята! Мы свяжемся с вами в ближайшее время.'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Ошибка: {str(e)}'
        }), 500

@app.route('/submit-callback', methods=['POST'])
def submit_callback():
    try:
        data = {
            'name': request.form.get('name', ''),
            'phone': request.form.get('phone', ''),
            'comment': request.form.get('comment', ''),
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        with open('callbacks.json', 'a', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
            f.write('\n')
        return jsonify({
            'success': True,
            'message': 'Заявка на звонок принята!'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Ошибка: {str(e)}'
        }), 500

# ===== API =====

@app.route('/api/credit-calc', methods=['POST'])
def credit_calc():
    try:
        amount = float(request.json.get('amount', 0))
        term = int(request.json.get('term', 60))
        rate = float(request.json.get('rate', 18))
        monthly_rate = rate / 100 / 12
        if monthly_rate == 0:
            monthly_payment = amount / term
        else:
            monthly_payment = amount * (monthly_rate * (1 + monthly_rate) ** term) / ((1 + monthly_rate) ** term - 1)
        total_payment = monthly_payment * term
        overpayment = total_payment - amount
        return jsonify({
            'success': True,
            'monthly_payment': round(monthly_payment, 2),
            'total_payment': round(total_payment, 2),
            'overpayment': round(overpayment, 2),
            'term': term,
            'rate': rate
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

# ===== ЗАПУСК =====

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)