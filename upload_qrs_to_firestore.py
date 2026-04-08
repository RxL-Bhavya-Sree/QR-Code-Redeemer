#!/usr/bin/env python3

import argparse
import csv
import sys
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Upload QR code records from qrs.csv into Firebase Firestore."
    )
    p.add_argument("--csv", dest="csv_path", default="qrs.csv", help="Path to qrs.csv")
    p.add_argument(
        "--creds",
        dest="creds_path",
        default="serviceAccountKey.json",
        help="Path to Firebase service account JSON",
    )
    p.add_argument(
        "--collection",
        default="qrcodes",
        help='Firestore collection name (default: "qrcodes")',
    )
    p.add_argument(
        "--progress-every",
        type=int,
        default=500,
        help="Print progress every N uploaded rows (default: 500)",
    )
    p.add_argument(
        "--batch-size",
        type=int,
        default=500,
        help="Firestore batch size (default: 500, max recommended by Firestore)",
    )
    p.add_argument(
        "--skip-existing",
        action="store_true",
        help="If set, do not overwrite docs that already exist",
    )
    p.add_argument(
        "--no-created-at",
        action="store_true",
        help="If set, do not add created_at server timestamp field",
    )
    return p.parse_args()


def _validate_row(row: dict[str, Any], row_num: int) -> tuple[str, str]:
    qr_code = (row.get("qr_code") or "").strip()
    status = (row.get("status") or "").strip()
    if not qr_code:
        raise ValueError(f"Row {row_num}: missing/empty 'qr_code'")
    if not status:
        raise ValueError(f"Row {row_num}: missing/empty 'status'")
    return qr_code, status


def main() -> int:
    args = parse_args()
    csv_path = Path(args.csv_path)
    creds_path = Path(args.creds_path)

    if not csv_path.exists():
        print(f"Error: CSV file not found: '{csv_path}'.", file=sys.stderr)
        return 1
    if not creds_path.exists():
        print(f"Error: credentials file not found: '{creds_path}'.", file=sys.stderr)
        return 1

    try:
        import firebase_admin
        from firebase_admin import credentials
        from firebase_admin import firestore
    except Exception:
        print(
            "Error: missing dependency 'firebase-admin'. Install with:\n"
            "  python3 -m pip install firebase-admin\n",
            file=sys.stderr,
        )
        return 1

    try:
        # Initialize Firebase only once.
        if not firebase_admin._apps:
            cred = credentials.Certificate(str(creds_path))
            firebase_admin.initialize_app(cred)
        db = firestore.client()

        collection = db.collection(args.collection)
        batch_size = max(1, min(int(args.batch_size), 500))

        uploaded = 0
        skipped = 0
        failed = 0

        batch = db.batch()
        ops_in_batch = 0

        def commit_batch() -> None:
            nonlocal batch, ops_in_batch
            if ops_in_batch == 0:
                return
            batch.commit()
            batch = db.batch()
            ops_in_batch = 0

        with csv_path.open("r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            expected = {"qr_code", "status"}
            if not reader.fieldnames or not expected.issubset(set(reader.fieldnames)):
                raise ValueError(
                    f"CSV must have columns {sorted(expected)}; got {reader.fieldnames}"
                )

            for row_num, row in enumerate(reader, start=2):  # header is line 1
                try:
                    qr_code, status = _validate_row(row, row_num)
                    doc_ref = collection.document(qr_code)

                    if args.skip_existing:
                        snap = doc_ref.get()
                        if snap.exists:
                            skipped += 1
                            continue

                    data: dict[str, Any] = {"code": qr_code, "status": status}
                    if not args.no_created_at:
                        data["created_at"] = firestore.SERVER_TIMESTAMP

                    batch.set(doc_ref, data, merge=True)
                    ops_in_batch += 1
                    uploaded += 1

                    if ops_in_batch >= batch_size:
                        commit_batch()

                    if args.progress_every and (uploaded % int(args.progress_every) == 0):
                        print(f"Uploaded {uploaded} records...")

                except Exception as e:
                    failed += 1
                    if failed <= 10:
                        print(f"Row {row_num} skipped due to error: {e}", file=sys.stderr)

        commit_batch()

        msg = (
            f"Success: uploaded {uploaded} records to collection '{args.collection}'."
            f" Skipped existing: {skipped}. Failed rows: {failed}."
        )
        print(msg)
        return 0

    except Exception as e:
        print(f"Failed: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

