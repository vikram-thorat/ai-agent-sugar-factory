from django.http import JsonResponse
from agent.models import Farmer
from agent.models import CaneregVkrm
from django.core.serializers import serialize
from agent.models import CaneyardWeight, CaneregVkrm, CaneBillDetailsVkrm, CompostSaleView, MemFreeSugarViewVkrm, Village,MemFreeSugarViewVkrm,ViewCaneyardWeightVkrm,GlobFinancialYear,ViewPumpsaleVkrm
from django.db.models import Sum, Count
import datetime
from agent.models import CounterIssue
from agent.models import Farmer
import logging
logger = logging.getLogger('django')
from django.contrib.auth.models import User
from django.db.models import Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Notice
from django.utils import timezone
from .models import DeviceToken
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
import json
from django.db.models import Q
from .models import ViewHtBillDedVkrm

# तुमचे models इथे import करा (adjust करा जर path वेगळा असेल तर)
from .models import TransporterDetailView  # तुमच्याकडे आधीपासून defined आहे
# Farmer model पण import करा (जर agent/models.py मध्ये असेल तर)
from .models import Farmer  
from .models import ViewPumpsaleVkrm, ViewNumTakingVkrm, GlobSeason, ViewHtBillingVkrm
from rest_framework.decorators import api_view




# old_code वापरून farmer_cd मिळवला
def api_get_farmer_cd(request):
    old_code = request.GET.get('old_code')
    logger.warning(f"Received old_code: {old_code}")
    if not old_code:
        return JsonResponse({"error": "old_code parameter आवश्यक आहे"}, status=400)
    try:
        farmer = Farmer.objects.get(old_code=old_code)
        return JsonResponse({"farmer_cd": farmer.farmenr_cd})
    except Farmer.DoesNotExist:
        return JsonResponse({"error": "अवैध old_code"}, status=404) 





def api_farmer_detail(request):
    old_code = request.GET.get('old_code')
    mobile = request.GET.get('mobile')

    if not old_code or not mobile:
        return JsonResponse({"error": "old_code आणि mobile parameters आवश्यक आहेत"}, status=400)
    try:
        farmer = Farmer.objects.get(old_code=old_code, mobile=mobile)

        # गावचे नाव
        village_name = ""
        try:
            village = Village.objects.get(village_cd=farmer.village_cd)
            village_name = village.village_dev
        except Village.DoesNotExist:
            village_name = "अज्ञात गाव"

        # शेअर्सची माहिती MemFreeSugarViewVkrm मधून
        share_reg = ""
        total_shares = 0
        share_paid = 0
        bmr_date = ""

        try:
            share_info = MemFreeSugarViewVkrm.objects.get(farmer_cd=farmer.farmer_cd)
            share_reg = share_info.share_reg_no
            total_shares = share_info.total_shares or 0
            share_paid = share_info.shareamountpaid or 0

            # टाईप-सुरक्षित date parsing
            raw_bmr_date = share_info.bmr_date
            if isinstance(raw_bmr_date, (datetime.date, datetime.datetime)):
                bmr_date = raw_bmr_date.strftime('%d/%m/%Y')
            elif isinstance(raw_bmr_date, str):
                bmr_date = raw_bmr_date
            else:
                bmr_date = ""

        except MemFreeSugarViewVkrm.DoesNotExist:
            share_reg = ""
            total_shares = 0
            share_paid = 0
            bmr_date = ""

        # 📸 Photo URL तयार करणे
        base_url = "http://190.90.10.7/Report/MEMBER_PHOTO"
        photo_url = f"{base_url}/{farmer.farmer_cd}.jpg"

        data = {
            "full_name": f"{farmer.fname_dev} {farmer.mname_dev or ''} {farmer.lname_dev or ''}".strip(),
            "old_code": farmer.old_code,
            "farmer_code": farmer.farmer_cd,
            "village": village_name,
            "share_reg_no": share_reg,
            "share_count": total_shares,
            "share_amount": share_paid,
            "meeting_date": bmr_date,
            "mobile": farmer.mobile,
            "aadhaar": farmer.aadhar_no,
            "photo_url": photo_url   # ✅ नवं field add
        }
        
        return JsonResponse(data)
    except Farmer.DoesNotExist:
        return JsonResponse({"error": "मोबाईल नंबर चुकीचा आहे किंवा शेतकरी आढळला नाही."}, status=404)


    
