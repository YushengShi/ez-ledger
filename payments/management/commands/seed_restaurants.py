from django.core.management.base import BaseCommand
from django.db import transaction

from payments.models import DeliveryEvidence, InvestigationReport, Payment, RefundRequest


# Merchant, amount in cents, customer statement, merchant record, sample assessment.
CASES = [
    ("Harbor Ramen", 2680, "My order never left the restaurant.",
     "Kitchen canceled the order before pickup. No courier collected it.",
     "The cancellation supports the claim. Check for a payment reversal before considering a refund."),
    ("Cedar Street Pizza", 3295, "I never received my pizza.",
     "Courier recorded a handoff with a matching customer PIN at 7:14 pm.",
     "The PIN record weighs against non-delivery. Verify who accepted the order before issuing a refund."),
    ("Lotus Thai Kitchen", 2140, "My curry was missing from the bag.",
     "Courier delivered one sealed bag. Contents were not checked.",
     "Delivery of a sealed bag leaves the contents unverified. Request the packing slip and itemized receipt."),
    ("Birchwood Bakery", 1460, "The cake arrived damaged.", "Box was intact at pickup.", None),
    ("Sol Taco House", 1875, "I ordered three tacos and received two.", "Kitchen confirmed one taco was omitted.", None),
    ("Olive & Thyme", 4290, "The driver went to the wrong building.", "Drop-off recorded at building B.", None),
    ("Bluefin Sushi", 5680, "Both rolls were different from my order.", "Two rolls packed. Varieties not recorded.", None),
    ("Ember Grill", 3895, "My food arrived cold.", "Pickup was delayed by 35 minutes.", None),
    ("Mango Leaf Indian Kitchen", 2930, "The naan was missing.", "Packing checklist lists two curries only.", None),
    ("Morning Bell Cafe", 1325, "Coffee spilled during delivery.", "Courier reported a loose lid.", None),
    ("Copper Pot Dumplings", 2270, "I received a different customer's bag.", "Two orders collected together.", None),
    ("Pine Street Deli", 1645, "My sandwich had the wrong filling.", "No substitution recorded.", None),
    ("Seaside Fish & Chips", 2760, "The courier left my order outside in the rain.", "Porch drop-off recorded without a photo.", None),
    ("Orchard Juice Bar", 1190, "One smoothie never arrived.", "One of two drinks was out of stock.", None),
    ("Firefly Korean BBQ", 6375, "I canceled before preparation started.", "Cancellation received after kitchen dispatch.", None),
    ("Saffron Table", 3610, "My pickup order was already collected.", "Pickup recorded without an identity check.", None),
    ("Stone Mill Pasta", 2450, "The restaurant was closed when I arrived.", "Early closure recorded at 8 pm.", None),
]


class Command(BaseCommand):
    help = "Seed 17 synthetic restaurant claims and three sample assessments."

    @transaction.atomic
    def handle(self, *args, **options):
        for merchant, cents, reason, note, assessment in CASES:
            claim = RefundRequest.objects.filter(
                payment__merchant_name=merchant,
                payment__amount_cents=cents,
                payment__delivery_evidence__merchant_note=note,
                reason=reason,
            ).first()
            if claim is None:
                payment = Payment.objects.create(merchant_name=merchant, amount_cents=cents)
                DeliveryEvidence.objects.create(payment=payment, merchant_note=note)
                claim = RefundRequest.objects.create(payment=payment, reason=reason)

            if assessment:
                delivery = claim.payment.delivery_evidence
                InvestigationReport.objects.get_or_create(
                    claim=claim,
                    defaults={
                        "model_name": "Demo sample",
                        "report_text": (
                            f"The customer reports: “{reason}” [claim-{claim.pk}]\n\n"
                            f"Merchant record: “{note}” [delivery-{delivery.pk}]\n\n"
                            f"**Analyst guidance:** {assessment}"
                        ),
                    },
                )
                self.stdout.write(f"{merchant}: /refunds/{claim.pk}/")
