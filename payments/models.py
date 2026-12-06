from django.db import models

# Create your models here.
class Payment(models.Model):
    merchant_name = models.CharField(max_length=100)
    amount_cents = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount_cents__gt=0),
                name="payment_amount_cents_gt_zero",
            ),
        ]

class RefundRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    payment = models.ForeignKey(
        Payment,
        on_delete=models.PROTECT,
        related_name="refund_requests",
    )
    reason = models.CharField(max_length=250)
    status = models.CharField(
        max_length=8,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

"""Record a full simulated refund, with at most one per payment."""
class Refund(models.Model):
    # Enforce one issued refund per payment even if two approvals race.
    payment = models.OneToOneField(
        Payment,
        on_delete=models.PROTECT,
        related_name="refund",
    )
    created_at = models.DateTimeField(auto_now_add=True)

class DeliveryEvidence(models.Model):
    payment = models.OneToOneField(
        Payment,
        on_delete=models.PROTECT,
        related_name="delivery_evidence",
    )
    merchant_note = models.CharField(max_length=250)

class InvestigationReport(models.Model):
    claim = models.OneToOneField(
        RefundRequest,
        on_delete=models.CASCADE,
        related_name="investigation_report",
    )
    model_name = models.CharField(max_length=100)
    report_text = models.TextField()
    generated_at = models.DateTimeField(auto_now=True)