def api_cane_registration(request):
    farmer_code = request.GET.get('farmer_code')
    if not farmer_code or farmer_code.lower() == "null":
        return JsonResponse({"error": "farmer_code parameter आवश्यक आहे"}, status=400)

    try:
        registrations = CaneregVkrm.objects.filter(farmer_cd=farmer_code).order_by('-season_cd')
        if not registrations.exists():
            return JsonResponse({"error": "नोंदणी सापडली नाही."}, status=404)

        data = []
        for r in registrations:
            data.append({
                "registration_no": r.registration_no,
                "season_cd": r.season_cd,
                "details": r.details,
                "lagan_date": r.lagan_date.strftime("%d-%m-%Y") if r.lagan_date else "",
                "serveno": r.serveno,
                "cane_area": str(r.canearea) if r.canearea is not None else "0.00",
                "cane_type": r.cane_type_name,
                "cane_category": r.cane_category_name,
                "route": r.route_name,
                "exp_harvest_date": r.exp_harv_date.strftime("%d-%m-%Y") if r.exp_harv_date else "",
                "expected_yield": str(r.exp_yeild) if r.exp_yeild is not None else "0.00",
                "actual_yield": str(r.actual_yeild) if r.actual_yeild is not None else "0.00",
            })

        return JsonResponse({"registrations": data})

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
    


# Cane Tonnage API
def api_cane_tonnage(request):
    farmer_code = request.GET.get('farmer_code')
    if not farmer_code:
        return JsonResponse({"error": "farmer_code parameter आवश्यक आहे"}, status=400)
    try:
        qs = (CaneyardWeight.objects
                .filter(farmer_cd=farmer_code)
                .values('registration_no')
                .annotate(
                    total_net_weight=Sum('net_wt'),
                    trip_count=Count('trip_no')
                ))

        if not qs:
            return JsonResponse({"error": "कोणतीही टनेज माहिती सापडली नाही."}, status=404)

        reg_map = {reg.registration_no: reg for reg in CaneregVkrm.objects.filter(farmer_cd=farmer_code)}

        data = []
        for row in qs:
            reg_no = row['registration_no']
            reg = reg_map.get(reg_no)
            if not reg:
                continue
            data.append({
                "season_cd": reg.details,
                "registration_no": reg_no,
                "serveno": reg.serveno,
                "total_net_weight": row['total_net_weight'],
                "trip_count": row['trip_count']
            })

        return JsonResponse({"cane_tonnage": data})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
    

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
                "season": reg.details,
                "plot": reg_no,
                "reg_no": reg_no,
                "total_tonnage": 0,
                "trip_count": 0,
                "trips": []
            }
        data[reg_no]["total_tonnage"] += reg.net_wt
        data[reg_no]["trip_count"] += 1 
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




# Cane Bill Details API
def api_cane_bill_details(request):
    farmer_code = request.GET.get('farmer_code')
    if not farmer_code:
        return JsonResponse({"error": "farmer_code parameter आवश्यक आहे"}, status=400)
    try:
        bills = CaneBillDetailsVkrm.objects.filter(farmer_cd=farmer_code).order_by('-bill_season', 'bill_cd')

        
        if not bills.exists():
            return JsonResponse({"error": "ऊस बील माहिती सापडली नाही."}, status=404)

        data = []
        for b in bills:
            data.append({
                "bill_cd": b.bill_cd,
                "season_cd": b.bill_season,
                "details": b.details,
                "start_from": b.start_from.strftime("%d-%m-%Y") if b.start_from else "",
                "end_to": b.end_to.strftime("%d-%m-%Y") if b.end_to else "",
                "total_tonnage": b.total_tonnage,
                "irrigation_tonnage_deduct": b.irri_tonnage_deduct,
                "rate": b.t_rate,
                "gross_amount": b.grossamt,
                "total_deduction": b.tot_deduction,
                "net_amount": b.netamt,
                "bank_name": b.bank_name or ""
            })

        return JsonResponse({"cane_bills": data})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


