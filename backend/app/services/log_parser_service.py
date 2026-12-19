from io import BytesIO
import pymupdf
from docx import Document


class LogParserService:

    # Extract text from PDF
    def extract_pdf(self, file_bytes: bytes) -> str:
        text = []

        with pymupdf.open(stream=file_bytes, filetype="pdf") as doc:
            for page in doc:
                text.append(page.get_text())

        return "\n".join(text)

    # Extract text from DOCX

    def extract_docx(self, file_bytes: bytes) -> str:
        document = Document(BytesIO(file_bytes))

        text = []

        for paragraph in document.paragraphs:
            text.append(paragraph.text)

        print(text)

        return "\n".join(text)

    # parser

    def parse(self, text: str):
        logs = []

        lines = text.splitlines()

        for line in lines:
            try:
                date, time, level, service, *message = line.split()

                logs.append({
                    "timestamp": f"{date} {time}",
                    "level": level,
                    "service": service,
                    "message": " ".join(message),
                })

            except ValueError:
                continue

        return logs


# class LogParserService:

#     def parse(self, text: str):
#         logs = []

#         lines = text.splitlines()

#         for line in lines:

#             try:
#                 date, time, level, service, *message = line.split()

#                 logs.append({
#                     "timestamp": f"{date} {time}",
#                     "level": level,
#                     "service": service,
#                     "message": " ".join(message),
#                 })

#             except ValueError:
#                 continue

#         return logs
