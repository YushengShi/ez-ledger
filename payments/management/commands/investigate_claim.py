from django.core.management.base import BaseCommand, CommandError
from openai import OpenAI

from payments.investigation import (
    build_evidence_packet,
    build_investigation_prompt,
    summarize_evidence,
)
from payments.models import RefundRequest

class Command(BaseCommand):
    help = "Compare the baseline and AI reports for a synthetic refund claim."

    def add_arguments(self, parser):
        parser.add_argument("claim_id", type=int)

    def handle(self, *args, **options):
        claim_id = options["claim_id"]
        try:
            claim = RefundRequest.objects.select_related("payment").get(pk=claim_id)
        except RefundRequest.DoesNotExist as error:
            raise CommandError(f"Refund claim #{claim_id} does not exist.") from error

        packet = build_evidence_packet(claim)

        self.stdout.write("Python baseline")
        self.stdout.write(summarize_evidence(packet))

        client = OpenAI()
        response = client.responses.create(
            model="gpt-6-luna",
            input=build_investigation_prompt(packet),
            reasoning={"effort":"none"},
            max_output_tokens=300,
            store=False,
        )

        self.stdout.write("\nAI report")
        self.stdout.write(response.output_text)