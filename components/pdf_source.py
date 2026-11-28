"""Page-aware PDF preparation inside Langflow; participants only upload a PDF.

Uses Langflow's existing file picker, storage reader, and access confinement.
No package installation, remote URL fetch, or local preprocessing is required.
"""
import asyncio
import hashlib
from io import BytesIO

from pypdf import PdfReader

from lfx.base.data.base_file import BaseFileComponent
from lfx.base.data.storage_utils import read_file_bytes
from lfx.io import IntInput, Output
from lfx.schema.data import Data
from lfx.schema.dataframe import DataFrame
from lfx.schema.message import Message
from lfx.utils.async_helpers import delegates_to, run_until_complete
from lfx.utils.file_path_security import component_file_access_scopes, enforce_local_file_access


class AnkaraPDFSource(BaseFileComponent):
    display_name = "PDF Kaynağı"
    description = "Yüklenen resmî kılavuzu sayfa bilgisiyle okur; parçaları ve aynı kapsamın tam metnini üretir."
    icon = "file-text"
    name = "AnkaraPDFSource"
    VALID_EXTENSIONS = ["pdf"]
    SUPPORTED_BUNDLE_EXTENSIONS = []
    SOURCES = [{'id': 'epson-l6270-tr', 'title': 'ET-3850 Series / L6270 Series / ET-3800 Series / L6260 Series — Kullanım Kılavuzu', 'url': 'https://download4.epson.biz/sec_pubs/l6270_series/useg/tr/manual.pdf', 'version': 'NPD6439-03 TR', 'models': ['ET-3850', 'L6270', 'ET-3800', 'L6260'], 'sha256': 'b71fe63495d17d4c59c2de4d8e855c94d1cd12069b99001f5deb1e3a6cdd5977', 'pages': 253, 'page_ranges': [[1, 253]], 'language': 'tr'}, {'id': 'epson-wf-4820-tr', 'title': 'WF-4830 Series / WF-4820 Series / WF-C4810 Series — Kullanım Kılavuzu', 'url': 'https://download4.epson.biz/sec_pubs/wf-4820_series/useg/tr/manual.pdf?CNW=&EXE=&LGW=&OSV=&VER=&pageid=&tab=', 'version': 'NPD6430-04 TR', 'models': ['WF-4830', 'WF-4820', 'WF-C4810'], 'sha256': '65d71bd9fda8a896847d3071dc853d44eee3b7353f6c7a5f9849d79b7d18c7bb', 'pages': 383, 'page_ranges': [[1, 383]], 'language': 'tr'}, {'id': 'asus-rt-ax88u-tr', 'title': 'RT-AX88U — Kullanma Kılavuzu', 'url': 'https://dlcdnets.asus.com/pub/ASUS/wireless/RT-AX88U/TR15856_RT-AX88U_UM_V4_WEB.pdf?model=RT-AX88U', 'version': 'TR15856 / UM V4', 'models': ['RT-AX88U'], 'sha256': 'fbd1315421df621e31e6047c4195d64dbafbe75dabdf0cab51b15921fcd08ed8', 'pages': 139, 'page_ranges': [[1, 116]], 'language': 'tr'}]

    inputs = [
        field.model_copy(update={
            "display_name": "PDF dosyaları", "required": True,
        }) if field.name == "path" else
        field.model_copy(update={"value": False}) if field.name == "delete_server_file_after_processing" else
        field.model_copy(update={"advanced": True})
        for field in BaseFileComponent._base_inputs
    ] + [
        IntInput(name="chunk_characters", display_name="Parça uzunluğu (karakter)", value=2000, advanced=True),
        IntInput(name="overlap_characters", display_name="Örtüşme (karakter)", value=240, advanced=True),
    ]
    outputs = [
        Output(display_name="Parçalar → indeks", name="chunks", method="build_chunks", group_outputs=True),
        Output(display_name="Tam metin → context", name="full_context", method="build_full_context", group_outputs=True),
        Output(display_name="Belge özeti", name="inspection", method="build_inspection", group_outputs=True),
    ]

    def _confined_path(self, path: str) -> str:
        return str(enforce_local_file_access(path, scope_ids=component_file_access_scopes(self)))

    @delegates_to("aprocess_files")
    def process_files(self, file_list: list[BaseFileComponent.BaseFile]) -> list[BaseFileComponent.BaseFile]:
        return run_until_complete(self.aprocess_files(file_list))

    async def aprocess_files(self, file_list: list[BaseFileComponent.BaseFile]) -> list[BaseFileComponent.BaseFile]:
        if not file_list:
            raise ValueError("PDF dosyaları alanına kaynak listesindeki kılavuzu yükleyin.")
        results = []
        seen = set()
        for file in file_list:
            # BaseFileComponent validates the uploaded path/namespace first.
            # The storage helper applies the same confinement again on reads.
            payload = await read_file_bytes(str(file.path), resolve_path=self._confined_path)
            digest = hashlib.sha256(payload).hexdigest()
            source = next((item for item in self.SOURCES if item["sha256"] == digest), None)
            if source is None:
                raise ValueError("Bu PDF doğrulanan kaynak sürümleriyle eşleşmiyor. README'deki resmî bağlantıyı kullanın; kaynak güncellendiyse eğitmene bildirin.")
            if digest in seen:
                continue
            seen.add(digest)
            file.data = await asyncio.to_thread(self._parse_pages, payload, source)
            results.append(file)
        return results

    @staticmethod
    def _parse_pages(payload: bytes, source: dict) -> list[Data]:
        reader = PdfReader(BytesIO(payload))
        if len(reader.pages) != source["pages"]:
            raise ValueError("Kaynağın beklenen sayfa sayısı değişmiş.")
        selected = {n for lo, hi in source["page_ranges"] for n in range(lo, hi + 1)}
        rows = []
        for number, page in enumerate(reader.pages, 1):
            if number not in selected:
                continue
            text = page.extract_text() or ""
            if not text.strip():
                continue
            rows.append(Data(data={
                "text": text.strip(), "source_id": source["id"], "source_title": source["title"],
                "source_url": source["url"], "source_version": source["version"],
                "source_sha256": source["sha256"], "model": " / ".join(source["models"]),
                "pdf_page": number, "language": source["language"],
            }))
        if not rows:
            raise ValueError("PDF'de seçilebilir metin bulunamadı; bu atölye OCR kullanmıyor.")
        return rows

    @staticmethod
    def _header(row: dict) -> str:
        return (
            f"Kaynak: {row['source_title']}\n"
            f"Kaynak kimliği: {row['source_id']}\n"
            f"Sürüm: {row['source_version']}\n"
            f"Model ailesi: {row['model']}\n"
            "Kapsam: Listedeki modeller bütün özellikleri paylaşmayabilir; bölüm içindeki model koşullarını koru.\n"
            f"PDF sayfası: {row['pdf_page']}\n"
            f"Kaynak bağlantısı: {row['source_url']}#page={row['pdf_page']}\n"
        )

    def _split(self, text: str) -> list[str]:
        size, overlap = int(self.chunk_characters), int(self.overlap_characters)
        if size < 200 or overlap < 0 or overlap >= size // 2:
            raise ValueError("Parça uzunluğu en az 200; örtüşme sıfır ile uzunluğun yarısı arasında olmalı.")
        result, start = [], 0
        while start < len(text):
            end = min(start + size, len(text))
            if end < len(text):
                lower = start + size // 2
                boundary = text.rfind("\n\n", lower, end)
                if boundary < lower:
                    boundary = text.rfind("\n", lower, end)
                if boundary < lower:
                    boundary = text.rfind(" ", lower, end)
                if boundary >= lower:
                    end = boundary + 1
            if text[start:end].strip():
                result.append(text[start:end].strip())
            if end == len(text):
                break
            start = max(start + 1, end - overlap)
        return result

    async def _pages(self) -> list[dict]:
        data = await self.aload_files_base()
        if not data:
            raise ValueError("PDF dosyaları alanına resmî kılavuzu yükleyin.")
        return [dict(row.data) for row in data]

    async def build_chunks(self) -> DataFrame:
        chunks = []
        for row in await self._pages():
            for index, body in enumerate(self._split(row["text"]), 1):
                identifier = f"{row['source_id']}-p{row['pdf_page']:03d}-c{index:02d}"
                chunks.append({**row, "id": identifier,
                    "text": self._header(row) + f"Parça: {identifier}\n\n" + body})
        result = DataFrame(chunks)
        self.status = result
        return result

    async def build_full_context(self) -> Message:
        # Join each selected page once. Chunk overlap is not added to this baseline.
        pages = await self._pages()
        return Message(text="\n\n---\n\n".join(self._header(row) + "\n" + row["text"] for row in pages))

    async def build_inspection(self) -> Message:
        pages = await self._pages()
        grouped = {}
        for row in pages:
            item = grouped.setdefault(row["source_id"], {"title": row["source_title"], "pages": 0, "chunks": 0})
            item["pages"] += 1
            item["chunks"] += len(self._split(row["text"]))
        lines = ["## Yüklenen kılavuzlar", ""]
        for item in grouped.values():
            lines.append(f"- {item['title']}: {item['pages']} metin içeren seçili sayfa, {item['chunks']} parça.")
        lines += ["", "İşlem Langflow sunucusunda yapıldı. Sayfalar fiziksel PDF sayacıyla, 1'den başlayarak numaralandırılır.",
            "PDF'den yalnız seçilebilir metin çıkarılır; görseller OCR ile okunmaz. Bu çıktı henüz embedding veya cevap üretimi değildir."]
        return Message(text="\n".join(lines))
