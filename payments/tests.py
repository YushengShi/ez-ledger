from django.test import TestCase
from django.urls import reverse

from .models import Payment, Refund, RefundRequest, InvestigationReport

# Create your tests here.

class RefundApprovalTests(TestCase):
    def test_two_claims_for_one_payment_issue_only_one_refund(self):
        payment = Payment.objects.create(
            merchant_name="Juniper Kitchen",
            amount_cents=1234,
        )
        first_claim = RefundRequest.objects.create(
            payment=payment,
            reason="Order did not arrive"
        )
        second_claim = RefundRequest.objects.create(
            payment=payment,
            reason="2nd dummy request",
        )

        first_response = self.client.post(
            reverse("approve_refund", kwargs={"claim_id": first_claim.pk})
        )
        second_response = self.client.post(
            reverse("approve_refund", kwargs={"claim_id": second_claim.pk})
        )

        first_claim.refresh_from_db()
        second_claim.refresh_from_db()

        self.assertEqual(first_response.status_code, 302)
        self.assertEqual(second_response.status_code, 302)
        self.assertEqual(first_claim.status, RefundRequest.Status.APPROVED)
        self.assertEqual(second_claim.status, RefundRequest.Status.PENDING)
        self.assertEqual(Refund.objects.filter(payment=payment).count(), 1)

class InvestigationReportTests(TestCase):
    def test_claim_page_displays_saved_report_when_available(self):
        payment = Payment.objects.create(
            merchant_name="Juniper Kitchen",
            amount_cents=1234,
        )
        claim = RefundRequest.objects.create(
            payment=payment,
            reason="Order did not arrive",
        )
        url = reverse("refund_detail", kwargs={"claim_id": claim.pk})

        response = self.client.get(url)
        self.assertContains(response, "No saved AI report for this claim yet.")

        InvestigationReport.objects.create(
            claim=claim,
            model_name="gpt-6-luna",
            report_text="The customer reported non-delivery.",
        )

        response = self.client.get(url)
        self.assertContains(response, "gpt-6-luna")
        self.assertContains(response, "The customer reported non-delivery.")
        self.assertNotContains(response, "No saved AI report for this claim yet.")