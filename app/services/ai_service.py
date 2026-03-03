import json

from openai import AzureOpenAI

from app.config.settings import settings
from app.models.schemas import ExtractionResult

SYSTEM_PROMPT = """\
You are an expert electronics engineer analyzing IC component datasheets.
Extract ALL pin-level information from the provided datasheet markdown content.

Return a JSON object with this exact structure:
{
  "component_name": "the IC part number (e.g. LM358, AP1507)",
  "pins": [
    {
      "pin_number": "1",
      "pin_name": "OUTPUT A",
      "terminal_type": "Signal(Analog)",
      "direction": "Output",
      "abs_rating_min": "-0.3",
      "abs_rating_max": "32",
      "supply_voltage_min": "3",
      "supply_voltage_typ": null,
      "supply_voltage_max": "32",
      "signal_voltage_min": "0",
      "signal_voltage_typ": null,
      "signal_voltage_max": "30",
      "termination_type": null,
      "connected_filter_type": null,
      "termination_end_pin_name": null
    }
  ]
}

Rules:
- Extract EVERY pin listed in the datasheet. Do not skip any.
- terminal_type must be one of: "Signal(Digital)", "Signal(Analog)", "Power", "Ground"
- direction must be one of: "Input", "Output", "Bidirectional", "Power"
- For power supply pins (VCC, VDD, V+), use terminal_type="Power", direction="Power"
- For ground pins (GND, VSS, V-), use terminal_type="Ground", direction="Power"
- Voltage values should be numeric strings with units stripped (just the number)
- abs_rating_min/max: from "Absolute Maximum Ratings" table
- supply_voltage_min/typ/max: from "Recommended Operating Conditions" or supply voltage specs
- signal_voltage_min/typ/max: from input/output voltage range specs
- Use null for values not found in the datasheet
- Return ONLY valid JSON, no markdown fences or extra text."""


class AiService:
    def __init__(self):
        self.client = AzureOpenAI(
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
        )

    def extract_pin_data(self, markdown_content: str) -> ExtractionResult:
        response = self.client.chat.completions.create(
            model=settings.AZURE_OPENAI_DEPLOYMENT_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        "Extract ALL pin data from this IC datasheet. "
                        "Include every pin with its electrical characteristics:\n\n"
                        f"{markdown_content}"
                    ),
                },
            ],
            temperature=0.1,
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content or "{}"
        data = json.loads(raw)
        return ExtractionResult(**data)
