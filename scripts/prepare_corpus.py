#!/usr/bin/env python3
"""Download pinned official manuals and prepare page-aware Langflow input.

No model/API request is made here. Downloaded PDFs and their extracted text stay
in gitignored local folders. All page numbers are one-based physical PDF pages.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import urllib.request
from pathlib import Path

import fitz
import tiktoken

ROOT = Path(__file__).resolve().parents[1]


def split_page(text: str, size: int = 2000, overlap: int = 240) -> list[str]:
    """Split within one page; prefer paragraph/line boundaries, preserve overlap."""
    if size < 200 or overlap < 0 or overlap >= size // 2:
        raise ValueError("chunk-size >= 200 ve 0 <= overlap < chunk-size / 2 olmalı.")
    text = text.strip()
    if not text:
        return []
    chunks: list[str] = []
    start = 0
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
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = max(start + 1, end - overlap)
    return chunks


def get_pdf(source: dict, destination: Path) -> Path:
    path = destination / source["filename"]
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        request = urllib.request.Request(source["url"], headers={"User-Agent": "Ankaraofis-RAG-Workshop/1.0"})
        temporary = path.with_suffix(".download")
        try:
            with urllib.request.urlopen(request, timeout=90) as response, temporary.open("wb") as out:
                if not response.geturl().startswith("https://"):
                    raise ValueError("PDF indirmesi HTTPS adresinde kalmalı.")
                while block := response.read(1024 * 1024):
                    out.write(block)
            digest = hashlib.sha256(temporary.read_bytes()).hexdigest()
            if digest != source["sha256"]:
                raise ValueError(f"{source['id']}: PDF sürümü değişmiş. Yeni dosyayı inceleyip manifesti güncelleyin.")
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != source["sha256"]:
        raise ValueError(f"{source['id']}: SHA-256 eşleşmiyor; bu dosya doğrulanan sürüm değil.")
    return path


def prepare(manifest: dict, raw_dir: Path, out_dir: Path, source_ids: list[str] | None,
            size: int, overlap: int, encoding_name: str) -> dict:
    encoding = tiktoken.get_encoding(encoding_name)
    count = lambda text: len(encoding.encode(text, disallowed_special=()))
    sources = manifest["sources"]
    if source_ids:
        missing = set(source_ids) - {s["id"] for s in sources}
        if missing:
            raise ValueError(f"Bilinmeyen kaynak: {', '.join(sorted(missing))}")
        sources = [s for s in sources if s["id"] in source_ids]
    records: list[dict] = []
    full_context: list[str] = []
    source_contexts: dict[str, list[str]] = {}
    document_metrics: list[dict] = []
    for source in sources:
        source_contexts[source["id"]] = []
        path = get_pdf(source, raw_dir)
        with fitz.open(path) as pdf:
            if len(pdf) != source["pages"]:
                raise ValueError(f"{source['id']}: Beklenen PDF sayfa sayısı değişmiş.")
            selected = {n for lo, hi in source["page_ranges"] for n in range(lo, hi + 1)}
            if not selected or not selected <= set(range(1, len(pdf) + 1)):
                raise ValueError(f"{source['id']}: Geçersiz sayfa aralığı.")
            all_text: list[str] = []
            selected_text: list[str] = []
            before = len(records)
            empty_pages: list[int] = []
            for page_no, page in enumerate(pdf, 1):
                text = page.get_text()
                all_text.append(text)
                if page_no not in selected:
                    continue
                selected_text.append(text)
                if not text.strip():
                    empty_pages.append(page_no)
                    continue
                header = (f"Kaynak: {source['title']}\n"
                          f"Kaynak kimliği: {source['id']}\n"
                          f"Belge sürümü: {source['version']}\n"
                          f"Model ailesi: {', '.join(source['models'])}\n"
                          f"Model kapsamı: {source.get('model_scope_note', 'Bölümde belirtilen model ve kullanım koşulları geçerlidir.')}\n"
                          f"PDF sayfası: {page_no}\n"
                          f"Kaynak bağlantısı: {source['url']}#page={page_no}\n")
                page_context = header + "\n" + text.strip()
                full_context.append(page_context)
                source_contexts[source["id"]].append(page_context)
                for part, body in enumerate(split_page(text, size, overlap), 1):
                    record_id = f"{source['id']}-p{page_no:03d}-c{part:02d}"
                    records.append({
                        "id": record_id,
                        "text": header + f"Parça: {record_id}\n\n" + body,
                        "source_id": source["id"],
                        "source_title": source["title"],
                        "source_url": source["url"],
                        "source_version": source["version"],
                        "source_sha256": source["sha256"],
                        "model": " / ".join(source["models"]),
                        "pdf_page": page_no,
                        "language": source["language"],
                    })
            document_metrics.append({
                "id": source["id"], "physical_pdf_pages": len(pdf),
                "selected_pages": len(selected), "empty_selected_pages": empty_pages,
                "selected_page_ranges": source["page_ranges"],
                "full_extracted_characters": len("".join(all_text)),
                "full_extracted_tokens": count("".join(all_text)),
                "selected_extracted_characters": len("".join(selected_text)),
                "selected_extracted_tokens": count("".join(selected_text)),
                "full_context_file": f"full_context-{source['id']}.txt",
                "chunks_file": f"chunks-{source['id']}.csv",
                "full_context_tokens_including_source_headers": count("\n\n---\n\n".join(source_contexts[source["id"]])),
                "chunks": len(records) - before,
                "sha256": source["sha256"],
            })
    if not records:
        raise ValueError("İndekslenecek seçilebilir metin bulunamadı. OCR gerekebilir.")
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "chunks.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    for source in sources:
        with (out_dir / f"chunks-{source['id']}.csv").open("w", encoding="utf-8", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(r for r in records if r["source_id"] == source["id"])
        # Pair a model-specific CSV with an equal-scope full-context baseline.
        source_full_text = "\n\n---\n\n".join(source_contexts[source["id"]])
        (out_dir / f"full_context-{source['id']}.txt").write_text(source_full_text, encoding="utf-8")
    full_text = "\n\n---\n\n".join(full_context)
    (out_dir / "full_context.txt").write_text(full_text, encoding="utf-8")
    metrics = {
        "tokenizer": encoding_name,
        "method": "PyMuPDF page.get_text(); one-based physical PDF pages; no OCR.",
        "chunk_size_characters": size, "overlap_characters": overlap,
        "documents": document_metrics,
        "selected_source_ids": [source["id"] for source in sources],
        "full_context_scope": "The same selected sources and page ranges as chunks.csv; excluded pages are absent from both.",
        "physical_pdf_pages": sum(d["physical_pdf_pages"] for d in document_metrics),
        "selected_pages": sum(d["selected_pages"] for d in document_metrics),
        "full_extracted_tokens_sum": sum(d["full_extracted_tokens"] for d in document_metrics),
        "selected_extracted_tokens_sum": sum(d["selected_extracted_tokens"] for d in document_metrics),
        "full_context_tokens_including_source_headers": count(full_text),
        "chunks": len(records),
        "chunk_tokens_sum_including_overlap_and_headers": sum(count(r["text"]) for r in records),
        "max_chunk_tokens_including_header": max(count(r["text"]) for r in records),
        "limitations": [
            "These are source-text token counts, not the chat model's billed input usage.",
            "No embedding, retrieval or LLM was run by this script.",
            "Use the same selected source scope in both full-context and RAG comparisons.",
            "Preparation and indexing are separate from per-question latency/cost.",
            "Extracted text omits information shown only in figures and images.",
        ],
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "data" / "sources.json")
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "generated")
    parser.add_argument("--sources", nargs="+", help="Omit to prepare all three manuals.")
    parser.add_argument("--chunk-size", type=int, default=2000)
    parser.add_argument("--overlap", type=int, default=240)
    parser.add_argument("--encoding", default="cl100k_base")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    metrics = prepare(manifest, args.raw_dir, args.output_dir, args.sources,
                      args.chunk_size, args.overlap, args.encoding)
    print(json.dumps({k: metrics[k] for k in ("physical_pdf_pages", "selected_pages", "chunks", "full_context_tokens_including_source_headers", "tokenizer")}, ensure_ascii=False, indent=2))
    print(f"Langflow girişi: {args.output_dir / 'chunks.csv'}")


if __name__ == "__main__":
    main()
