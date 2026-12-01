import argparse
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import boto3
from botocore.config import Config
from dotenv import load_dotenv
from tqdm import tqdm

# Load environment variables from .env file
load_dotenv()

ENDPOINT_URL = os.getenv("CONTABO_ENDPOINT_URL")
ACCESS_KEY = os.getenv("CONTABO_ACCESS_KEY")
SECRET_KEY = os.getenv("CONTABO_SECRET_KEY")
BUCKET_NAME = os.getenv("CONTABO_BUCKET_NAME")  # Use only the bucket name, NOT "id:bucketname"
LOCAL_DIR = os.getenv("LOCAL_DIR", "./bucket-download")
MAX_WORKERS = int(os.getenv("MAX_WORKERS", "10"))


def validate_config():
    required = {
        "CONTABO_ENDPOINT_URL": ENDPOINT_URL,
        "CONTABO_ACCESS_KEY": ACCESS_KEY,
        "CONTABO_SECRET_KEY": SECRET_KEY,
        "CONTABO_BUCKET_NAME": BUCKET_NAME,
    }
    missing = [key for key, value in required.items() if not value]
    if missing:
        print(f"Error: Missing required environment variable(s) in .env: {', '.join(missing)}")
        sys.exit(1)


def download_object(s3, key, remote_size, pbar, lock):
    local_path = os.path.join(LOCAL_DIR, key)

    # Skip if the file already exists and matches the remote size
    if os.path.exists(local_path) and os.path.getsize(local_path) == remote_size:
        with lock:
            pbar.update(remote_size)
        return "skipped", key

    os.makedirs(os.path.dirname(local_path), exist_ok=True)

    def progress_callback(bytes_transferred):
        with lock:
            pbar.update(bytes_transferred)

    s3.download_file(BUCKET_NAME, key, local_path, Callback=progress_callback)
    return "downloaded", key


def download_bucket(limit=0):
    validate_config()

    s3 = boto3.client(
        "s3",
        endpoint_url=ENDPOINT_URL,
        aws_access_key_id=ACCESS_KEY,
        aws_secret_access_key=SECRET_KEY,
        config=Config(
            signature_version="s3v4",
            max_pool_connections=MAX_WORKERS,
        ),
    )

    paginator = s3.get_paginator("list_objects_v2")
    objects = []

    for page in paginator.paginate(Bucket=BUCKET_NAME):
        for obj in page.get("Contents", []):
            if not obj["Key"].endswith("/"):
                objects.append((obj["Key"], obj["Size"]))
                if limit > 0 and len(objects) >= limit:
                    break
        if limit > 0 and len(objects) >= limit:
            break

    total_bytes = sum(size for _, size in objects)
    limit_msg = f" (limited to {limit})" if limit > 0 else " (all files)"
    print(f"Queued {len(objects)} files{limit_msg}. Downloading with {MAX_WORKERS} threads...")

    downloaded = 0
    skipped = 0
    failed = []
    lock = threading.Lock()

    with tqdm(
        total=total_bytes,
        unit="B",
        unit_scale=True,
        unit_divisor=1024,
        desc="Downloading",
    ) as pbar:
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {
                executor.submit(download_object, s3, key, size, pbar, lock): key
                for key, size in objects
            }

            for future in as_completed(futures):
                key = futures[future]
                try:
                    status, _ = future.result()
                    if status == "downloaded":
                        downloaded += 1
                    else:
                        skipped += 1
                except Exception as e:
                    failed.append((key, str(e)))
                    tqdm.write(f"[FAIL] {key}: {e}")

    print(f"\nDone. Downloaded: {downloaded} | Skipped: {skipped} | Failed: {len(failed)}")
    if failed:
        print("Re-run the script to retry failed files.")


def parse_args():
    parser = argparse.ArgumentParser(description="Download files from a Contabo S3 bucket.")
    parser.add_argument(
        "-n",
        "--limit",
        type=int,
        default=0,
        help="Number of files to download. Use 0 (or omit) to download all files.",
    )
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit must be 0 or a positive integer.")
    return args


if __name__ == "__main__":
    args = parse_args()
    download_bucket(limit=args.limit)