# Compost Details API
def api_compost_sale_details(request):
    farmer_code = request.GET.get('farmer_code')
    if not farmer_code:
        return JsonResponse({"error": "farmer_code parameter आवश्यक आहे"}, status=400)
    try:
        sales = CompostSaleView.objects.filter(farmer_cd=farmer_code).order_by('-issue_year', '-issue_date')
        if not sales.exists():
            return JsonResponse({"compost_sales": []})

        data = []
        for s in sales:
            # 🟢 सुरक्षित date handling
            issue_date = None
            if s.issue_date:
                try:
                    # जर datetime असेल तर format करा
                    if isinstance(s.issue_date, datetime):
                        issue_date = s.issue_date.strftime("%d/%m/%Y")
                    else:
                        # जर आधीच string असेल तर direct वापरा
                        issue_date = str(s.issue_date)
                except Exception:
                    issue_date = str(s.issue_date)
            else:
                issue_date = "माहिती उपलब्ध नाही"

            data.append({
                "issue_no": s.issue_no,
                "issue_date": issue_date,
                "net_weight": float(s.net_wt) if s.net_wt else 0,
                "tax_amount": float(s.tax_amt) if s.tax_amt else 0,
                "issue_year": s.issue_year,
                "issue_year_details": s.issue_year_details
            })

        return JsonResponse({"compost_sales": data})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)



# Free Sugar Status API
def api_free_sugar_status(request):
    farmer_code = request.GET.get('farmer_code')
    if not farmer_code:
        return JsonResponse({"error": "farmer_code parameter आवश्यक आहे"}, status=400)
    try:
        row = MemFreeSugarViewVkrm.objects.filter(farmer_cd=farmer_code).first()
        if not row:
            return JsonResponse({"eligible": False, "reason": "माहिती मिळाली नाही."})

        reasons = []
        if (row.threeyearcane or 0) <= 0:
            reasons.append("तिन्ही वर्षांत उस पुरवठा नाही.")
        if row.canediversion == 'Y':
            reasons.append("शेतीची विल्हेवाट दुसरीकडे केली आहे.")
        if (row.shareamount or 0) - (row.shareamountpaid or 0) > 0:
            reasons.append("शेअर्स बाकी आहे.")
        if row.account_status == 'Y' and row.closing_reason:
            reasons.append(row.closing_reason)

        if reasons:
            return JsonResponse({"eligible": False, "reason": " • ".join(reasons)})

        data = {
            "eligible": True,
            "allotted_sugar": row.allottedsugar,
            "lifted_sugar": row.liftedsugar,
            "balance_sugar": row.balancesugar
        }
        return JsonResponse(data)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

def api_sugar_lift_history(request):
    farmer_code = request.GET.get('farmer_code')
    if not farmer_code:
        return JsonResponse({"type": "error", "message": "📜 साखर उचल इतिहास सापडला नाही."})

    try:
        records = (CounterIssue.objects
                   .filter(cust_cd=farmer_code)
                   .select_related(None)
                   .order_by('-issue_date'))

        if not records.exists():
            return JsonResponse({"type": "error", "message": "📜 साखर उचल इतिहास सापडला नाही."})

        grouped = {}
        for row in records:
            year_cd = row.year_cd
            year_obj = GlobFinancialYear.objects.filter(year_cd=year_cd).first()
            year_name = year_obj.details if year_obj else str(year_cd)

            if year_name not in grouped:
                grouped[year_name] = []

            grouped[year_name].append({
                "date": row.issue_date.strftime("%d-%m-%Y") if row.issue_date else "",
                "qty": f"{float(row.issue_qty):.2f} किलो" if row.issue_qty else "0.00 किलो",
                "to": row.issue_to,
                "relation": row.relation,
            })

        # Convert to list for frontend
        result = [{"year": y, "records": recs} for y, recs in grouped.items()]

        return JsonResponse({"type": "sugar_lift_history", "data": result})

    except Exception as e:
        return JsonResponse({"type": "error", "message": str(e)})
    

# ---------------farmer app version ----------------    
def api_app_version(request):
    return JsonResponse({
        "version": "1.0.3",
        "last_update": "2025-09-01",
        "message": "Stable release"
    })

# ----------------HT app version ----------------
@api_view(['GET'])
@permission_classes([AllowAny])
def ht_app_version(request):
    return Response({"latest": "1.0.3"})   # future मध्ये update कर

