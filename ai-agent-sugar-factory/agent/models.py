# agent/models.py
from django.db import models
from django.utils import timezone
from datetime import timedelta


class Farmer(models.Model):
    farmer_cd = models.IntegerField(primary_key=True, db_column='FARMER_CD')
    old_code = models.CharField(max_length=20, db_column='OLD_CODE')
    fname_dev = models.CharField(max_length=50, db_column='FNAME_DEV')
    mname_dev = models.CharField(max_length=50, db_column='MNAME_DEV', blank=True, null=True)
    lname_dev = models.CharField(max_length=50, db_column='LNAME_DEV', blank=True, null=True)
    village_cd = models.IntegerField(db_column='VILLAGE_CD', blank=True, null=True)
    mobile = models.CharField(max_length=10, db_column='MOBILE')
    aadhar_no = models.CharField(max_length=12, db_column='AADHAR_NO') 


    class Meta:
        db_table = 'NSP"."GLOB_FARMER'
        managed = False


class Village(models.Model):
    village_cd = models.IntegerField(primary_key=True, db_column='VILLAGE_CD')
    village_dev = models.CharField(max_length=100, db_column='VILLAGE_DEV')

    class Meta:
        db_table = 'NSP"."GLOB_VILLAGE'
        managed = False


class MemFreeSugarViewVkrm(models.Model):
    farmer_cd = models.IntegerField(primary_key=True, db_column='FARMER_CD')
    share_reg_no = models.CharField(max_length=50, db_column='SHARE_REG_NO', blank=True, null=True)
    total_shares = models.FloatField(db_column='TOTAL_SHARES', blank=True, null=True)
    shareamountpaid = models.FloatField(db_column='SHAREAMOUNTPAID', blank=True, null=True)
    bmr_date = models.DateField(db_column='BMR_DATE', blank=True, null=True)
    account_status = models.CharField(max_length=1, db_column='ACCOUNT_STATUS', blank=True, null=True)
    closing_reason = models.CharField(max_length=255, db_column='CLOSING_REASON', blank=True, null=True)

    class Meta:
        db_table = 'NSP"."MEM_FREE_SUGAR_VIEW_VKRM'
        managed = False



class TransporterView(models.Model):
    transporter_cd = models.CharField(max_length=20, db_column='TRANSPORTER_CD', primary_key=True)
    transporter_name = models.CharField(max_length=100, db_column='TRANSPORTER_NAME')
    mobile = models.CharField(max_length=20, db_column='MOBILE', blank=True, null=True)

    class Meta:
        db_table = 'NSP"."VIEW_TRANS_N_HARV_VKRM'
        managed = False


# app/models.py
from django.db import models

class TransporterDetailView(models.Model):
    transporter_cd = models.CharField(max_length=20, primary_key=True, db_column='TRANSPORTER_CD')
    transporter_name = models.CharField(max_length=100, db_column='TRANSPORTER_NAME', null=True, blank=True)
    village_cd = models.IntegerField(db_column='VILLAGE_CD', null=True, blank=True)
    village_name = models.CharField(max_length=100, db_column='VILLAGE_NAME', null=True, blank=True)
    grouptype_cd = models.IntegerField(db_column='GROUPTYPE_CD', null=True, blank=True)
    group_type = models.CharField(max_length=100, db_column='GROUP_TYPE', null=True, blank=True)
    vehicletype_cd = models.IntegerField(db_column='VEHICLETYPE_CD', null=True, blank=True)
    vehicle_type = models.CharField(max_length=50, db_column='VEHICLE_TYPE', null=True, blank=True)
    vehicle_no = models.CharField(max_length=50, db_column='VEHICLE_NO', null=True, blank=True)
    tralor_1 = models.CharField(max_length=50, db_column='TRALOR_1', null=True, blank=True)
    tralor_2 = models.CharField(max_length=50, db_column='TRALOR_2', null=True, blank=True)
    mobile = models.CharField(max_length=20, db_column='MOBILE', null=True, blank=True)
    aadhar_no = models.CharField(max_length=20, db_column='AADHAR_NO', null=True, blank=True)
    bankac_no = models.CharField(max_length=50, db_column='BANKAC_NO', null=True, blank=True)
    address_dev = models.TextField(db_column='ADDRESS_DEV', null=True, blank=True)
    status_flag = models.CharField(max_length=1, db_column='STATUS_FLAG', null=True, blank=True)
    tds_applicable = models.CharField(max_length=1, db_column='TDS_APPLICABLE', null=True, blank=True)
    comm = models.FloatField(db_column='COMM', null=True, blank=True)
    is_advance = models.CharField(max_length=1, db_column='IS_ADVANCE', null=True, blank=True)
    main_contractor = models.CharField(max_length=20, db_column='MAIN_CONTRACTOR', null=True, blank=True)
    main_contractor_name = models.CharField(max_length=100, db_column='MAIN_CONTRACTOR_NAME', null=True, blank=True)
    rfid_vehicle = models.CharField(max_length=50, db_column='RFID_VEHICLE', null=True, blank=True)
    rfid_tralor1 = models.CharField(max_length=50, db_column='RFID_TRALOR1', null=True, blank=True)
    rfid_tralor2 = models.CharField(max_length=50, db_column='RFID_TRALOR2', null=True, blank=True)
    issue_date = models.DateField(db_column='ISSUE_DATE', null=True, blank=True)
    harvester_cd = models.CharField(max_length=20, db_column='HARVESTER_CD', null=True, blank=True)
    harvester_name = models.CharField(max_length=100, db_column='HARVESTER_NAME', null=True, blank=True)
    harvester_grouptype_cd = models.IntegerField(db_column='HARVESTER_GROUPTYPE_CD', null=True, blank=True)
    harvester_group_type = models.CharField(max_length=100, db_column='HARVESTER_GROUP_TYPE', null=True, blank=True)
    harvtype = models.CharField(max_length=50, db_column='HARVTYPE', null=True, blank=True)
    onsite_present = models.CharField(max_length=3, db_column='ONSITE_PRESENT', null=True, blank=True)

    class Meta:
        managed = False
        # Correct quoting for schema + view name (Oracle style)
        db_table = '"NSP"."VIEW_TRANS_N_HARV_VKRM"'

    def __str__(self):
        return f"{self.transporter_cd} / {self.vehicle_no or ''} / {self.transporter_name or self.harvester_name or ''}"

