import os
from flask import Flask, request, jsonify
import gspread
from oauth2client.service_account import ServiceAccountCredentials

app = Flask(__name__)

# 1. إعداد جوجل شيت
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
# تأكد أن اسم الملف مطابق تماماً للملف الذي سترفعه
creds = ServiceAccountCredentials.from_json_keyfile_name("project-for-sales-51bb4d4f62dc.json", scope)
client = gspread.authorize(creds)
sheet = client.open("Sales Distribution System")

@app.route('/webhook', methods=['GET', 'POST'])
def webhook():
    # التحقق من فيسبوك عند الربط لأول مرة
    if request.method == 'GET':
        verify_token = "START_RIGHT_2026" # اختر أي كلمة سر تريدها
        mode = request.args.get('hub.mode')
        token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        
        if mode == 'subscribe' and token == verify_token:
            return challenge, 200
        return 'Verification token mismatch', 403

    # استقبال الرسالة وتوزيعها
    if request.method == 'POST':
        data = request.json
        try:
            # استخراج بيانات العميل من هيكل رسائل واتساب
            entry = data['entry'][0]['changes'][0]['value']
            contact = entry['contacts'][0]
            phone = contact['wa_id']
            name = contact['profile']['name']
            
            distribute_lead(name, phone)
            return 'Success', 200
        except Exception as e:
            print(f"Error: {e}")
            return 'No data', 200

def distribute_lead(name, phone):
    settings_tab = sheet.worksheet("Settings")
    last_index = int(settings_tab.acell('A1').value)
    sales_team = ["Sales_1", "Sales_2"] # أسماء التبويبات في الشيت
    
    current_index = (last_index + 1) % len(sales_team)
    assigned_sales = sales_team[current_index]
    
    sales_tab = sheet.worksheet(assigned_sales)
    sales_tab.append_row([name, phone, "New Lead"])
    settings_tab.update('A1', [[current_index]])

if __name__ == "__main__":
    # ريندر يحدد المنفذ تلقائياً
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)