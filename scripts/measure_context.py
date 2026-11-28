#!/usr/bin/env python3
"""Measure an actual exported RAG context against the matching full context."""
import argparse
import json
from pathlib import Path

import tiktoken

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--full", type=Path, required=True)
parser.add_argument("--retrieved", type=Path, required=True,
                    help="Save only the actual retrieved source context from Langflow here.")
parser.add_argument("--encoding", default="cl100k_base")
args = parser.parse_args()
encoder = tiktoken.get_encoding(args.encoding)
count = lambda path: len(encoder.encode(path.read_text(encoding="utf-8"), disallowed_special=()))
full, retrieved = count(args.full), count(args.retrieved)
if not full:
    parser.error("Tam kaynak context dosyası boş; karşılaştırma yapılamaz.")
print(json.dumps({
    "encoding": args.encoding, "full_source_context_tokens": full,
    "retrieved_source_context_tokens": retrieved,
    "source_context_reduction_percent": round(100 * (1 - retrieved / full), 2) if retrieved else None,
    "retrieval_context_status": "nonempty" if retrieved else "empty: no evidence; do not present this as a successful RAG saving",
    "full_context_file": str(args.full),
    "retrieved_context_file": str(args.retrieved),
    "scope": "Source context only. Does not include instructions, question, history, images, output or provider cache accounting.",
    "reminder": "Compare equal corpus scope. Record total billed input tokens and latency from real model traces separately.",
}, ensure_ascii=False, indent=2))