class ViewPumpsaleVkrm(models.Model):
    year_cd = models.IntegerField()
    issue_no = models.BigIntegerField(primary_key=True)
    issue_date = models.DateField()
    main_contractor = models.CharField(max_length=100, null=True)
    customer_cd = models.BigIntegerField(null=True)
    transporter_cd = models.BigIntegerField(null=True)
    transporter_name = models.CharField(max_length=200, null=True)
    vehicletype_cd = models.IntegerField(null=True)
    vehicletype_name = models.CharField(max_length=100, null=True)
    vehicle_no = models.CharField(max_length=50, null=True)
    mobile = models.CharField(max_length=20, null=True)
    sub_transporter_cd = models.BigIntegerField(null=True)
    sub_transporter_name = models.CharField(max_length=200, null=True)
    harvester_cd = models.BigIntegerField(null=True)
    cust_entity = models.IntegerField(null=True)
    subcust_entity = models.IntegerField(null=True)
    qty = models.FloatField(null=True)
    rate = models.FloatField(null=True)
    amt = models.FloatField(null=True)
    tot_amt = models.FloatField(null=True)
    unit_cd = models.IntegerField(null=True)
    unit_name = models.CharField(max_length=50, null=True)
    cash_credit = models.CharField(max_length=20, null=True)
    remark = models.CharField(max_length=200, null=True)
    pump_cd = models.IntegerField(null=True)
    bill_cd = models.IntegerField(null=True)
    bill_season = models.CharField(max_length=20, null=True)
    sr_no = models.IntegerField(null=True)
    item_cd = models.IntegerField(null=True)
    item_dev = models.CharField(max_length=100, null=True)
    capacity = models.FloatField(null=True)
    transporter_type_cd = models.IntegerField(null=True)
    transporter_type_name = models.CharField(max_length=100, null=True)
    entitytype_cd = models.IntegerField(null=True)
    entity_type_name = models.CharField(max_length=100, null=True)

    class Meta:
        managed = False
        db_table = '"NSP"."VIEW_PUMPSALE_VKRM"'


