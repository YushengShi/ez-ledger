from django.shortcuts import render, redirect
from .forms import CheckoutForm
from .models import Payment
# Create your views here.

def checkout(request):
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            Payment.objects.create(
                merchant_name=form.cleaned_data["merchant_name"],
                amount_cents=int(form.cleaned_data["amount"]*100),
            )
            return redirect("checkout")
    else:
        form = CheckoutForm()
    return render(request, "payments/checkout.html", {"form":form})