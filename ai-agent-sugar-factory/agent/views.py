#views.py
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.conf import settings
import cx_Oracle
import json
from transformers import pipeline
import unicodedata
import base64
import os
from django.contrib.auth import logout
from transformers import T5Tokenizer, T5ForConditionalGeneration
from agent.models import Farmer
from agent.models import TransporterView
from agent.models import TransporterDetailView
from agent.models import CaneregVkrm
from agent.models import CaneBillDetailsVkrm
from agent.models import CaneyardWeight, CaneregVkrm
from django.db.models import Sum, Count
from agent.models import Farmer, Village, MemFreeSugarViewVkrm
from agent.models import MemFreeSugarViewVkrm
from agent.models import CounterIssue
from agent.models import CompostSaleView
from datetime import datetime
from agent.models import EmployeeView
from agent.models import LeaveOpBalance, LeaveTransaction, LeaveTypeMaster,PaysheetDetail,DeductionTypeMaster
from agent.models import ViewEmployeeSalaryVkrm
from collections import defaultdict
import logging
import re
import warnings
from django.db.models import Sum
from decimal import Decimal
from .models import TaMuster, TaPunches
from .models import ViewCaneyardWeightVkrm
from agent.models import LeaveTransaction
from agent.models import LeaveOpBalance





warnings.filterwarnings("ignore", category=UserWarning)

logging.basicConfig(
    filename='ask_view.log',
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    encoding='utf-8'  # Ensure Marathi support
)


#classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
#classifier = pipeline("zero-shot-classification", model="xlm-roberta-large-xnli")
#generator = pipeline("text-generation", model="EleutherAI/gpt-neo-125M", tokenizer="EleutherAI/gpt-neo-125M", pad_token_id=50256)
#generator = pipeline("text2text-generation", model="google/flan-t5-base", tokenizer="google/flan-t5-base")
generator = pipeline("text2text-generation", model="google/flan-t5-base")


tokenizer = T5Tokenizer.from_pretrained("google/flan-t5-large")
model = T5ForConditionalGeneration.from_pretrained("google/flan-t5-large")

# Normalize (Marathi + English दोन्ही साठी)
def normalize(text):
    # विशेष कॅरेक्टर्स काढून टाका
    text = re.sub(r'[^\w\s]', '', text)
    # NFKC normalization आणि lowercase
    return unicodedata.normalize('NFKC', text.strip().lower())

FARMER_INTENTS = {
    "sugar": ["साखर", "सभासद साखर", "फ्री साखर", "शिल्लक साखर", "विल्हेवाट", "sakhar", "shakkar", "free sugar"],
    "tonnage": ["टनेज", "तोल", "net वजन", "total weight", "tonnage", "उस तोल"],
    "registration": ["नोंदणी", "रजिस्ट्रेशन", "ऊस नोंदणी", "reg", "lagan", "nond"],
    "bill": ["बिल", "उस बिल", "payment", "net amount", "debit", "कपात"],
    "sugar_lift_history": ["साखर उचल", "उचलली", "पावती", "गाडी क्रमांक", "pickup", "receipt"],
    "compost": ["कंपोस्ट", "कॅम्पोस्त", "काम्पोस्त", "प्रेसमड", "मळी", "organic", "खत"],
}

TRANSPORTER_INTENTS = {
    "vehicle_info": ["वाहन", "गाडी", "ट्रक", "वाहन माहिती", "vehicle", "truck"],
    "trailer_info": ["ट्रेलर", "ट्रालर", "ट्रेलर क्रमांक", "tralor", "trailer info"],
    "harvester_info": ["हर्वेस्टर", "harvester", "कटाई", "कटाई यंत्र"],
    "village_info": ["गाव", "गावाचं नाव", "village"],
}

EMPLOYEE_INTENTS = {
    "leave_balance": ["शिल्लक रजा", "रजा किती उरल्या", "available leaves", "उपलब्ध रजा", "माझ्या रजा", "बॅलेन्स रजा", "लेव्ह बॅलन्स", "उरलेल्या रजा", "किती रजा आहेत", "leave"],
    "leave_history": ["रजा घेतल्या", "कधी रजा घेतल्या", "leave history", "रजेचा इतिहास"],
    "salary_slip": ["पगार", "पगार पावती", "salary slip", "pay slip", "slip", "वेतन"],
    "designation": ["पद", "designation", "माझं पद", "role"],
    "department": ["विभाग", "माझा विभाग", "department info"],
}


# Intent Mapping
INTENT_MAP = {
    "farmer": FARMER_INTENTS,
    "transporter": TRANSPORTER_INTENTS,
    "employee": EMPLOYEE_INTENTS
}


# Function to detect intent
def detect_intent(user_text, role="farmer"):
    user_text = normalize(user_text)
    logging.info(f"Normalized Query: {user_text}")

    intents = INTENT_MAP.get(role, {})
    for intent, keywords in intents.items():
        for kw in keywords:
            normalized_kw = normalize(kw)
            logging.info(f"Checking intent: {intent}, Keyword: {normalized_kw}")
            if normalized_kw in user_text:
                logging.info(f"Intent matched: {intent}")
                return intent
    logging.info("No intent matched, returning 'unknown'")
    return "unknown" 





# Database Connection
def get_db_connection():
    return cx_Oracle.connect(settings.ORACLE_USER, settings.ORACLE_PASSWORD, settings.DB_DSN)

    # Intent Detection
