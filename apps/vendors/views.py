from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from .models import Vendor, VendorEvaluation, VendorDocument, VendorStatus, BusinessType, CMMCOverallLevel
from apps.contracts.models import Contract
from apps.accounts.models import UserRole
from apps.accounts.permissions import role_required
from apps.audit.models import AuditLog, AuditAction


@login_required
def vendors_list_view(request):
    vendors = Vendor.objects.all()

    search_query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')
    clearance_filter = request.GET.get('clearance', '')
    cmmc_filter = request.GET.get('cmmc', '')

    if search_query:
        vendors = vendors.filter(
            Q(legal_name__icontains=search_query) |
            Q(cage_code__icontains=search_query) |
            Q(uei__icontains=search_query) |
            Q(primary_contact_name__icontains=search_query) |
            Q(naics_codes__icontains=search_query)
        )
    if status_filter:
        vendors = vendors.filter(status=status_filter)
    if clearance_filter:
        vendors = vendors.filter(facility_clearance=clearance_filter)
    if cmmc_filter:
        vendors = vendors.filter(cmmc_level=cmmc_filter)

    context = {
        'vendors': vendors,
        'search_query': search_query,
        'status_filter': status_filter,
        'clearance_filter': clearance_filter,
        'cmmc_filter': cmmc_filter,
        'VendorStatus': VendorStatus,
        'CMMCOverallLevel': CMMCOverallLevel,
    }
    return render(request, 'vendors/vendor_list.html', context)


@login_required
def vendor_detail_view(request, pk):
    vendor = get_object_or_404(Vendor, pk=pk)
    evaluations = vendor.evaluations.select_related('contract', 'evaluator').all()
    contracts = vendor.contracts.all()
    documents = vendor.documents.all()

    context = {
        'vendor': vendor,
        'evaluations': evaluations,
        'contracts': contracts,
        'documents': documents,
        'avg_cpars': vendor.average_cpars_rating,
    }
    return render(request, 'vendors/vendor_detail.html', context)


@login_required
def vendor_register_view(request):
    if request.method == 'POST':
        legal_name = request.POST.get('legal_name', '').strip()
        cage_code = request.POST.get('cage_code', '').strip().upper()
        uei = request.POST.get('uei', '').strip().upper()
        duns = request.POST.get('duns_number', '').strip()
        business_type = request.POST.get('business_type', 'LARGE_PRIME')
        clearance = request.POST.get('facility_clearance', 'UNCLASSIFIED')
        cmmc = request.POST.get('cmmc_level', 'LEVEL_2')
        is_itar = request.POST.get('is_itar_registered') == 'on'
        naics = request.POST.get('naics_codes', '336411, 541330')
        contact_name = request.POST.get('primary_contact_name', '').strip()
        contact_email = request.POST.get('primary_contact_email', '').strip()
        contact_phone = request.POST.get('primary_contact_phone', '').strip()
        address = request.POST.get('address_line1', '').strip()
        city = request.POST.get('city', '').strip()
        state = request.POST.get('state', '').strip()
        zip_code = request.POST.get('postal_code', '').strip()
        capabilities = request.POST.get('capabilities_statement', '').strip()

        vendor = Vendor.objects.create(
            legal_name=legal_name,
            cage_code=cage_code,
            uei=uei,
            duns_number=duns,
            business_type=business_type,
            facility_clearance=clearance,
            cmmc_level=cmmc,
            is_itar_registered=is_itar,
            naics_codes=naics,
            primary_contact_name=contact_name,
            primary_contact_email=contact_email,
            primary_contact_phone=contact_phone,
            address_line1=address,
            city=city,
            state=state,
            postal_code=zip_code,
            capabilities_statement=capabilities,
            status=VendorStatus.ACTIVE_CLEARED
        )

        AuditLog.log_event(
            user=request.user,
            action=AuditAction.CREATE,
            entity_type='Vendor',
            entity_id=vendor.id,
            entity_repr=f"Defense Vendor Registered: {vendor.legal_name} [CAGE: {vendor.cage_code}]",
            request=request
        )

        messages.success(request, f"Vendor {vendor.legal_name} (CAGE: {vendor.cage_code}) registered into SAM/defense registry.")
        return redirect('vendor_detail', pk=vendor.pk)

    context = {
        'BusinessType': BusinessType,
        'CMMCOverallLevel': CMMCOverallLevel,
    }
    return render(request, 'vendors/vendor_register.html', context)


@login_required
@role_required(UserRole.CONTRACT_MANAGER, UserRole.PROCUREMENT_MANAGER, UserRole.AUDITOR)
def vendor_evaluation_create_view(request, pk):
    vendor = get_object_or_404(Vendor, pk=pk)
    contracts = vendor.contracts.all()

    if request.method == 'POST':
        contract_id = request.POST.get('contract')
        start_date = request.POST.get('evaluation_period_start')
        end_date = request.POST.get('evaluation_period_end')
        if not start_date:
            from datetime import date, timedelta
            start_date = (date.today() - timedelta(days=365)).isoformat()
        if not end_date:
            from datetime import date
            end_date = date.today().isoformat()

        def safe_rating(val, default=4):
            try:
                return max(1, min(5, int(float(val))))
            except (ValueError, TypeError):
                return default

        quality = safe_rating(request.POST.get('quality_rating'), 4)
        schedule = safe_rating(request.POST.get('schedule_rating'), 4)
        cost_ctrl = safe_rating(request.POST.get('cost_control_rating'), 3)
        mgmt = safe_rating(request.POST.get('management_rating'), 4)
        compliance = safe_rating(request.POST.get('regulatory_compliance_rating'), 5)
        notes = request.POST.get('evaluator_notes', '').strip()

        contract = Contract.objects.filter(pk=contract_id).first() if contract_id else None

        evaluation = VendorEvaluation.objects.create(
            vendor=vendor,
            contract=contract,
            evaluation_period_start=start_date,
            evaluation_period_end=end_date,
            quality_rating=quality,
            schedule_rating=schedule,
            cost_control_rating=cost_ctrl,
            management_rating=mgmt,
            regulatory_compliance_rating=compliance,
            evaluator=request.user,
            evaluator_notes=notes
        )

        AuditLog.log_event(
            user=request.user,
            action=AuditAction.CREATE,
            entity_type='VendorEvaluation',
            entity_id=evaluation.id,
            entity_repr=f"CPARS Evaluation filed for {vendor.cage_code} - Score: {evaluation.overall_score}",
            request=request
        )

        messages.success(request, f"CPARS Evaluation filed for {vendor.legal_name}. Overall Score: {evaluation.overall_score}/5.00.")
        return redirect('vendor_detail', pk=vendor.pk)

    context = {
        'vendor': vendor,
        'contracts': contracts,
    }
    return render(request, 'vendors/vendor_evaluation_create.html', context)