class ViewNumTakingVkrm(models.Model):

    id = models.BigIntegerField(primary_key=True)
    season_cd = models.IntegerField()
    season_name = models.CharField(max_length=50)
    nmtk_date = models.DateTimeField()
    nmtk_date_str = models.CharField(max_length=20)
    nmtk_shift = models.CharField(max_length=10)
    shift_name = models.CharField(max_length=50)
    nmtkno = models.BigIntegerField()
    daysrno = models.BigIntegerField()

    transporter_cd = models.BigIntegerField()
    transporter_name = models.CharField(max_length=200)
    vehicle_no = models.CharField(max_length=50)
    vehicletype_cd = models.IntegerField()
    vehicle_type = models.CharField(max_length=100)

    transentity = models.IntegerField()
    rfidtagvehicle = models.CharField(max_length=100)
    rfidtagtralor1 = models.CharField(max_length=100)
    rfidtagtralor2 = models.CharField(max_length=100)

    trip_no = models.BigIntegerField(null=True)
    trip_date = models.DateField(null=True)
    trip_date_str = models.CharField(max_length=20, null=True)

    slipboy_cd = models.CharField(max_length=20, null=True)
    vehicle_status = models.CharField(max_length=5, null=True)
    throughpass = models.CharField(max_length=5, null=True)
    cancel_fieldslip = models.CharField(max_length=5, null=True)

    fieldslip_no = models.CharField(max_length=50, null=True)
    fs_srno = models.BigIntegerField(null=True)
    registration_no = models.BigIntegerField(null=True)
    farmer_cd = models.BigIntegerField(null=True)
    old_code = models.BigIntegerField(null=True)
    farmer_name = models.CharField(max_length=200, null=True)
    source_village_name = models.CharField(max_length=200, null=True)

    tralor1_rope = models.CharField(max_length=50, null=True)
    tralor2_rope = models.CharField(max_length=50, null=True)

    wtslip_no = models.CharField(max_length=50, null=True)
    wtslip_date = models.DateField(null=True)
    wtslip_date_str = models.CharField(max_length=20, null=True)
    gross_wt = models.FloatField(null=True)
    tare_wt = models.FloatField(null=True)
    net_wt = models.FloatField(null=True)

    wb_status = models.CharField(max_length=50, null=True)

    class Meta:
        managed = False
        db_table = '"NSP"."VIEW_NUMTAKING_VKRM"'






class CaneregVkrm(models.Model):
    farmer_cd = models.IntegerField(db_column='FARMER_CD')
    details = models.CharField(max_length=20, db_column='DETAILS')
    registration_no = models.IntegerField(primary_key=True, db_column='REGISTRATION_NO')  
    lagan_date = models.DateField(db_column='LAGAN_DATE', blank=True, null=True)
    serveno = models.CharField(max_length=20, db_column='SERVENO')
    canearea = models.FloatField(db_column='CANEAREA', blank=True, null=True)
    cane_type_name = models.CharField(max_length=100, db_column='CANE_TYPE_NAME')
    cane_category_name = models.CharField(max_length=100, db_column='CANE_CATEGORY_NAME')
    route_name = models.CharField(max_length=100, db_column='ROUTE_NAME')
    exp_harv_date = models.DateField(db_column='EXP_HARV_DATE', blank=True, null=True)
    exp_yeild = models.FloatField(db_column='EXP_YEILD', blank=True, null=True)
    actual_yeild = models.FloatField(db_column='ACTUAL_YEILD', blank=True, null=True)
    season_cd = models.IntegerField(db_column='SEASON_CD')

    class Meta:
        db_table = 'NSP"."CANEREG_VKRM'
        managed = False


class CaneBillDetailsVkrm(models.Model):
    farmer_cd = models.IntegerField(db_column='FARMER_CD')
    details = models.CharField(max_length=100, db_column='DETAILS')
    bill_cd = models.CharField(max_length=50, db_column='BILL_CD', primary_key=True)
    start_from = models.DateField(db_column='START_FROM', blank=True, null=True)
    end_to = models.DateField(db_column='END_TO', blank=True, null=True)
    total_tonnage = models.FloatField(db_column='TOTAL_TONNAGE', blank=True, null=True)
    irri_tonnage_deduct = models.FloatField(db_column='IRRI_TONNAGE_DEDUCT', blank=True, null=True)
    t_rate = models.FloatField(db_column='T_RATE', blank=True, null=True)
    grossamt = models.FloatField(db_column='GROSSAMT', blank=True, null=True)
    tot_deduction = models.FloatField(db_column='TOT_DEDUCTION', blank=True, null=True)
    netamt = models.FloatField(db_column='NETAMT', blank=True, null=True)
    bank_name = models.CharField(max_length=100, db_column='BANK_NAME', blank=True, null=True)
    bill_season = models.IntegerField(db_column='BILL_SEASON', blank=True, null=True)

    class Meta:
        db_table = 'NSP"."CANE_BILL_DETAILS_VKRM'
        managed = False


class CaneyardWeight(models.Model):
    farmer_cd = models.IntegerField(db_column='FARMER_CD')
    registration_no = models.IntegerField(db_column='REGISTRATION_NO')
    trip_no = models.CharField(max_length=50, db_column='TRIP_NO')
    net_wt = models.FloatField(db_column='NET_WT')

    class Meta:
        db_table = 'NSP"."CANEYARD_WEIGHT'
        managed = False