# Intent Detection - Move this OUTSIDE of any function!

logging.basicConfig(filename='model_load.log', level=logging.INFO)

classifier = None
try:
    logging.info("Loading classifier model...")
    classifier = pipeline("zero-shot-classification", model="joeddav/xlm-roberta-large-xnli")
    logging.info("Classifier model loaded successfully.")
except Exception as e:
    logging.error(f"Failed to load model: {str(e)}")
    classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")  # Fallback


def huggingface_intent_logic(query, role="farmer"):
    if classifier is None:
        logging.warning("⚠️ Classifier not initialized!")
        return None
    labels = list(INTENT_MAP.get(role, {}).keys())
    if not labels:
        return None

    result = classifier(query, candidate_labels=labels)
    top_label = result['labels'][0]
    confidence = result['scores'][0]
    
    
    if confidence > 0.25:
        logging.info(f"Intent Detection: Query={query}, Intent={top_label}, Confidence={confidence}")
        return top_label
    return None


# Login View
# Farmer Login View
def login_view(request):
    if request.method == "POST":
        farmer_code = request.POST.get("farmer_code", "").strip()
        logging.info(f"Login Attempt - Farmer Code Input: {farmer_code}")

        try:
            farmer = Farmer.objects.filter(old_code=farmer_code).first()
            if farmer:
                request.session['farmer_code'] = farmer.farmer_cd
                request.session['old_code'] = farmer.old_code
                request.session['user_role'] = 'farmer'
                logging.info(f"Login Success - Farmer Code: {farmer.farmer_cd}, Old Code: {farmer.old_code}")
                return redirect("dashboard")
            else:
                messages.error(request, "❌ अवैध कोड किंवा मोबाईल नंबर")
        except Exception as e:
            logging.error(f"DB Error in login_view: {str(e)}")
            messages.error(request, f"DB त्रुटी: {str(e)}")

    return render(request, "agent/login.html")


# Transporter Login View
def transporter_login(request):
    if request.method == "POST":
        code = request.POST.get("transporter_code", "").strip()
        mobile = request.POST.get("mobile_number", "").strip()[-10:]

        try:
            transporter = TransporterView.objects.filter(transporter_cd=code, mobile=mobile).first()

            if transporter:
                request.session['transporter_code'] = transporter.transporter_cd
                request.session['transporter_name'] = transporter.transporter_name
                
                                # ✅ Role assign करा
                request.session['user_role'] = 'transporter'

                return redirect("transporter_dashboard")
            else:
                messages.error(request, "❌ अवैध कोड किंवा मोबाईल नंबर")
        except Exception as e:
            messages.error(request, f"DB त्रुटी: {str(e)}")

    return redirect("login")




# Transporter Dashboard View
def transporter_dashboard(request):
    code = request.session.get("transporter_code")
    name = request.session.get("transporter_name")

    if not code:
        messages.warning(request, "कृपया लॉगिन करा")
        return redirect("login")

    village = vehicle_type = vehicle_no = tralor_1 = tralor_2 = harvester_name = ""
    vehicletype_cd = 2  # default fallback
    harvester_cd = ""

    try:
        transporter_data = TransporterDetailView.objects.filter(transporter_cd=code).first()
        if transporter_data:
            village = transporter_data.village_name
            vehicle_type = transporter_data.vehicle_type
            vehicletype_cd = transporter_data.vehicletype_cd or 2
            vehicle_no = transporter_data.vehicle_no
            tralor_1 = transporter_data.tralor_1
            tralor_2 = transporter_data.tralor_2
            harvester_cd = transporter_data.harvester_cd
            harvester_name = transporter_data.harvester_name
    except Exception as e:
        print(f"⚠️ Dashboard Error: {e}")

    photo_base64 = get_transporter_photo_base64(code, vehicletype_cd)

    return render(request, "agent/transporter_dashboard.html", {
        "code": code,
        "name": name,
        "village": village,
        "vehicle_type": vehicle_type,
        "vehicle_no": vehicle_no,
        "tralor_1": tralor_1,
        "tralor_2": tralor_2,
        "harvester_cd": harvester_cd,
        "harvester_name": harvester_name,
        "photo_base64": photo_base64
    })


# Employee Login View
def employee_login(request):
    if request.method == "POST":
        emp_code = request.POST.get("employee_code", "").strip()
        mobile = request.POST.get("mobile_number", "").strip()[-10:]

        print(f"DEBUG: emp_code={emp_code}, mobile={mobile}")

        try:
            employee = EmployeeView.objects.filter(employee_cd=emp_code, mobile=mobile).first()
            print(f"DEBUG: employee match = {employee}")

            if employee:
                request.session['employee_code'] = employee.employee_cd
                request.session['employee_name'] = employee.employee_name

                 # ✅ Role assign करा
                request.session['user_role'] = 'employee'

                return redirect("employee_dashboard")
            else:
                messages.error(request, "❌ अवैध कोड किंवा मोबाईल नंबर")
        except Exception as e:
            print(f"❌ DB Error: {e}")
            messages.error(request, f"DB त्रुटी: {str(e)}")

    return redirect("login")



