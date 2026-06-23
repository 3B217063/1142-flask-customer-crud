# Flask-WTF + SQLite 客戶管理系統

1142 Web 程式設計期末考作業。具備登入驗證與完整 CRUD 功能的客戶管理系統，使用 Flask-WTF 處理表單驗證與 CSRF 防護，SQLite 儲存資料，前端採用 Pico CSS v2。

## 功能

- Session 登入／登出（預設管理員：`admin` / `admin123`）
- 客戶資料新增、列表、編輯、刪除
- Flask-WTF 表單驗證與 CSRF 防護
- SQLite 參數化查詢

## 環境需求

- Python 3.8+

## 安裝與執行

```bash
cd final_exam
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
python app.py
```

瀏覽器開啟 http://127.0.0.1:5000

## 專案結構

```
final_exam/
├── app.py
├── requirements.txt
├── static/css/style.css
└── templates/
    ├── base.html
    ├── index.html
    ├── login.html
    ├── customers.html
    ├── customer_form.html
    └── error.html
```

## About

Flask-WTF + SQLite customer management system with login session control and Pico CSS v2 frontend for 1142 Web Programming final exam.