# ---------------- Helper ----------------
def _get_or_create_user_for(prefix: str, unique_id: str):
    username = f"{prefix}_{unique_id}"
    user, created = User.objects.get_or_create(username=username)
    if created:
        user.set_unusable_password()
        user.save()
    return user



def api_notices(request):
    # फक्त active आणि valid असलेले notice
    notices = Notice.objects.filter(is_active=True).order_by("-priority", "sequence", "-created_at")

    data = []
    for n in notices:
        if n.valid_until and timezone.now() > n.valid_until:
            continue  # expired skip
        data.append({
            "id": n.id,
            "title": n.title,
            "short_text": n.short_text,
            "description": n.description,
            "priority": n.priority,
            "sequence": n.sequence,
            "image": request.build_absolute_uri(n.image.url) if n.image else None,
            "created_at": n.created_at.strftime("%d-%m-%Y"),
            "valid_until": n.valid_until.strftime("%d-%m-%Y") if n.valid_until else None,
        })

    return JsonResponse({"notices": data})


# ---------------- Farmer Login ----------------
@api_view(['POST'])
@permission_classes([AllowAny])
def token_login_farmer(request):
    old_code = request.data.get("old_code")
    mobile = request.data.get("mobile")

    if not old_code or not mobile:
        return Response({"error": "old_code आणि mobile आवश्यक आहेत"}, status=400)

    try:
        farmer = Farmer.objects.get(old_code=old_code, mobile=mobile)
    except Farmer.DoesNotExist:
        return Response({"error": "अवैध शेतकरी कोड किंवा मोबाईल"}, status=401)

    # 🔑 JWT user तयार
    user = _get_or_create_user_for("farmer", farmer.farmer_cd)
    refresh = RefreshToken.for_user(user)
    access = refresh.access_token
    access["role"] = "farmer"
    access["farmer_cd"] = str(farmer.farmer_cd)

    # 🔑 Village name fetch
    village_name = ""
    try:
        village = Village.objects.get(village_cd=farmer.village_cd)
        village_name = village.village_dev
    except Village.DoesNotExist:
        village_name = ""

    # 🔑 शेअर माहिती fetch
    share_reg, total_shares, share_paid, bmr_date = "", 0, 0, ""
    try:
        share_info = MemFreeSugarViewVkrm.objects.get(farmer_cd=farmer.farmer_cd)
        share_reg = share_info.share_reg_no
        total_shares = share_info.total_shares or 0
        share_paid = share_info.shareamountpaid or 0

        raw_bmr_date = share_info.bmr_date
        if isinstance(raw_bmr_date, (datetime.date, datetime.datetime)):
            bmr_date = raw_bmr_date.strftime('%d/%m/%Y')
        elif isinstance(raw_bmr_date, str):
            bmr_date = raw_bmr_date  # string थेट ठेव
        else:
            bmr_date = ""
    except MemFreeSugarViewVkrm.DoesNotExist:
        pass


    # 📸 Photo URL
    base_url = "http://190.90.10.7/Report/MEMBER_PHOTO"
    photo_url = f"{base_url}/{farmer.farmer_cd}.jpg"

    return Response({
        "refresh": str(refresh),
        "access": str(access),
        "farmer_cd": farmer.farmer_cd,
        "full_name": f"{farmer.fname_dev or ''} {farmer.mname_dev or ''} {farmer.lname_dev or ''}".strip(),
        "old_code": farmer.old_code,
        "farmer_code": farmer.farmer_cd,
        "village": village_name,
        "share_reg_no": share_reg,
        "share_count": total_shares,
        "share_amount": share_paid,
        "meeting_date": bmr_date,
        "mobile": farmer.mobile,
        "aadhaar": farmer.aadhar_no,
        "photo_url": photo_url,
    })