# Employee Dashboard View
def employee_dashboard(request):
    code = request.session.get("employee_code")
    name = request.session.get("employee_name")

    if not code:
        messages.warning(request, "कृपया लॉगिन करा")
        return redirect("login")

    try:
        employee = EmployeeView.objects.filter(employee_cd=code).first()
    except Exception as e:
        print(f"⚠️ employee_dashboard error: {e}")
        employee = None

    photo_base64 = get_employee_photo_base64(code) if employee else None

    return render(request, "agent/employee_dashboard.html", {
        "code": code,
        "name": name,
        "designation": getattr(employee, "designation", "माहिती नाही"),
        "department": getattr(employee, "department", "माहिती नाही"),
        "mobile": getattr(employee, "mobile", ""),
        "address": getattr(employee, "address", ""),
        "birth_date" : getattr(employee, "birth_date", ""),
        "employee_type" : getattr(employee, "employee_type", ""),
        "photo_base64": photo_base64
        # ⛔ leave_balances, leave_history — REMOVE!
    })



from django.db.models import Sum
from agent.models import LeaveOpBalance, LeaveTransaction, LeaveTypeMaster


def fetch_leave_balance(employee_code):

    try:

        result = []

        # 1️⃣ latest year
        year_row = (
            LeaveOpBalance.objects
            .filter(employee_cd=employee_code)
            .order_by("-year_cd")
            .values("year_cd")
            .first()
        )

        if not year_row:
            return {"type": "leave_balance", "data": []}

        current_year = year_row["year_cd"]

        # 2️⃣ opening balance
        op_rows = LeaveOpBalance.objects.filter(
            employee_cd=employee_code,
            year_cd=current_year
        )

        opbal_map = {}
        for r in op_rows:
            opbal_map[str(r.leave_cd)] = float(r.credit or 0)

        # 3️⃣ credited leave
        credited_rows = (
            LeaveTransaction.objects
            .filter(
                employee_cd=employee_code,
                year_cd=current_year,
                leave_flag__startswith="CREDIT"
            )
            .values("leave_cd")
            .annotate(total=Sum("credit_leave"))
        )

        credited_map = {}
        for r in credited_rows:
            credited_map[str(r["leave_cd"])] = float(r["total"] or 0)

        # 4️⃣ taken leave
        taken_rows = (
            LeaveTransaction.objects
            .filter(
                employee_cd=employee_code,
                year_cd=current_year,
                leave_flag__startswith="CONSUME"
            )
            .values("leave_cd")
            .annotate(total=Sum("debit_leave"))
        )

        taken_map = {}
        for r in taken_rows:
            taken_map[str(r["leave_cd"])] = float(r["total"] or 0)

        # 5️⃣ leave names
        leave_master = {
            str(l.leave_cd): l.leave_name
            for l in LeaveTypeMaster.objects.all()
        }

        # 6️⃣ combine leave codes
        all_leave_codes = set(opbal_map.keys()) | set(credited_map.keys()) | set(taken_map.keys())

        for leave_cd in all_leave_codes:

            opbal = opbal_map.get(leave_cd, 0)
            credited = credited_map.get(leave_cd, 0)

            opening = opbal + credited

            taken = taken_map.get(leave_cd, 0)

            balance = opening - taken

            result.append({
                "type": leave_master.get(leave_cd, leave_cd),
                "opening": opening,
                "taken": taken,
                "balance": balance
            })

        return {
            "type": "leave_balance",
            "year": current_year,
            "data": result
        }

    except Exception as e:

        print("Leave Balance Error:", e)

        return {
            "type": "error",
            "message": str(e)
        }

#fetch farmer photo
def get_farmer_photo_base64(old_code):
    try:
        path = f"//190.90.10.7/Report/MEMBER_PHOTO/{old_code}.jpg"
        #print(f"📷 PATH: {path}")  # Debug path
        with open(path, "rb") as image_file:
            encoded = base64.b64encode(image_file.read()).decode("utf-8")
            return f"data:image/jpeg;base64,{encoded}"
    except Exception as e:
        #print(f"⚠️ फोटो सापडला नाही: {e}")
        return None


#fetch Trans Photo
def get_transporter_photo_base64(transporter_cd, vehicletype_cd):
    try:
        prefix_map = {2: "T", 1: "D", 4: "B", 5: "A", 6: "H"}
        prefix = prefix_map.get(int(vehicletype_cd), "T")
        photo_name = f"{prefix}{transporter_cd}.jpg"
        photo_path = f"//190.90.10.7/Report/Trans_photo/{photo_name}"

        print(f"📷 PATH तपासत आहे: {photo_path}")
        print(f"🧪 File Exists: {os.path.exists(photo_path)}")

        if os.path.exists(photo_path):
            with open(photo_path, "rb") as img_file:
                encoded = base64.b64encode(img_file.read()).decode('utf-8')
                return f"data:image/jpeg;base64,{encoded}"
        else:
            print("❌ फोटो सापडला नाही")
            return None
    except Exception as e:
        print(f"❌ फोटो त्रुटी: {e}")
        return None


def get_employee_photo_base64(employee_code):
    try:
        # ✅ UNC network path (Windows share)
        path = f"//190.90.10.7/Report/emp_photo_old/{employee_code}.jpg"
        with open(path, "rb") as image_file:
            encoded = base64.b64encode(image_file.read()).decode("utf-8")
            return f"data:image/jpeg;base64,{encoded}"
    except Exception as e:
        print(f"⚠️ कर्मचारी फोटो सापडला नाही: {e}")
        return None        


  

