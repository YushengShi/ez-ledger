def build_evidence_packet(claim):
    payment = claim.payment

    return {
        "refund_claim": {
            "evidence_id": f"claim-{claim.pk}",
            "reason": claim.reason,
        },
        "payment": {
            "evidence_id": f"payment-{payment.pk}",
            "merchant_name": payment.merchant_name,
            "amount_cents": payment.amount_cents,
        },
    }

def summarize_evidence(packet):
    claim = packet["refund_claim"]
    payment = packet["payment"]
    dollars, cents = divmod(payment["amount_cents"], 100)

    return (
        f'The customer gave this reason: "{claim["reason"]}" '
        f'[{claim["evidence_id"]}]. '
        f'The recorded payment was ${dollars}.{cents:02d} '
        f'to {payment["merchant_name"]} [{payment["evidence_id"]}].'
    )