# ---------------- H&T Login ----------------
@api_view(['POST'])
@permission_classes([AllowAny])
def token_login_ht(request):
    """
    Transporter / Harvester Universal Login
    Handles vehicle types 1–6 correctly.
    """
    vehicle_type = request.data.get("vehicle_type")
    code = request.data.get("code")
    mobile = request.data.get("mobile")

    if not vehicle_type or not code:
        return Response({"error": "vehicle_type आणि code आवश्यक आहेत"}, status=400)

    try:
        vtype = int(vehicle_type)
    except ValueError:
        return Response({"error": "vehicle_type चुकीचा आहे"}, status=400)

    # find contractor from view
    query = Q(transporter_cd=code) | Q(vehicle_no=code) | Q(harvester_cd=code)
    if mobile:
        query &= Q(mobile=mobile)

    obj = TransporterDetailView.objects.filter(query).first()
    if not obj:
        return Response({"error": "Transporter / Harvester सापडला नाही"}, status=404)

    # 🔹 वाहन प्रकारावरून role निश्चित करा
    if vtype in [4, 5]:  # Dumping, Bailgadi, Angad
        role = "harvester"
        entity_id = obj.harvester_cd or obj.transporter_cd
        entity_name = obj.harvester_name or obj.transporter_name
    elif vtype in [1, 2, 3, 6]:  # 4-wheeler, Truck, Harvester Car
        role = "transporter"
        entity_id = obj.transporter_cd or obj.harvester_cd
        entity_name = obj.transporter_name or obj.harvester_name
    else:
        role = "unknown"
        entity_id = obj.transporter_cd or obj.harvester_cd
        entity_name = obj.transporter_name or obj.harvester_name

    # 🔑 Create JWT user
    user = _get_or_create_user_for(role, entity_id)
    refresh = RefreshToken.for_user(user)
    access = refresh.access_token
    access["role"] = role
    access["entity_id"] = str(entity_id)
    access["vehicle_type"] = str(vtype)

    return Response({
        "refresh": str(refresh),
        "access": str(access),
        "role": role,
        "entity_id": entity_id,                # ✅ आता नेहमी येईल
        "entity_name": entity_name or "",
        "vehicle_no": obj.vehicle_no or "",
        "vehicle_type": obj.vehicle_type or "",
        "village": obj.village_name or "",
        "mobile": obj.mobile or "",
        "group_type": obj.group_type or "",
        "is_advance": obj.is_advance or "N",   # ✅ advance info
        "rfid_tralor1": obj.rfid_tralor1 or "",
        "rfid_tralor2": obj.rfid_tralor2 or "",
        "issue_date": obj.issue_date or "", 

    })


@api_view(['GET'])
@permission_classes([AllowAny])
def ht_tonnage(request):
    entity_id = request.GET.get("entity_id")
    from_date = request.GET.get("from_date")
    to_date = request.GET.get("to_date")
    role = request.GET.get("role")
    vehicle_type = request.GET.get("vehicle_type")

    if not entity_id:
        return Response({"error": "entity_id आवश्यक आहे"}, status=400)

    qs = ViewCaneyardWeightVkrm.objects.all()

    vtype = int(vehicle_type) if vehicle_type and vehicle_type.isdigit() else None

    if vtype in [1, 2, 3, 6]:
        qs = qs.filter(transporter_cd=entity_id)
    elif vtype in [4, 5]:
        qs = qs.filter(harvester_cd=entity_id)
    else:
        if role == "harvester":
            qs = qs.filter(harvester_cd=entity_id)
        else:
            qs = qs.filter(transporter_cd=entity_id)

    if from_date and to_date:
        qs = qs.filter(wtslip_date__range=[from_date, to_date])

    qs = qs.order_by("wtslip_date")

    # ------------------------
    # GROUP BY DATE
    # ------------------------
    grouped = {}

    for r in qs:
        d = r.wtslip_date.strftime("%d-%m-%Y")

        if d not in grouped:
            grouped[d] = []

        grouped[d].append({
            "trip_no": r.trip_no,
            "fieldslip_no": r.fieldslip_no,
            "slip_no": r.wtslip_no,
            "farmer_code": r.old_code,
            "farmer_name": r.farmer_name,
            "village": r.source_village_name,
            "route": r.route_name,
            "tonnage": float(r.net_wt),
        })

    total_slips = qs.count()
    total_weight = sum([float(r.net_wt) for r in qs])

    return Response({
        "groups": grouped,
        "total_slips": total_slips,
        "total_weight": total_weight,
    })