# Dashboard View
def dashboard_view(request):
    farmer_code = request.session.get("farmer_code")
    logging.info(f"Dashboard View - Farmer Code: {farmer_code}")
    if not farmer_code:
        messages.warning(request, "कृपया लॉगिन करा.")
        return redirect("login")

    full_name = "शेतकरी"
    old_code = village = share_reg = total_shares = share_paid = bmr_date = None
    closing_reason_msg = None

    sugar_status = fetch_free_sugar_status(farmer_code)
    sugar_history = fetch_sugar_lift_history(farmer_code)

    if sugar_status.get("eligible") == False and sugar_status.get("reason") and sugar_status.get("reason") != "मोफत साखरेस पात्र नाही.":
        closing_reason_msg = sugar_status["reason"]

    try:
        farmer = Farmer.objects.filter(farmer_cd=farmer_code).first()
        sugar_view = MemFreeSugarViewVkrm.objects.filter(farmer_cd=farmer_code).first()
        village_name = None

        if farmer:
            full_name = " ".join(filter(None, [farmer.fname_dev, farmer.mname_dev, farmer.lname_dev]))
            old_code = farmer.old_code

            if farmer.village_cd:
                village = Village.objects.filter(village_cd=farmer.village_cd).first()
                village_name = village.village_dev if village else None

            if sugar_view:
                share_reg = sugar_view.share_reg_no
                total_shares = sugar_view.total_shares
                share_paid = sugar_view.shareamountpaid
                bmr_date = sugar_view.bmr_date
                if sugar_view.account_status == 'Y' and sugar_view.closing_reason:
                    closing_reason_msg = sugar_view.closing_reason

    except Exception as e:
        print(f"⚠️ Error in dashboard_view: {e}")

    photo_base64 = get_farmer_photo_base64(old_code) if old_code else None

    return render(request, "agent/dashboard.html", {
        "farmer_code": farmer_code,
        "full_name": full_name,
        "photo_base64": photo_base64,
        "old_code": old_code,
        "village": village_name,
        "share_reg": share_reg,
        "total_shares": total_shares,
        "share_paid": share_paid,
        "bmr_date": bmr_date,
        "sugar_status": sugar_status,
        "sugar_history": sugar_history,
        "closing_reason_msg": closing_reason_msg
    })



# Fetch Sugar Data
def fetch_free_sugar_status(farmer_code):
    try:
        row = MemFreeSugarViewVkrm.objects.filter(farmer_cd=farmer_code).first()

        if not row:
            return {"eligible": False, "reason": "माहिती मिळाली नाही."}

        reasons = []

        if (row.threeyearcane or 0) <= 0:
            reasons.append("तिन्ही वर्षांत उस पुरवठा नाही.")
        if row.canediversion == 'Y':
            reasons.append("अन्यत्र विल्हेवाट :आपण नोंद उस दुसरीकडे वळवला आहे.")
        if (row.shareamount or 0) - (row.shareamountpaid or 0) > 0:
            reasons.append("शेअर्स बाकी आहे.")
        if row.account_status == 'Y' and row.closing_reason:
            reasons.append(row.closing_reason)

        if reasons:
            return {"eligible": False, "reason": "\n".join([f"• {r}" for r in reasons])}

        return {
            "eligible": True,
            "alloted": row.allottedsugar,
            "lifted": row.liftedsugar,
            "balance": row.balancesugar
        }

    except Exception as e:
        print(f"⚠️ fetch_free_sugar_status ORM error: {e}")
        return {"eligible": False, "reason": "तांत्रिक त्रुटी."}



#sugar Lift History
def fetch_sugar_lift_history(farmer_code):
    try:
        records = CounterIssue.objects.filter(cust_cd=farmer_code).order_by('-issue_date')

        if not records.exists():
            return {"type": "error", "message": "📜 साखर उचल इतिहास सापडला नाही."}

        data = []
        for row in records:
            date_str = row.issue_date.strftime("%d-%m-%Y") if row.issue_date else ""
            qty_str = f"{float(row.issue_qty):.2f} किलो" if row.issue_qty else "0.00 किलो"

            data.append({
                "date": date_str,
                "qty": qty_str,
                "to": row.issue_to,
                "relation": row.relation
            })

        return {"type": "sugar_lift_history", "data": data}

    except Exception as e:
        print(f"⚠️ fetch_sugar_lift_history ORM error: {e}")
        return {"type": "error", "message": "⚠️ साखर उचल इतिहास मिळवताना अडचण आली."}


# Fetch Tonnage
def fetch_tonnage(farmer_code):
    try:
        qs = (CaneyardWeight.objects
              .filter(farmer_cd=farmer_code)
              .values('registration_no')
              .annotate(
                  total_net_weight=Sum('net_wt'),
                  trip_count=Count('trip_no')
              ))

        if not qs:
            return {"type": "error", "message": "❌ कोणतीही टनेज माहिती सापडली नाही."}

        # Pull related registration info
        reg_map = {reg.registration_no: reg for reg in CaneregVkrm.objects.filter(farmer_cd=farmer_code)}

        data = []
        for row in qs:
            reg_no = row['registration_no']
            reg = reg_map.get(reg_no)
            if not reg:
                continue
            data.append({
                "season": reg.season_cd,
                "plot": reg_no,
                "sarve": reg.serveno,
                "net_weight": f"{row['total_net_weight']:.3f}",
                "trip_no": row['trip_count']
            })

        data = sorted(data, key=lambda x: x['season'], reverse=True)
        return {"type": "tonnage", "data": data}

    except Exception as e:
        print(f"⚠️ fetch_tonnage ORM error: {e}")
        return {"type": "error", "message": "⚠️ तांत्रिक अडचण"}
    

