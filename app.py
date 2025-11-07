from flask import Flask, request, redirect, render_template_string
import sqlite3, string, random, os

app = Flask(__name__)

# ===== إعداد قاعدة البيانات =====
if not os.path.exists("urls.db"):
    conn = sqlite3.connect("urls.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE urls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    short TEXT UNIQUE,
                    original TEXT
                )""")
    conn.commit()
    conn.close()

# ===== HTML (واجهة المستخدم) =====
HTML_PAGE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <title>مولد الروابط المختصرة | multaqaquds.com</title>
  <style>
    body { font-family: 'Tahoma', sans-serif; background-color: #f0f0f0; text-align: center; padding: 50px; }
    h1 { color: #333; }
    form { background: white; padding: 20px; border-radius: 10px; display: inline-block; }
    input[type=url] { width: 300px; padding: 10px; border: 1px solid #ccc; border-radius: 5px; }
    input[type=submit] { padding: 10px 20px; background: #007bff; border: none; color: white; border-radius: 5px; cursor: pointer; }
    .result { margin-top: 20px; font-size: 18px; }
    a { color: #007bff; text-decoration: none; }
  </style>
</head>
<body>
  <h1>🔗 مولد الروابط المختصرة</h1>
  <form action="/" method="post">
    <input type="url" name="url" placeholder="أدخل الرابط الطويل هنا" required />
    <input type="submit" value="اختصر الرابط" />
  </form>

  {% if short_url %}
  <div class="result">
    ✅ رابطك المختصر:<br>
    <a href="{{ short_url }}" target="_blank">{{ short_url }}</a>
  </div>
  {% endif %}
</body>
</html>
"""

# ===== دالة توليد كود قصير =====
def generate_short_code(length=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

# ===== الصفحة الرئيسية =====
@app.route("/", methods=["GET", "POST"])
def index():
    short_url = None
    if request.method == "POST":
        original = request.form["url"].strip()
        conn = sqlite3.connect("urls.db")
        c = conn.cursor()

        # توليد كود قصير فريد
        code = generate_short_code()
        c.execute("INSERT INTO urls (short, original) VALUES (?, ?)", (code, original))
        conn.commit()
        conn.close()

        # إنشاء الرابط المختصر الكامل
        short_url = request.host_url + code
    return render_template_string(HTML_PAGE, short_url=short_url)

# ===== إعادة التوجيه عند زيارة الرابط القصير =====
@app.route("/<code>")
def redirect_to_original(code):
    conn = sqlite3.connect("urls.db")
    c = conn.cursor()
    c.execute("SELECT original FROM urls WHERE short=?", (code,))
    result = c.fetchone()
    conn.close()
    if result:
        return redirect(result[0])
    else:
        return "<h3>❌ الرابط غير موجود</h3>", 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
