# agent/auth_views.py
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken

# तुमच्या DB models import करा (नामे adjust करा)
from .models import Farmer, TransporterDetailView  # adjust as per your models

class TokenObtainCustomView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        """
        अपेक्षित JSON:
        {
          "mode": "farmer" | "transporter" | "harvester",
          "code": "<old_code or transporter_cd or harvester_cd>",
          "mobile": "<mobile_optional>",
          "vehicle_type": <vehicletype_cd optional>
        }
        """
        data = request.data
        mode = (data.get("mode") or "").lower()
        code = data.get("code")
        mobile = data.get("mobile")
        vehicle_type = data.get("vehicle_type")

        if not mode or not code:
            return Response({"detail": "mode आणि code आवश्यक आहेत"}, status=status.HTTP_400_BAD_REQUEST)

        # ===== Verify credentials against your existing tables =====
        user_obj = None
        extra_claims = {}

        try:
            if mode == "farmer":
                # तुम्ही वापरत असलेल्या तपासणीप्रमाणे adjust करा:
                farmer = Farmer.objects.get(old_code=code, mobile=mobile)
                # तयार करणे / काढणे Django User (token association साठी)
                username = f"farmer_{farmer.farmer_cd}"
                user_model = get_user_model()
                user_obj, created = user_model.objects.get_or_create(username=username, defaults={
                    "first_name": getattr(farmer, "fname_dev", "") or "",
                })
                if created:
                    user_obj.set_unusable_password()
                    user_obj.save()

                extra_claims["role"] = "farmer"
                extra_claims["farmer_cd"] = str(getattr(farmer, "farmer_cd", farmer.farmer_cd if hasattr(farmer,'farmer_cd') else code))

            elif mode in ("transporter", "harvester"):
                # Use the unified view that has both transporter & harvester columns
                if mode == "transporter":
                    trans = TransporterDetailView.objects.filter(transporter_cd=code).first()
                    if not trans:
                        return Response({"detail": "Transporter code invalid"}, status=status.HTTP_400_BAD_REQUEST)
                    # optional mobile check
                    if mobile and getattr(trans, "mobile", None) and str(getattr(trans, "mobile")) != str(mobile):
                        return Response({"detail": "Mobile mismatch"}, status=status.HTTP_400_BAD_REQUEST)

                    username = f"transporter_{code}"
                    user_model = get_user_model()
                    user_obj, created = user_model.objects.get_or_create(username=username, defaults={
                        "first_name": getattr(trans, "transporter_name", "") or "",
                    })
                    if created:
                        user_obj.set_unusable_password()
                        user_obj.save()

                    extra_claims["role"] = "transporter"
                    extra_claims["transporter_cd"] = str(code)
                    extra_claims["vehicle_type"] = getattr(trans, "vehicle_type", "")

                else:  # harvester
                    harv = TransporterDetailView.objects.filter(harvester_cd=code).first()
                    if not harv:
                        return Response({"detail": "Harvester code invalid"}, status=status.HTTP_400_BAD_REQUEST)

                    if mobile and getattr(harv, "mobile", None) and str(getattr(harv, "mobile")) != str(mobile):
                        return Response({"detail": "Mobile mismatch"}, status=status.HTTP_400_BAD_REQUEST)

                    username = f"harvester_{code}"
                    user_model = get_user_model()
                    user_obj, created = user_model.objects.get_or_create(username=username, defaults={
                        "first_name": getattr(harv, "harvester_name", "") or "",
                    })
                    if created:
                        user_obj.set_unusable_password()
                        user_obj.save()

                    extra_claims["role"] = "harvester"
                    extra_claims["harvester_cd"] = str(code)
                    extra_claims["vehicle_type"] = getattr(harv, "vehicle_type", "")

            else:
                return Response({"detail": "Unsupported mode"}, status=status.HTTP_400_BAD_REQUEST)

        except Farmer.DoesNotExist:
            return Response({"detail": "Farmer not found"}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"detail": "Authentication error", "error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        # ===== generate tokens for this Django User object =====
        refresh = RefreshToken.for_user(user_obj)
        access = refresh.access_token

        # add custom claims to access token
        for k, v in extra_claims.items():
            access[k] = v

        response_data = {
            "refresh": str(refresh),
            "access": str(access),
            "user": {
                "username": user_obj.username,
                "first_name": user_obj.first_name,
            },
            "claims": extra_claims,
        }
        return Response(response_data, status=status.HTTP_200_OK)
