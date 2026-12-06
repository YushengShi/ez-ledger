from django.core.management.base import BaseCommand
from django.db import transaction

from payments.models import DeliveryEvidence, InvestigationReport, Payment, RefundRequest

class Command(BaseCommand):
    help = "Create a synthetic refund case for the EZ Ledger demo."

    @transaction.atomic
    def handle(self, *args, **options):
        payment, _ = Payment.objects.get_or_create(
            merchant_name="Juniper Kitchen (Demo)",
            amount_cents=4280,
        )
        claim, _ = RefundRequest.objects.get_or_create(
            payment=payment,
            reason="My order didn't arrive."
        )
        delivery, _ = DeliveryEvidence.objects.get_or_create(
            payment=payment,
            defaults={
                "merchant_note": "Order marked delivered. No photo was captured."
            },
        )
        InvestigationReport.objects.get_or_create(
            claim=claim,
            defaults={
                "model_name": "Demo sample",
                "report_text": (
                    f"The customer reports non-delivery [claim-{claim.pk}]. "
                    f"The merchant marked the order delivered [delivery-{delivery.pk}].\n\n"
                    "**Missing evidence:** The merchant note says no photo was "
                    "captured. The supplied records do not verify receipt."
                ),
            },
        )
        self.stdout.write(f"Demo claim ready: /refunds/{claim.pk}/")