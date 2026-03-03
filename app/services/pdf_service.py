import re

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, TableFormerMode, TableStructureOptions
from docling.document_converter import DocumentConverter, PdfFormatOption


class PdfService:
    RELEVANT_SECTIONS = [
        r"pin\s*(description|configuration|assignment|function|diagram|definition|list)",
        r"absolute\s*maximum\s*rating",
        r"recommended\s*operating\s*condition",
        r"electrical\s*characteristics",
        r"pin\s*(out|layout|table|information)",
        r"terminal\s*(function|table|description|assignment)",
        r"(input|output)\s*voltage",
        r"supply\s*voltage",
        r"(dc|ac)\s*(electrical\s*)?characteristics",
        r"maximum\s*rating",
        r"operating\s*condition",
    ]

    def __init__(self):
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = False
        pipeline_options.do_table_structure = True
        pipeline_options.table_structure_options = TableStructureOptions(
            do_cell_matching = True,
            mode=TableFormerMode.FAST,
        )
        pipeline_options.do_code_enrichment = False
        pipeline_options.do_formula_enrichment = False
        pipeline_options.do_picture_classification = False
        pipeline_options.do_picture_description = False
        pipeline_options.generate_page_images = False

        self.converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
            }
        )

    def convert_to_markdown(self, pdf_path: str) -> str:
        result = self.converter.convert(pdf_path)
        return result.document.export_to_markdown()

    def filter_relevant_sections(self, markdown: str) -> str:
        lines = markdown.split("\n")
        sections: list[str] = []
        capturing = False
        current_section: list[str] = []

        for line in lines:
            if line.startswith("#"):
                if capturing and current_section:
                    sections.append("\n".join(current_section))
                    current_section = []
                heading_text = line.lstrip("#").strip().lower()
                capturing = any(
                    re.search(p, heading_text) for p in self.RELEVANT_SECTIONS
                )
            if capturing:
                current_section.append(line)

        if capturing and current_section:
            sections.append("\n".join(current_section))

        filtered = "\n\n---\n\n".join(sections)

        if not filtered:
            return markdown[:12000]

        if len(filtered) > 12000:
            filtered = filtered[:12000] + "\n\n[... truncated]"

        return filtered

    def extract_markdown(self, pdf_path: str) -> str:
        full_md = self.convert_to_markdown(pdf_path)
        return self.filter_relevant_sections(full_md)
