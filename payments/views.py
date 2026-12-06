from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.db import IntegrityError, transaction
from django.contrib import messages
from django.utils.safestring import mark_safe
from markdown_it import MarkdownIt
from .forms import CheckoutForm, RefundRequestForm
from .models import Payment, RefundRequest, Refund
from .investigation import build_evidence_packet, summarize_evidence

report_markdown = MarkdownIt("js-default").disable(["link", "image", "autolink"])

# Create your views here.

def checkout(request):
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            payment = Payment.objects.create(
                merchant_name=form.cleaned_data["merchant_name"],
                amount_cents=int(form.cleaned_data["amount"]*100),
            )
            return redirect("receipt", payment_id=payment.pk)
    else:
        form = CheckoutForm()
    return render(request, "payments/checkout.html", {"form":form})

def receipt(request, payment_id):
    payment = get_object_or_404(Payment, pk=payment_id)
    dollars, cents = divmod(payment.amount_cents, 100)
    return render(request, "payments/receipt.html", {
        "payment": payment,
        "amount_usd": f"{dollars}.{cents:02d}",
    })

def request_refund(request, payment_id):
    payment = get_object_or_404(Payment, pk=payment_id)

    if request.method == "POST":
        form = RefundRequestForm(request.POST)
        if form.is_valid():
            RefundRequest.objects.create(
                payment=payment,
                reason=form.cleaned_data["reason"],
            )
            return redirect("receipt", payment_id=payment.pk)
    else:
        form = RefundRequestForm()
    return render(request, "payments/request_refund.html", {
        "payment": payment,
        "form": form,
    })

def refund_queue(request):
    claims = (
        RefundRequest.objects
        .filter(status=RefundRequest.Status.PENDING)
        .select_related("payment")
        .order_by("created_at","pk")
    )
    return render(request, "payments/refund_queue.html", {"claims": claims})

def refund_detail(request, claim_id):
    claim = get_object_or_404(
        RefundRequest.objects.select_related("payment"),
        pk=claim_id,
    )
    packet = build_evidence_packet(claim)
    summary = summarize_evidence(packet)

    saved_report = getattr(claim, "investigation_report", None)
    report_html = ""
    if saved_report is not None:
        report_html = mark_safe(report_markdown.render(saved_report.report_text))

    return render(request, "payments/refund_detail.html", {
        "claim": claim,
        "investigation_summary": summary,
        "saved_report": saved_report,
        "report_html": report_html,
    })

@require_POST
def reject_refund(request, claim_id):
    claim = get_object_or_404(RefundRequest, pk=claim_id)

    RefundRequest.objects.filter(
        pk=claim.pk,
        status=RefundRequest.Status.PENDING
    ).update(status=RefundRequest.Status.REJECTED)

    return redirect("refund_detail", claim_id=claim.pk)

@require_POST
def approve_refund(request, claim_id):
    claim = get_object_or_404(RefundRequest, pk=claim_id)

    try:
        with transaction.atomic():
            updated = RefundRequest.objects.filter(
                pk=claim.pk,
                status=RefundRequest.Status.PENDING,
            ).update(status=RefundRequest.Status.APPROVED)

            if updated:
                Refund.objects.create(payment_id=claim.payment_id)
    except IntegrityError:
        if not Refund.objects.filter(payment_id=claim.payment_id).exists():
            raise
        messages.warning(request, "This payment already has a simulated refund.")
        # The payment already has a refund. The claim update was rolled back.
    
    return redirect("refund_detail", claim_id=claim.pk)

def home(request):
    demo_claim = (
        RefundRequest.objects.filter(
            payment__merchant_name="Juniper Kitchen (Demo)",
            payment__amount_cents=4280,
            investigation_report__isnull=False,
        )
        .order_by("pk")
        .first()
    )
    return render(request, "payments/home.html", {"demo_claim": demo_claim})