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