def tonnage_detail(request):
    farmer_code = request.GET.get("farmer_code")
    if not farmer_code:
        return JsonResponse({"error": "Invalid request"}, status=400)

    queryset = ViewCaneyardWeightVkrm.objects.filter(farmer_cd=farmer_code)
    data = {}
    for reg in queryset:
        reg_no = reg.registration_no
        if reg_no not in data:
            data[reg_no] = {
                "season": reg.season_cd,
                "plot": reg.details,
                "reg_no": reg_no,
                "total_tonnage": 0,
                "trips": []
            }
        data[reg_no]["total_tonnage"] += reg.net_wt
        data[reg_no]["trips"].append({
            "date": reg.wtslip_date.strftime("%d-%m-%Y"),
            "net_wt": reg.net_wt,
            "vehicleno": reg.vehicleno,
            "fieldslip_no": reg.fieldslip_no,
            "harvester": reg.harvester_name,
            "transporter": reg.transporter_name,
            "vehicle_type": reg.vehicle_type
        })

    return JsonResponse({"tonnage": list(data.values())})


#  Fetch Registration photo


PHOTO_FOLDER_BASE = {
    65: r"\\190.90.10.12\agriphoto\65",
    66: r"\\190.90.10.12\agriphoto\66",
    67: r"\\190.90.10.12\agriphoto\67"
}

def get_registration_photo_base64(season_cd, registration_no):
    try:
        # पाथ तयार करताना रॉ स्ट्रिंग वापरा
        folder = fr"\\190.90.10.12\agriphoto\{int(season_cd)}"
        reg_no = f"{int(registration_no):06d}"  # 6 अंकी फॉरमॅट
        photo_path = os.path.join(folder, f"{season_cd}{reg_no}.jpg")
        
        #print(f"DEBUG: फोटो पाथ तपासत आहे: {photo_path}")
        
        if os.path.exists(photo_path):
            #print(f"DEBUG: फोटो आढळला, आकार: {os.path.getsize(photo_path)/1024:.2f} KB")
            
            with open(photo_path, "rb") as img_file:
                encoded = base64.b64encode(img_file.read()).decode('utf-8')
                return f"data:image/jpeg;base64,{encoded}"
        else:
           # print(f"DEBUG: फोटो सापडला नाही: {photo_path}")
            return None
            
    except Exception as e:
        print(f"DEBUG: फोटो प्रक्रिया त्रुटी: {str(e)}")
        return None



# Fetch Registration
def fetch_registration(farmer_code):
    try:
        registrations = CaneregVkrm.objects.filter(
            farmer_cd=farmer_code,
            season_cd__in=[65, 66, 67]
        ).order_by('-season_cd', '-lagan_date')  # or use reg_date if needed

        if not registrations.exists():
            return {"type": "error", "message": "❌ कोणतीही ऊस नोंदणी सापडली नाही (सिझन 65 ते 67)"}

        data = []
        for row in registrations:
            photo = get_registration_photo_base64(row.season_cd, row.registration_no)
            data.append({
                "season": row.details,
                "reg_no": row.registration_no,
                "lagan_date": row.lagan_date.strftime("%d-%m-%Y") if row.lagan_date else "",
                "survey_no": row.serveno,
                "area": f"{row.canearea:.2f}" if row.canearea is not None else "0.00",
                "cane_type": row.cane_type_name,
                "category": row.cane_category_name,
                "route": row.route_name,
                "harvest_date": row.exp_harv_date.strftime("%d-%m-%Y") if row.exp_harv_date else "",
                "expected": f"{row.exp_yeild:.2f}" if row.exp_yeild else "0.00",
                "actual": f"{row.actual_yeild:.2f}" if row.actual_yeild else "0.00",
                "season_cd": row.season_cd,
                "photo": photo
            })

        # Group by season
        grouped = {}
        for item in data:
            season = item["season"]
            grouped.setdefault(season, []).append(item)

        return {"type": "registrations", "data": dict(sorted(grouped.items(), reverse=True))}

    except Exception as e:
        print(f"⚠️ fetch_registration ORM error: {e}")
        return {"type": "error", "message": "⚠️ तांत्रिक अडचण"}