class ViewCaneyardWeightVkrm(models.Model):
    season_cd = models.IntegerField()
    details = models.TextField()
    registration_no = models.IntegerField()
    
    lagan_date = models.DateField()
    farmer_cd = models.BigIntegerField(primary_key=True)
    old_code = models.BigIntegerField()
    farmer_name = models.CharField(max_length=200)
    membertype_cd = models.IntegerField()
    village_cd = models.IntegerField()
    source_village_name = models.CharField(max_length=200)
    canearea = models.FloatField()
    serveno = models.CharField(max_length=50)
    serveno_sub = models.CharField(max_length=50)
    canecategory_cd = models.IntegerField()
    cane_category_name = models.CharField(max_length=200)
    canetype_cd = models.IntegerField()
    cane_type_name = models.CharField(max_length=200)
    watertype_cd = models.IntegerField()
    watertype_dev = models.CharField(max_length=200)
    route_cd = models.IntegerField()
    route_name = models.CharField(max_length=200)
    wtslip_no = models.BigIntegerField()
    wtslip_date = models.DateField()
    fieldslip_no = models.CharField(max_length=20)
    fieldslip_date = models.DateField()
    trip_no = models.BigIntegerField()
    vehicleno = models.CharField(max_length=25)
    net_wt = models.FloatField()
    harvester_cd = models.BigIntegerField()
    harvester_name = models.CharField(max_length=200)
    harvester_group_type = models.CharField(max_length=200)
    transporter_cd = models.BigIntegerField()
    transporter_name = models.CharField(max_length=200)
    transporter_group_type = models.CharField(max_length=200)
    vehicletype_cd = models.IntegerField()
    vehicle_type = models.CharField(max_length=100)
    tralor1_desc = models.CharField(max_length=200, null=True, blank=True)
    tralor2_desc = models.CharField(max_length=200, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'nsp"."view_caneyard_weight_vkrm'
        default_permissions = ()
        unique_together = ('season_cd', 'registration_no')

class MemFreeSugarViewVkrm(models.Model):
    farmer_cd = models.IntegerField(primary_key=True, db_column='FARMER_CD')
    share_reg_no = models.CharField(max_length=50, db_column='SHARE_REG_NO', blank=True, null=True) 
    total_shares = models.FloatField(db_column='TOTAL_SHARES', blank=True, null=True)
    shareamountpaid = models.FloatField(db_column='SHAREAMOUNTPAID', blank=True, null=True)
    bmr_date = models.DateField(db_column='BMR_DATE', blank=True, null=True)
    account_status = models.CharField(max_length=1, db_column='ACCOUNT_STATUS', blank=True, null=True)
    closing_reason = models.CharField(max_length=255, db_column='CLOSING_REASON', blank=True, null=True)
    threeyearcane = models.FloatField(db_column='THREEYEARCANE', blank=True, null=True)
    canediversion = models.CharField(max_length=1, db_column='CANEDIVERSION', blank=True, null=True)
    shareamount = models.FloatField(db_column='SHAREAMOUNT', blank=True, null=True)
    balancesugar = models.FloatField(db_column='BALANCESUGAR', blank=True, null=True)
    allottedsugar = models.FloatField(db_column='ALLOTEDSUGAR', blank=True, null=True)
    liftedsugar = models.FloatField(db_column='LIFTEDSUGAR', blank=True, null=True)

    class Meta:
        db_table = 'NSP"."MEM_FREE_SUGAR_VIEW_VKRM'
        managed = False


class CounterIssue(models.Model):
    issue_no = models.CharField(max_length=50, db_column='ISSUE_NO', primary_key=True) 
    issue_date = models.DateField(db_column='ISSUE_DATE', blank=True, null=True)
    issue_qty = models.FloatField(db_column='ISSUE_QTY', blank=True, null=True)
    issue_to = models.CharField(max_length=100, db_column='ISSUE_TO', blank=True, null=True)
    relation = models.CharField(max_length=100, db_column='RELATION', blank=True, null=True)
    cust_cd = models.IntegerField(db_column='CUST_CD')
    year_cd = models.IntegerField(db_column='YEAR_CD', blank=True, null=True)

    class Meta:
        db_table = 'NSP"."COUNTER_ISSUE'
        managed = False
        
class GlobFinancialYear(models.Model):
    year_cd = models.IntegerField(db_column='YEAR_CD', primary_key=True)
    details = models.CharField(max_length=50, db_column='DETAILS')

    class Meta:
        db_table = 'NSP"."GLOB_FINANCIALYEAR'
        managed = False

class GlobSeason(models.Model):
    season_cd = models.IntegerField(primary_key=True)
    details = models.CharField(max_length=50)
    cur_season = models.CharField(max_length=5)
    season_start = models.DateField(null=True)  # जर टेबलमध्ये आहे तर

    class Meta:
        managed = False
        db_table = '"NSP"."GLOB_SEASON"'


class CompostSaleView(models.Model):
    issue_no = models.CharField(max_length=50, db_column='ISSUE_NO', primary_key=True)
    issue_date = models.DateField(db_column='ISSUE_DATE', blank=True, null=True)
    net_wt = models.FloatField(db_column='NET_WT', blank=True, null=True)
    tax_amt = models.FloatField(db_column='TAX_AMT', blank=True, null=True)
    issue_year = models.IntegerField(db_column='ISSUE_YEAR', blank=True, null=True)
    issue_year_details = models.CharField(max_length=50, db_column='ISSUE_YEAR_DETAILS', blank=True, null=True)
    farmer_cd = models.IntegerField(db_column='FARMER_CD')

    class Meta:
        db_table = 'NSP"."VIEW_COMPOST_SALE_VKRM'
        managed = False


class EmployeeView(models.Model):
    employee_cd = models.IntegerField(db_column='EMPLOYEE_CD', primary_key=True)
    employee_name = models.CharField(max_length=100, db_column='EMPLOYEE_NAME')
    mobile = models.CharField(max_length=20, db_column='MOBILE', blank=True, null=True)
    designation = models.CharField(max_length=100, db_column='DESIGNATION_NAME', blank=True, null=True)
    department = models.CharField(max_length=100, db_column='DEPARTMENT_NAME', blank=True, null=True)
    address = models.CharField(max_length=255, db_column='ADDRESS_DEV', blank=True, null=True)
    birth_date = models.DateField(db_column='BIRTH_DATE', blank=True, null=True)
    employee_type = models.CharField(max_length=100, db_column='EMPLOYEE_TYPE', blank=True, null=True)

    class Meta:
        db_table = 'NSP"."VIEW_EMPLOYEE_VKRM'
        managed = False


# Leave Balance Model
class LeaveOpBalance(models.Model):
    employee_cd = models.IntegerField(db_column='EMPLOYEE_CD', primary_key=True)
    year_cd = models.CharField(max_length=4)
    leave_cd = models.CharField(max_length=10)
    credit = models.DecimalField(max_digits=10, decimal_places=2, null=True)

    class Meta:
        db_table = '"NSP"."TA_LEAVE_OPBAL"'
        managed = False



# Leave Transaction Model
class LeaveTransaction(models.Model):
    trans_no = models.IntegerField(db_column='TRANS_NO', primary_key=True)
    employee_cd = models.IntegerField(db_column='EMPLOYEE_CD')
    year_cd = models.CharField(max_length=4, db_column='YEAR_CD')
    leave_cd = models.CharField(max_length=10, db_column='LEAVE_CD')
    credit_leave = models.DecimalField(max_digits=10, decimal_places=2, null=True, db_column='CREDIT_LEAVE')
    leave_from = models.DateField(db_column='LEAVE_FROM')
    leave_to = models.DateField(db_column='LEAVE_TO')
    debit_leave = models.FloatField(db_column='DEBIT_LEAVE')
    reason = models.CharField(max_length=259, db_column='REASON', blank=True, null=True)
    sanction = models.CharField(max_length=1, db_column='SANCTION')
    leave_flag = models.CharField(max_length=10, db_column='LEAVE_FLAG')

    class Meta:
        db_table = '"NSP"."TA_LEAVE_TRANSACTIONS"'
        managed = False


# Leave Types Master Table
class LeaveTypeMaster(models.Model):
    leave_cd = models.IntegerField(db_column='LEAVE_CD', primary_key=True)
    leave_name = models.CharField(max_length=100, db_column='LEAVE_DEV')

    class Meta:
        db_table = '"NSP"."TA_LEAVETYPES"'
        managed = False


class ViewEmployeeSalaryVkrm(models.Model):
    employee_cd = models.IntegerField(db_column='EMPLOYEE_CD', primary_key=True)
    employee_name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15)
    e_mail = models.CharField(max_length=100)
    dept_cd = models.IntegerField()
    department_name = models.CharField(max_length=100)
    designation_cd = models.IntegerField()
    designation_name = models.CharField(max_length=100)
    grade_cd = models.IntegerField()
    grade_name = models.CharField(max_length=100)
    year_cd = models.CharField(max_length=4)
    p_month = models.CharField(max_length=20)
    pay_date = models.DateField()

    basic_earn = models.DecimalField(max_digits=10, decimal_places=2)
    fixallounce_earn = models.DecimalField(max_digits=10, decimal_places=2)
    specialpay_earn = models.DecimalField(max_digits=10, decimal_places=2)
    da_earn = models.DecimalField(max_digits=10, decimal_places=2)
    otherallounce_earn = models.DecimalField(max_digits=10, decimal_places=2)
    internalincrement_earn = models.DecimalField(max_digits=10, decimal_places=2)
    allounce_earn = models.DecimalField(max_digits=10, decimal_places=2)
    waitage_earn = models.DecimalField(max_digits=10, decimal_places=2)
    travel_earn = models.DecimalField(max_digits=10, decimal_places=2)

    latededuct = models.DecimalField(max_digits=10, decimal_places=2)
    retension_amt = models.DecimalField(max_digits=10, decimal_places=2)
    stop_payment = models.DecimalField(max_digits=10, decimal_places=2)

    totalgainedpayment = models.DecimalField(max_digits=10, decimal_places=2)
    netpayment = models.DecimalField(max_digits=10, decimal_places=2)

    bank_cd = models.IntegerField()
    cheque_bank = models.CharField(max_length=100)
    voucher_no = models.CharField(max_length=50)
    voucher_year = models.CharField(max_length=10)

    class Meta:
        managed = False
        db_table = 'NSP"."VIEW_EMPLOYEE_SALARY_VKRM'



