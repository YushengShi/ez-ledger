from django.core.management.base import BaseCommand, CommandError
from openai import OpenAI

from payments.investigation import (
    build_evidence_packet,
    build_investigation_prompt,
    summarize_evidence,
)
from payments.models import RefundRequest, InvestigationReport

class Command(BaseCommand):
    help = "Compare the baseline and AI reports for a synthetic refund claim."

    def add_arguments(self, parser):
        parser.add_argument("claim_id", type=int)
        parser.add_argument("--save", action="store_true")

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
        model_name = "gpt-6-luna"
        response = client.responses.create(
            model=model_name,
            input=build_investigation_prompt(packet),
            reasoning={"effort":"none"},
            max_output_tokens=300,
            store=False,
        )

        report_text = response.output_text.strip()
        if response.status != "completed" or not report_text:
            raise CommandError("The API did not return a complete investigation report.")

        self.stdout.write("\nAI report")
        self.stdout.write(report_text)

        if options["save"]:
            InvestigationReport.objects.update_or_create(
                claim=claim,
                defaults={
                    "model_name": model_name,
                    "report_text": report_text,
                },
            )
            self.stdout.write(f"Saved investigation report for claim #{claim.pk}.")