@api_view(['GET'])
@permission_classes([AllowAny])
def ht_diesel_summary(request):
    """
    Diesel Sale Summary (Pump Issue) - प्रत्येक issue_no साठी एक ओळ
    कोणताही issue skip न होता.
    Example:
    /api/ht_diesel_summary/?entity_id=1746&from_date=2025-04-01&to_date=2025-11-30
    """
    entity_id = request.GET.get("entity_id")
    from_date = request.GET.get("from_date")
    to_date = request.GET.get("to_date")

    if not entity_id:
        return Response({"error": "entity_id आवश्यक आहे"}, status=400)

    # ✅ Filter base queryset
    qs = ViewPumpsaleVkrm.objects.filter(
        year_cd=70,
        vehicletype_cd__in=[1, 2, 3, 4, 5, 6]
    ).filter(
        Q(transporter_cd=entity_id) |
        Q(sub_transporter_cd=entity_id)
    )

    if from_date and to_date:
        qs = qs.filter(issue_date__range=[from_date, to_date])

    qs = qs.order_by("issue_date", "issue_no", "sr_no")

    # ✅ Group by issue_no
    grouped = {}
    for r in qs:
        key = int(r.issue_no)
        if key not in grouped:
            grouped[key] = {
                "issue_no": r.issue_no,
                "issue_date": r.issue_date.strftime("%d-%m-%Y") if r.issue_date else "",
                "transporter_name": r.transporter_name or "",
                "vehicle_no": r.vehicle_no or "",
                "vehicletype_name": r.vehicletype_name or "",
                "total_qty": 0.0,
                "total_amount": 0.0,
                "item_name": r.item_dev or "",
                "cash_credit": r.cash_credit or "",
                "remark": r.remark or "",
            }

        # Sum logic - ensure 0 or null handled safely
        grouped[key]["total_qty"] += float(r.qty or 0)
        grouped[key]["total_amount"] += float(r.amt or 0)

    # ✅ Convert grouped data to list
    records = list(grouped.values())

    # ✅ Sort by issue_date descending
    records.sort(key=lambda x: x["issue_date"], reverse=True)

    # ✅ Totals
    total_qty = sum(item["total_qty"] for item in records)
    total_amount = sum(item["total_amount"] for item in records)

    return Response({
        "records": records,
        "total_litres": total_qty,
        "total_amount": total_amount,
        "count": len(records)
    })


# ---------------- Number Taking API ----------------
@api_view(['GET'])
@permission_classes([AllowAny])
def ht_number_taking(request):

    entity_id = request.GET.get("entity_id")
    from_date = request.GET.get("from_date")
    to_date = request.GET.get("to_date")

    if not entity_id:
        return Response({"error": "entity_id आवश्यक आहे"}, status=400)

    qs = ViewNumTakingVkrm.objects.filter(transporter_cd=int(entity_id))

    # 🔥 REAL DATE FILTER (use timestamp column)
    if from_date and to_date:
        qs = qs.extra(
            where=[
                "nmtk_date >= TO_DATE(%s,'YYYY-MM-DD') "
                "AND nmtk_date <  TO_DATE(%s,'YYYY-MM-DD') + 1"
            ],
            params=[from_date, to_date]
        )

    qs = qs.order_by('-nmtk_date', '-nmtk_shift', 'trip_no')

    data = []
    for r in qs:
        data.append({

            # 🔥 SEND actual timestamp here
            "nmtk_date": r.nmtk_date,   # ← date + time

            # Optional UI date
            "nmtk_date_str": r.nmtk_date_str,

            "shift_name": r.shift_name,
            "nmtkno": r.nmtkno,
            "vehicle_no": r.vehicle_no,
            "vehicle_type": r.vehicle_type,
            "daysrno": r.daysrno,

            "trip_no": r.trip_no,
            "trip_date_str": r.trip_date_str,
            "fieldslip_no": r.fieldslip_no,
            "old_code": r.old_code,
            "farmer_name": r.farmer_name,
            "source_village_name": r.source_village_name,
            "registration_no": r.registration_no,

            "wtslip_no": r.wtslip_no,
            "wtslip_date": r.wtslip_date_str,
            "gross_wt": r.gross_wt,
            "tare_wt": r.tare_wt,
            "net_wt": r.net_wt,
            "wb_status": r.wb_status,
        })

    return Response({"records": data, "count": len(data)})