class PaysheetDetail(models.Model):
    employee_cd = models.IntegerField(db_column='EMPLOYEE_CD', primary_key=True)
    year_cd = models.CharField(max_length=10, db_column='YEAR_CD')
    p_month = models.IntegerField(db_column='P_MONTH')
    dedtype_cd = models.IntegerField(db_column='DEDTYPE_CD')
    credit = models.DecimalField(max_digits=10, decimal_places=2, db_column='CREDIT')
    adj_amt = models.DecimalField(max_digits=10, decimal_places=2, db_column='ADJ_AMT')

    class Meta:
        managed = False
        db_table = 'NSP"."TIME_PAYSHEET_DTL'


class DeductionTypeMaster(models.Model):
    dedtype_cd = models.CharField(max_length=10, primary_key=True)
    dedtype_dev = models.CharField(max_length=255)

    class Meta:
        db_table = 'NSP"."TIME_PAYSHTDEDTYPE'
        managed = False


class TaMuster(models.Model):
    year_cd = models.CharField(max_length=10, blank=True, null=True)
    month_cd = models.CharField(max_length=10, blank=True, null=True)
    employee_cd = models.IntegerField(db_column='EMPLOYEE_CD', primary_key=True)
    day01 = models.CharField(max_length=20, blank=True, null=True)
    day02 = models.CharField(max_length=20, blank=True, null=True)
    day03 = models.CharField(max_length=20, blank=True, null=True)
    day04 = models.CharField(max_length=20, blank=True, null=True)
    day05 = models.CharField(max_length=20, blank=True, null=True)
    day06 = models.CharField(max_length=20, blank=True, null=True)
    day07 = models.CharField(max_length=20, blank=True, null=True)
    day08 = models.CharField(max_length=20, blank=True, null=True)
    day09 = models.CharField(max_length=20, blank=True, null=True)
    day10 = models.CharField(max_length=20, blank=True, null=True)
    day11 = models.CharField(max_length=20, blank=True, null=True)
    day12 = models.CharField(max_length=20, blank=True, null=True)
    day13 = models.CharField(max_length=20, blank=True, null=True)
    day14 = models.CharField(max_length=20, blank=True, null=True)
    day15 = models.CharField(max_length=20, blank=True, null=True)
    day16 = models.CharField(max_length=20, blank=True, null=True)
    day17 = models.CharField(max_length=20, blank=True, null=True)
    day18 = models.CharField(max_length=20, blank=True, null=True)
    day19 = models.CharField(max_length=20, blank=True, null=True)
    day20 = models.CharField(max_length=20, blank=True, null=True)
    day21 = models.CharField(max_length=20, blank=True, null=True)
    day22 = models.CharField(max_length=20, blank=True, null=True)
    day23 = models.CharField(max_length=20, blank=True, null=True)
    day24 = models.CharField(max_length=20, blank=True, null=True)
    day25 = models.CharField(max_length=20, blank=True, null=True)
    day26 = models.CharField(max_length=20, blank=True, null=True)
    day27 = models.CharField(max_length=20, blank=True, null=True)
    day28 = models.CharField(max_length=20, blank=True, null=True)
    day29 = models.CharField(max_length=20, blank=True, null=True)
    day30 = models.CharField(max_length=20, blank=True, null=True)
    day31 = models.CharField(max_length=20, blank=True, null=True)
    weeklyoff = models.IntegerField(blank=True, null=True)
    holidays = models.IntegerField(blank=True, null=True)
    present = models.IntegerField(blank=True, null=True)
    absent = models.IntegerField(blank=True, null=True)
    leave = models.IntegerField(blank=True, null=True)
    withoutpay = models.IntegerField(blank=True, null=True)
    night_shifts = models.IntegerField(blank=True, null=True)
    late_count = models.IntegerField(blank=True, null=True)
    late_hours = models.FloatField(blank=True, null=True)
    extra_hours = models.FloatField(blank=True, null=True)
    pending_leave = models.FloatField(blank=True, null=True)
    pending_recover = models.FloatField(blank=True, null=True)
    immergency = models.IntegerField(blank=True, null=True)
    retention = models.IntegerField(blank=True, null=True)
    changeoff = models.IntegerField(blank=True, null=True)
    dp = models.IntegerField(blank=True, null=True)
    casual_leave = models.IntegerField(blank=True, null=True)
    sick_leave = models.IntegerField(blank=True, null=True)
    privilege_leave = models.IntegerField(blank=True, null=True)

    class Meta:
        db_table = 'NSP"."TA_MUSTER'
        managed = False

