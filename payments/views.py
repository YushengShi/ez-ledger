from django.shortcuts import render, redirect, get_object_or_404
from .forms import CheckoutForm
from .models import Payment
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