@api_view(['GET'])
@permission_classes([AllowAny])
def get_seasons(request):     # finance year
    qs = GlobFinancialYear.objects.all().order_by('-year_cd')[:2]  # ⬅️ फक्त 2 नवीन हंगाम
    data = [{"year_cd": r.year_cd, "details": r.details} for r in qs]
    return Response({"seasons": data})


@api_view(['GET'])
@permission_classes([AllowAny])
def get_current_season_dates(request):

    season = GlobSeason.objects.filter(cur_season='Y').first()

    if not season:
        return Response({"error": "No active season"}, status=404)

    start_date = season.season_start.strftime('%Y-%m-%d')
    today = datetime.date.today().strftime('%Y-%m-%d')

    return Response({
        "season": season.details,
        "start_date": start_date,
        "today": today
    })




# ---------------- Logout (Blacklist) ----------------
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def api_logout_blacklist(request):
    """
    POST JSON: { "refresh": "<refresh_token>" }
    """
    try:
        refresh_token = request.data.get("refresh")
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({"detail": "Logout successful"}, status=status.HTTP_205_RESET_CONTENT)
    except Exception:
        return Response({"error": "Invalid refresh token"}, status=400)
    
    
@api_view(["POST"])
@permission_classes([AllowAny])
def register_device_token(request):
    """
    शेतकऱ्याचा FCM device token save करा
    """
    farmer_cd = request.data.get("farmer_cd")
    token = request.data.get("token")
    platform = request.data.get("platform", "android")

    if not farmer_cd or not token:
        return Response({"error": "farmer_cd आणि token आवश्यक आहेत"}, status=400)

    obj, created = DeviceToken.objects.update_or_create(
        farmer_cd=farmer_cd,
        token=token,
        defaults={"platform": platform, "active": True},
    )

    return Response({"ok": True, "created": created})


# ---------------- HT BILLING API ----------------
@api_view(["GET"])
@permission_classes([AllowAny])
def api_ht_billing(request):
    entity_id = request.GET.get("entity_id")      # login cont_cd
    cont_entity = request.GET.get("cont_entity")  # 5 / 7

    if not entity_id or not cont_entity:
        return Response({
            "type": "error",
            "message": "entity_id आणि cont_entity (5/7) आवश्यक आहे"
        })

    # -------------------------------
    # 🚛 TRANSPORTER LOGIN
    # -------------------------------
    if cont_entity == "5":
        qs = ViewHtBillDedVkrm.objects.filter(
            cont_entity=5,
            cont_cd=entity_id
        )

    # -------------------------------
    # 🪓 HARVESTER LOGIN (MAPPED)
    # -------------------------------
    else:
        # transporter → mapped harvester
        from .models import TransporterDetailView

        tr = TransporterDetailView.objects.filter(
            transporter_cd=entity_id
        ).first()

        if not tr or not tr.harvester_cd:
            return Response({
                "type": "ht_billing",
                "count": 0,
                "data": []
            })

        qs = ViewHtBillDedVkrm.objects.filter(
            cont_entity=7,
            harvester_cd=tr.harvester_cd
        )

    qs = qs.order_by("season_cd", "bill_no", "dedtype_sort")

    bills = {}

    for r in qs:
        key = r.bill_no

        if key not in bills:
            bills[key] = {
                "season": r.season_cd,
                "bill_no": r.bill_no,
                "bill_cd": r.bill_cd,
                "bill_name": r.billnm_dev,
                "bank": r.branch_name,

                "start": r.start_from.strftime("%d-%m-%Y") if r.start_from else "",
                "end": r.end_to.strftime("%d-%m-%Y") if r.end_to else "",

                "tonnage": r.tonnage or 0,
                "gross": r.gross_amt or 0,
                "sec_dep": r.sec_deposit or 0,
                "net": r.net_pay or 0,

                "harvester": {
                    "code": r.harvester_cd,
                    "name": r.harvester_name,
                },
                "transporter": {
                    "code": r.transporter_cd,
                    "name": r.transporter_name,
                },

                "deductions": [],
            }

        if r.dedtype_cd:
            bills[key]["deductions"].append({
                "name": r.dedtype_name,
                "amount": r.credit_amount or 0,
            })

    return Response({
        "type": "ht_billing",
        "count": len(bills),
        "data": list(bills.values())
    })