class TaPunches(models.Model):
    machine_no = models.IntegerField(blank=True, null=True)
    year_cd = models.CharField(max_length=10, blank=True, null=True)
    month_cd = models.CharField(max_length=10, blank=True, null=True)
    punch_date = models.DateTimeField()  # Changed from FloatField
    employee_cd = models.IntegerField(db_column='EMPLOYEE_CD', primary_key=True)
    punch_time = models.FloatField()  # Fraction of day
    punch_using = models.CharField(max_length=10, blank=True, null=True)
    noofpunches = models.IntegerField(blank=True, null=True)
    posted = models.CharField(max_length=1, blank=True, null=True)
    remark = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'NSP"."TA_PUNCHES'
        managed = False

class Notice(models.Model):
    # Auto Increment Primary Key
    id = models.AutoField(primary_key=True)

    # Notice title (short text)
    title = models.CharField(max_length=200, verbose_name="शिर्षक")

    # Short message / summary
    short_text = models.CharField(max_length=500, blank=True, null=True, verbose_name="थोडक्यात माहिती")

    # Full description (optional, मोठी माहिती)
    description = models.TextField(blank=True, null=True, verbose_name="पूर्ण माहिती")

    # Image (optional)
    image = models.ImageField(upload_to="notices/", blank=True, null=True, verbose_name="फोटो/इमेज")

    # Priority (High/Medium/Low)
    PRIORITY_CHOICES = [
        ("H", "High"),
        ("M", "Medium"),
        ("L", "Low"),
    ]
    priority = models.CharField(max_length=1, choices=PRIORITY_CHOICES, default="M", verbose_name="प्राथमिकता")

    # Sequence/order → notices कसे दिसतील
    sequence = models.PositiveIntegerField(default=1, verbose_name="क्रमांक")

    # Validity date (कधीपर्यंत notice active राहील)
    valid_until = models.DateTimeField(blank=True, null=True, verbose_name="वैधता (Validity)")

    # Auto created & updated timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Active/Inactive flag
    is_active = models.BooleanField(default=True, verbose_name="सक्रिय आहे का?")

    def is_valid(self):
        """Check if notice is still valid"""
        if not self.valid_until:
            return True
        return timezone.now() <= self.valid_until

    def save(self, *args, **kwargs):
        """Auto disable notice after validity"""
        if self.valid_until and timezone.now() > self.valid_until:
            self.is_active = False
        super().save(*args, **kwargs)

    class Meta:
        db_table = "NOTICE"
        ordering = ["-priority", "sequence", "-created_at"]  # priority + sequence

    def __str__(self):
        return f"{self.title} ({'Active' if self.is_active else 'Expired'})"
    
