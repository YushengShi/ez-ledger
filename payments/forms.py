from decimal import Decimal

from django import forms

class CheckoutForm(forms.Form):
    merchant_name = forms.CharField(max_length=100)
    amount = forms.DecimalField(
        label="Amount (USD)",
        min_value=Decimal("0.01"),
        max_digits=9,
        decimal_places=2,
    )

class RefundRequestForm(forms.Form):
    reason = forms.CharField(
        label="Why are you requesting a refund?",
        max_length=250,
        widget=forms.Textarea(attrs={"rows": 3}),
    )