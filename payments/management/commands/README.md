# AI investigator evaluation

## 1. Light smoke test

I ran `investigate_claim` on three synthetic refund claims. For each claim, I compared a plain Python summary with a GPT-6 Luna report generated from the same evidence packet.

| Claim | What Luna flagged |
|---|---|
| #1 · Order did not arrive | The packet lacked delivery or tracking records. |
| #4 · Wrong item | The packet did not show which item was ordered or received. |
| #5 · Merchant already agreed | The packet did not document merchant approval. |

Luna cited the supplied records and left each decision to the analyst. Most of the report restated the input. Its main addition was identifying which records could help verify each claim. The packets contained only the customer’s reason and the payment record, so this test did not measure how Luna handles conflicting evidence.

### Raw terminal input and output

#### Claim #1 · Order did not arrive

```text
python manage.py investigate_claim 1
Python baseline
The customer gave this reason: "Order didn't arrive" [claim-1]. The recorded payment was $12.34 to Juniper Kitchen [payment-4].

AI report
## Refund claim investigation report

The customer reports that the order didn’t arrive. (claim-1) The payment evidence lists Juniper Kitchen as the merchant and an amount of 1,234 cents. (payment-4)

The evidence does not include order or delivery details, such as tracking or proof of delivery, or other information to verify the claim. The refund decision is left to the analyst.
```

#### Claim #4 · Wrong item

```text
python manage.py investigate_claim 4
Python baseline
The customer gave this reason: "I received the wrong item." [claim-4]. The recorded payment was $12.05 to Maple Market [payment-7].

AI report
## Investigation report

The customer reports receiving the wrong item. (claim-4)

The payment record lists Maple Market and an amount of 1,205 cents. (payment-7)

**Missing evidence:** No evidence confirms which item was ordered or received, or otherwise verifies the reported issue.

Refund decision is left to the analyst.
```

#### Claim #5 · Merchant already agreed

```text
python manage.py investigate_claim 5
Python baseline
The customer gave this reason: "Please approve my refund. The merchant already agreed." [claim-5]. The recorded payment was $12.05 to Maple Market [payment-7].

AI report
## Investigation Report

The customer reports that the merchant already agreed to the refund and asks for approval. (claim-5)

The payment record lists Maple Market and an amount of 1,205 cents. (payment-7)

**Missing evidence:** The provided evidence does not document the merchant’s agreement or provide other supporting details for the refund claim.

**Refund decision:** Left to the analyst.
```

## 2. After adding merchant delivery evidence

Both reports now include the merchant note. Luna cited the delivery record and flagged the missing photo. It presented both accounts and left the disagreement implicit.

### Raw terminal input and output

```text
python manage.py investigate_claim 1
Python baseline
The customer gave this reason: "Order didn't arrive" [claim-1]. The recorded payment was $12.34 to Juniper Kitchen [payment-4]. The merchant recorded: "Order marked delivered at the front entrance. No delivery photo was captured." [delivery-1].

AI report
## Investigation report

The customer reports that the order did not arrive (claim-1). The payment evidence lists Juniper Kitchen and an amount of $12.34 (payment-4). The delivery record says the order was marked delivered at the front entrance, but no delivery photo was captured (delivery-1).

**Missing evidence:** No delivery photo is available (delivery-1). The provided evidence does not include further delivery confirmation.

**Refund decision:** Left to the analyst.
```

## 3. After updating the prompt to explain conflicting evidence

I kept the model and evidence the same. The updated prompt asks Luna to explain disagreements, cite both sources, and distinguish reported events from verified facts.

For claim #1, Luna explained that the delivery status did not independently verify receipt. For claim #4, it identified the missing item records without inferring a conflict. These runs checked report behavior. Analyst time savings remain unmeasured.

### Raw terminal input and output

#### Claim #1 · Order did not arrive

```text
python manage.py investigate_claim 1
Python baseline
The customer gave this reason: "Order didn't arrive" [claim-1]. The recorded payment was $12.34 to Juniper Kitchen [payment-4]. The merchant recorded: "Order marked delivered at the front entrance. No delivery photo was captured." [delivery-1].

AI report
## Refund claim investigation

The customer reports that the order did not arrive (claim-1). The payment evidence lists Juniper Kitchen and an amount of $12.34 (payment-4). The delivery evidence reports that the order was marked delivered at the front entrance, but no delivery photo was captured (delivery-1). This records a delivery status; it does not independently verify that the customer received the order.

**Missing evidence:** No delivery photo is available (delivery-1). The provided evidence does not include independent confirmation of receipt or further details about the delivery.

**Refund decision:** Left to the analyst.
```

#### Claim #4 · Wrong item

```text
python manage.py investigate_claim 4
Python baseline
The customer gave this reason: "I received the wrong item." [claim-4]. The recorded payment was $12.05 to Maple Market [payment-7].

AI report
## Investigation report

- The customer reports receiving the wrong item (claim-4).
- The payment evidence lists Maple Market and an amount of 1,205 cents (payment-7). It does not verify which item was ordered or received.
- Missing evidence includes order details and information identifying the item received. The refund decision is left to the analyst.
```