# agent/models.py

class DeviceToken(models.Model):
    farmer_cd = models.IntegerField(db_index=True, null=True, blank=True)  # जर int असेल तर
    token = models.CharField(max_length=2000)
    platform = models.CharField(
        max_length=10,
        choices=[("android", "android"), ("ios", "ios"), ("web", "web")],
        default="android",
    )
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "DEVICE_TOKENS"
        unique_together = ("farmer_cd", "token")  # ✅ prevent duplicates
        indexes = [
            models.Index(fields=["farmer_cd"]),
        ]

    def __str__(self):
        return f"{self.farmer_cd} - {self.token[:12]}..."


class ViewHtBillingVkrm(models.Model):

    bill_no = models.IntegerField(
        db_column='BILL_NO',
        primary_key=True          
    )

    season_billcd = models.IntegerField(db_column='SEASON_BILLCD')
    season_cd = models.IntegerField(db_column='SEASON_CD')

    bill_cd = models.IntegerField(db_column='BILL_CD')
    billnm_cd = models.IntegerField(db_column='BILLNM_CD')
    billnm_dev = models.CharField(max_length=200, db_column='BILLNM_DEV', null=True)

    start_from = models.DateField(db_column='START_FROM', null=True)
    end_to = models.DateField(db_column='END_TO', null=True)

    cont_cd = models.IntegerField(db_column='CONT_CD')
    cont_entity = models.IntegerField(db_column='CONT_ENTITY')

    tonnage = models.FloatField(db_column='TONNAGE', null=True)
    gross_amt = models.FloatField(db_column='GROSS_AMT', null=True)
    comm_amt = models.FloatField(db_column='COMM_AMT', null=True)
    sec_deposit = models.FloatField(db_column='SEC_DEPOSIT', null=True)
    tot_deduction = models.FloatField(db_column='TOT_DEDUCTION', null=True)
    net_pay = models.FloatField(db_column='NET_PAY', null=True)

    bill_amt = models.FloatField(db_column='BILL_AMT', null=True)
    adj_amt = models.FloatField(db_column='ADJ_AMT', null=True)

    sms_status = models.CharField(max_length=5, db_column='SMS_STATUS', null=True)
    grouptype_cd = models.IntegerField(db_column='GROUPTYPE_CD', null=True)

    harvester_cd = models.IntegerField(db_column='HARVESTER_CD', null=True)
    harvester_name = models.CharField(max_length=200, db_column='HARVESTER_NAME', null=True)

    transporter_cd = models.IntegerField(db_column='TRANSPORTER_CD', null=True)
    transporter_name = models.CharField(max_length=200, db_column='TRANSPORTER_NAME', null=True)

    vehicletype_cd = models.CharField(max_length=20, db_column='VEHICLETYPE_CD', null=True)
    vehicletype_dev = models.CharField(max_length=200, db_column='VEHICLETYPE_DEV', null=True)

    branch_name = models.CharField(max_length=200, db_column='BRANCH_NAME', null=True)
    branch_address = models.CharField(max_length=255, db_column='BRANCH_ADDRESS', null=True)

    bank_cd = models.CharField(max_length=20, db_column='BANK_CD', null=True)
    bankac_no = models.CharField(max_length=50, db_column='BANKAC_NO', null=True)

    vouch_no = models.CharField(max_length=20, db_column='VOUCH_NO', null=True)
    vouch_year = models.CharField(max_length=10, db_column='VOUCH_YEAR', null=True)

    class Meta:
        managed = False
        db_table = '"NSP"."VIEW_HT_BILLING_VKRM"'


