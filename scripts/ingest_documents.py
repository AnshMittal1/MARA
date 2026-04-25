import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from rag.ingestion import ingest_documents

if __name__ == "__main__":
    success = ingest_documents()
    if success:
        print("Ingestion completed successfully.")
    else:
        print("Ingestion skipped or failed.")