# New: Fetch Bill Details Function
def fetch_bill_details(farmer_code):
    try:
        logging.info(f"Fetching bill details for farmer_code: {farmer_code}")
        bills = CaneBillDetailsVkrm.objects.filter(farmer_cd=farmer_code).order_by('-bill_season', 'bill_cd')
        logging.info(f"Found {bills.count()} bill records")

        if not bills.exists():
            return {"type": "error", "message": f"❌ शेतकरी कोड {farmer_code} साठी ऊस बील माहिती सापडली नाही."}

        data = []
        for b in bills:
            data.append({
                "season": b.details,
                "bill_name": b.bill_cd,
                "start_date": b.start_from.strftime("%d-%m-%Y") if b.start_from else "",
                "end_date": b.end_to.strftime("%d-%m-%Y") if b.end_to else "",
                "tonnage": f"{b.total_tonnage:.2f}" if b.total_tonnage else "0.00",
                "irr_tonnage": f"{b.irri_tonnage_deduct:.2f}" if b.irri_tonnage_deduct else "0.00",
                "rate": f"{b.t_rate:.2f}" if b.t_rate else "0.00",
                "gross": f"{b.grossamt:.2f}" if b.grossamt else "0.00",
                "deduction": f"{b.tot_deduction:.2f}" if b.tot_deduction else "0.00",
                "net": f"{b.netamt:.2f}" if b.netamt else "0.00",
                "bank": b.bank_name or ""
            })
            logging.info(f"Bill Record: {data[-1]}")  # शेवटचा रेकॉर्ड लॉग करा

        return {"type": "bills", "data": data}

    except Exception as e:
        logging.error(f"Error in fetch_bill_details: {str(e)}")
        return {"type": "error", "message": "⚠️ बील माहिती आणताना त्रुटी आली."}


#fetch compost sale details
def get_all_compost_sales(farmer_code):
    try:
        sales = CompostSaleView.objects.filter(farmer_cd=farmer_code).order_by('-issue_year', '-issue_date')

        if not sales.exists():
            return {"type": "compost", "data": {}}

        grouped_data = {}

        for s in sales:
            year = s.issue_year_details or "अनिश्चित वर्ष"

            # ✅ सुरक्षित दिनांक फॉरमॅट
            try:
                formatted_date = s.issue_date.strftime("%d-%m-%Y") if isinstance(s.issue_date, datetime) else str(s.issue_date)
            except Exception:
                formatted_date = "⛔ उपलब्ध नाही"

            record = {
                "ISSUE_NO": s.issue_no,
                "ISSUE_DATE": formatted_date,
                "NET_WT": f"{s.net_wt:.2f}" if s.net_wt else "0.00",
                "TAX_AMT": f"{s.tax_amt:.2f}" if s.tax_amt else "0.00",
                "ISSUE_YEAR": s.issue_year,
                "ISSUE_YEAR_DETAILS": s.issue_year_details
            }

            grouped_data.setdefault(year, []).append(record)

        return {"type": "compost", "data": grouped_data}

    except Exception as e:
        print(f"⚠️ get_all_compost_sales ORM error: {e}")
        return {}



def logout_view(request):
    request.session.flush()
    messages.success(request, "✅ तुम्ही यशस्वीरित्या लॉगआउट झाला आहात.")
    return redirect('login')        



logging.basicConfig(filename='ask_view.log', level=logging.INFO)

@csrf_exempt
@require_POST
def ask_view(request):
    try:
        body = json.loads(request.body.decode('utf-8'))
        user_query = body.get("query", "").strip()

        logging.info(f"🧠 Query received: {user_query}")

        role = request.session.get("user_role", "farmer")
        code = (
            request.session.get("farmer_code") if role == "farmer" else
            request.session.get("employee_code") if role == "employee" else
            request.session.get("transporter_code")
        )

        if not user_query:
            return JsonResponse({"error": "कृपया प्रश्न टाका"}, status=400)
        if not code:
            return JsonResponse({"error": "कृपया पुन्हा लॉगिन करा"}, status=401)

        # Step 1: Intent detection
        intent = huggingface_intent_logic(user_query, role) or detect_intent(user_query, role)
        logging.info(f"🎯 Detected intent: {intent}")

        if "punching_info" in user_query.lower():
            intent = "punching_info"

        # Step 2: Intent handling logic
        def get_response_by_intent(intent, role, code):
            response_data = {}

            def safe_float(value):
                try:
                    return float(value)
                except (ValueError, TypeError):
                    return 0.0

            if role == "farmer":