class ViewHtBillDedVkrm(models.Model):
    season_billcd = models.IntegerField(
        db_column='SEASON_BILLCD',
        primary_key=True      # ⭐⭐⭐ THIS IS THE FIX
    )
    
    season_cd = models.IntegerField(db_column='SEASON_CD')
    bill_no = models.IntegerField()
    bill_cd = models.IntegerField(db_column='BILL_CD')

    billnm_cd = models.IntegerField(db_column='BILLNM_CD')
    billnm_dev = models.CharField(max_length=200, db_column='BILLNM_DEV')
    billnm_eng = models.CharField(max_length=200, db_column='BILLNM_ENG')

    start_from = models.DateField(db_column='START_FROM', null=True)
    end_to = models.DateField(db_column='END_TO', null=True)

    cont_cd = models.IntegerField(db_column='CONT_CD')
    cont_entity = models.IntegerField(db_column='CONT_ENTITY')

    tonnage = models.FloatField(db_column='TONNAGE', null=True)
    gross_amt = models.FloatField(db_column='GROSS_AMT', null=True)
    comm_amt = models.FloatField(db_column='COMM_AMT', null=True)
    sec_deposit = models.FloatField(db_column='SEC_DEPOSIT', null=True)
    tot_deduction = models.FloatField(db_column='TOT_DEDUCTION', null=True)
    net_pay = models.FloatField(db_column='NET_PAY', null=True)

    harvester_cd = models.IntegerField(db_column='HARVESTER_CD', null=True)
    harvester_name = models.CharField(max_length=200, db_column='HARVESTER_NAME', null=True)

    transporter_cd = models.IntegerField(db_column='TRANSPORTER_CD', null=True)
    transporter_name = models.CharField(max_length=200, db_column='TRANSPORTER_NAME', null=True)

    branch_name = models.CharField(max_length=200, db_column='BRANCH_NAME', null=True)
    bankac_no = models.CharField(max_length=50, db_column='BANKAC_NO', null=True)

    vouch_no = models.CharField(max_length=20, db_column='VOUCH_NO', null=True)
    vouch_year = models.CharField(max_length=10, db_column='VOUCH_YEAR', null=True)

    # 🔹 Deduction fields
    dedtype_cd = models.IntegerField(db_column='DEDTYPE_CD', null=True)
    dedtype_name = models.CharField(max_length=200, db_column='DEDTYPE_NAME', null=True)
    dedtype_eng = models.CharField(max_length=200, db_column='DEDTYPE_ENG', null=True)
    dedtype_sort = models.IntegerField(db_column='DEDTYPE_SORT', null=True)

    deduction_amount = models.FloatField(db_column='DEDUCTION_AMOUNT', null=True)
    credit_amount = models.FloatField(db_column='CREDIT_AMOUNT', null=True)
    deduction_remark = models.CharField(
        max_length=500, db_column='DEDUCTION_REMARK', null=True
    )

    class Meta:
        managed = False
        db_table = '"NSP"."VIEW_HT_BILL_DED_VKRM"'