# ...  ask_view / get_response_by_intent मधील farmer role ब्लॉकमध्ये ...

                if intent == "sugar":
                    #print("DEBUG: Entered sugar intent for farmer", code)

                    status = fetch_free_sugar_status(code)         # dict
                    hist_obj = fetch_sugar_lift_history(code)      # {"type":"sugar_lift_history","data":[...]} किंवा कधी array

                    # history ला नेहमी array बनवू
                    history = hist_obj.get("data", hist_obj) if isinstance(hist_obj, dict) else (hist_obj or [])

                    response_dict = {
                        "type": "sugar_status",
                        "status": status,
                        "history": history,   # ✅ आता थेट array
                    }
                    #print("DEBUG sugar response:", response_dict)
                    return response_dict

                elif intent == "sugar_lift_history":
                    return fetch_sugar_lift_history(code)



                
                
                elif intent == "tonnage":

                    qs = ViewCaneyardWeightVkrm.objects.filter(
                        farmer_cd=code
                    ).order_by("registration_no", "wtslip_date")

                    if not qs.exists():
                        return {"type": "error", "message": "❌ कोणतीही टनेज माहिती सापडली नाही."}

                    grouped = defaultdict(lambda: defaultdict(list))

                    for obj in qs:
                        if obj.farmer_cd != code:
                            continue

                        season_name = f"{obj.details} हंगाम" if obj.details else "अज्ञात हंगाम"
                        reg_key = (obj.farmer_cd, obj.registration_no)

                        grouped[season_name][reg_key].append({
                            "farmer_cd": obj.farmer_cd,
                            "date": obj.wtslip_date.strftime("%d-%m-%Y") if obj.wtslip_date else "",
                            "net_wt": float(obj.net_wt or 0),
                            "trip_no": obj.trip_no,
                            "vehicletype_cd": str(obj.vehicletype_cd or ""),
                            "vehicleno": obj.vehicleno,
                            "vehicle_type": obj.vehicle_type,
                            "harvester": obj.harvester_name,
                            "transporter": obj.transporter_name,
                        })

                    data = []
                    for season_name, reg_dict in grouped.items():
                        season_text = season_name.replace(" हंगाम", "")

                        for (farmer_cd_val, reg_no), trips in reg_dict.items():
                            reg = ViewCaneyardWeightVkrm.objects.filter(
                                farmer_cd=code,
                                registration_no=reg_no,
                                details=season_text
                            ).first()

                            if not reg:
                                continue

                            total_wt = sum(t["net_wt"] for t in trips)
                            total_trips = len(trips)

                            data.append({
                                "farmer_cd": farmer_cd_val,
                                "season_name": season_name,
                                "registration": reg_no,
                                "lagan_date": reg.lagan_date.strftime("%d-%m-%Y") if reg.lagan_date else "",
                                "plot": reg_no,
                                "serveno": reg.serveno,
                                "area": float(reg.canearea or 0),
                                "category": reg.cane_category_name,
                                "type": reg.cane_type_name,
                                "total": round(total_wt, 3),
                                "total_trips": total_trips,
                                "details": trips
                            })

                    if not data:
                        return {"type": "error", "message": "❌ टनेज माहिती उपलब्ध नाही."}

                    return {"type": "tonnage", "data": data}



                            
                elif intent == "bill":
                    return fetch_bill_details(code)
                elif intent == "registration":
                    return fetch_registration(code)
                

                elif intent == "compost":
                    return get_all_compost_sales(code)

            elif role == "employee":
                if intent == "leave_balance":
                    return fetch_leave_balance(code)

                elif intent == "leave_history":

                    leave_master_map = {
                        l.leave_cd: l.leave_name
                        for l in LeaveTypeMaster.objects.all()
                    }

                    leave_rows = LeaveTransaction.objects.filter(
                        employee_cd=code,
                        year_cd='70',
                        debit_leave__gt=0
                    ).order_by("-trans_no")

                    leave_list = []

                    approved = 0
                    pending = 0

                    for l in leave_rows:

                        label = leave_master_map.get(l.leave_cd, str(l.leave_cd))

                        if l.sanction == "Y":
                            approved += 1
                        else:
                            pending += 1

                        leave_list.append({
                            "trans_no": l.trans_no or "",
                            "leave_label": label,
                            "from": l.leave_from.strftime("%d-%m-%Y") if l.leave_from else "-",
                            "to": l.leave_to.strftime("%d-%m-%Y") if l.leave_to else "-",
                            "days": float(l.debit_leave or 0),
                            "sanctioned": "Y" if l.sanction == "Y" else "N",
                            "reason": l.reason or "-"
                        })

                    summary = {
                        "approved": approved,
                        "pending": pending,
                        "total": approved + pending
                    }

                    return {
                        "type": "leave_history",
                        "data": leave_list,
                        "summary": summary
                    }

                elif intent == "salary_slip":
                    logging.info(f"Fetching salary slip for employee_cd: {code}, year_cd: '70'")
                    paysheets = ViewEmployeeSalaryVkrm.objects.filter(
                        employee_cd=code,
                        year_cd='70'
                    ).order_by("p_month")

                    if not paysheets.exists():
                        logging.warning(f"No salary data found for employee_cd: {code}, year_cd: '70'")
                        return {"type": "error", "message": "❌ पगार माहिती उपलब्ध नाही."}

                    deduction_rows = PaysheetDetail.objects.filter(
                        employee_cd=code,
                        year_cd='70'
                    )
                    deductions_by_month = {}
                    for row in deduction_rows:
                        key = row.p_month
                        if key not in deductions_by_month:
                            deductions_by_month[key] = []
                        deduction_type = DeductionTypeMaster.objects.filter(dedtype_cd=row.dedtype_cd).first()
                        label = deduction_type.dedtype_dev if deduction_type else f"Deduction-{row.dedtype_cd}"
                        amount = safe_float(row.credit) + safe_float(row.adj_amt)
                        deductions_by_month[key].append({"label": label, "amount": amount})

                    salary_list = []
                    for r in paysheets:
                        month = r.p_month
                        deductions = deductions_by_month.get(month, [])
                        salary_list.append({
                            "month": month,
                            "basic": safe_float(r.basic_earn),
                            "da": safe_float(r.da_earn),
                            "hra": safe_float(r.fixallounce_earn),
                            "special": safe_float(r.specialpay_earn),
                            "deductions": deductions,
                            "net": safe_float(r.netpayment),
                            "total": safe_float(r.totalgainedpayment),
                            "pay_date": r.pay_date.strftime("%d-%m-%Y") if r.pay_date else "",
                            "bank": r.cheque_bank or "",
                            "voucher": f"{r.voucher_no or ''} / {r.voucher_year or ''}".strip(" /"),
                        })
                    logging.info(f"Salary data fetched: {len(salary_list)} records")
                    return {"type": "salary_slip", "data": salary_list}

                elif intent == "punching_info":
                    from calendar import monthrange
                    full_data = []

                    muster_data = TaMuster.objects.filter(
                        employee_cd=code,
                        year_cd='70'
                    ).order_by("month_cd")

                    for muster_record in muster_data:
                        month_cd = muster_record.month_cd
                        days_data = {}

                        for day in range(1, 32):
                            field = f"day{day:02d}"
                            value = getattr(muster_record, field, None)

                            if value and value.strip():
                                parts = value.strip().split()
                                in_time, out_time, status = "--", "--", "--"

                                for part in parts:
                                    part = part.strip()

                                    # ✅ Parse in-time (first 6 digit part with digits)
                                    if len(part) >= 6 and part[:6].isdigit():
                                        shift_code = part[:2]
                                        in_raw = part[2:6]
                                        in_time = f"{in_raw[:2]}:{in_raw[2:]}"
                                    
                                    # ✅ Check for status-only (like L, SL, CL etc.)
                                    elif part.upper() in ['L', 'SL', 'CL', 'PL', 'P*', 'W', 'H', 'A']:
                                        status = part.upper()

                                    # ✅ Check for out-time with status (like 1800P)
                                    elif len(part) >= 5 and part[:4].isdigit():
                                        out_raw = part[:4]
                                        out_time = f"{out_raw[:2]}:{out_raw[2:]}"
                                        status = part[4:].upper()  # last char like P, L etc.

                                days_data[day] = {
                                    "in_time": in_time,
                                    "out_time": out_time,
                                    "status": status
                                }


                        # 🔽 Punches list
                        punches = TaPunches.objects.filter(
                            employee_cd=code,
                            year_cd='70',
                            month_cd=month_cd
                        ).order_by("punch_date", "punch_time")

                        punches_list = []
                        for punch in punches:
                            punch_date = punch.punch_date.strftime("%d-%m-%Y") if punch.punch_date else "N/A"
                            punch_time = str(punch.punch_time) if punch.punch_time else "00:00"
                            if ':' not in punch_time:
                                try:
                                    hours = int(punch_time[:2])
                                    minutes = int(punch_time[2:4])
                                    punch_time = f"{hours:02d}:{minutes:02d}"
                                except:
                                    punch_time = "00:00"
                            remark = "LATE PUNCHING" if punch_time and int(punch_time.split(':')[0]) > 9 else punch.remark or "ON TIME"
                            punches_list.append({
                                "date": punch_date,
                                "time": punch_time,
                                "posted": punch.posted,
                                "remark": remark
                            })

                        # 🔽 Summary block
                        summary = {
                            "present": muster_record.present or 0,
                            "absent": muster_record.absent or 0,
                            "leave": (
                                (muster_record.casual_leave or 0) +
                                (muster_record.sick_leave or 0) +
                                (muster_record.privilege_leave or 0)
                            ),
                            "weekly_off": muster_record.weeklyoff or 0,
                            "holidays": muster_record.holidays or 0,
                            "late_count": muster_record.late_count or 0
                        }

                        full_data.append({
                            "month": month_cd,
                            "days": [{"day": k, **v} for k, v in days_data.items()],
                            "punches": punches_list,
                            "summary": summary
                        })

                    return {"type": "punching_info", "data": full_data}


                elif intent == "bonus_info":
                    return {"type": "bonus_info", "data": []}
                elif intent == "it_deduction":
                    return {"type": "it_deduction", "data": []}

            elif role == "transporter":
                return {
                    "type": "ai",
                    "message": "📦 वाहतुकीसंबंधित माहिती डॅशबोर्डवर पहा."
                }

            return response_data

        response_data = get_response_by_intent(intent, role, code)

        if not response_data:
            faq_answers = {
                "सेंद्रिय खत": "🌱 सेंद्रिय खत तयार करताना शेणखत, पालापाचोळा, आणि गांडूळ खत वापरता येतात.",
                "फवारणी": "🧴 कीटकनाशक फवारणी सकाळी किंवा संध्याकाळी करावी.",
                "मशागत": "🚜 मशागत पावसाळ्यापूर्वी किंवा पेरणीपूर्वी करावी.",
                "ऊस लागवड": "🌾 चांगले बीज, योग्य अंतर आणि वेळेवर पाणी देणे गरजेचे आहे.",
                "खत": "🧪 माती परीक्षणानुसार खताचे प्रमाण ठरवा.",
                "तण नियंत्रण": "🌿 योग्य वेळी तण नियंत्रण करणे आवश्यक आहे.",
                "पाणी": "💧 ठिबक/तुषार सिंचन वापरा. पाणी वाचवा.",
            }

            for keyword, reply in faq_answers.items():
                if keyword in user_query:
                    response_data = {"type": "ai", "message": reply}
                    break

        if not response_data:
            response_data = {"type": "ai", "message": "❓ प्रश्न समजला नाही. कृपया स्पष्टपणे विचारा."}

        return JsonResponse({"debug": "intent matched", "intent": intent, "response": response_data}, json_dumps_params={'ensure_ascii': False})

    except json.JSONDecodeError:
        return JsonResponse({"error": "अवैध विनंती फॉरमॅट"}, status=400)
    except Exception as e:
        logging.exception(f"❌ Internal Error in ask_view: {e}")
        return JsonResponse({"error": "⚠️ आंतरिक सर्व्हर त्रुटी"}, status=500)
     