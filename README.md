# Contabo S3 Bucket Downloader — Setup & Usage Guide

This guide walks you through setting up a Python virtual environment (`.venv`), installing the required dependencies, configuring your credentials in a `.env` file, and using `download.py` to download files from your Contabo Object Storage bucket.

## Prerequisites

* **Python 3.8+** installed on your machine
* Your Contabo S3 **Access Key**, **Secret Key**, and **Bucket Name**
* The `download.py` script saved in your project folder

## 1. Set Up a Python Virtual Environment (`.venv`)

Using a virtual environment keeps the script's dependencies isolated from your global Python installation. Naming the folder `.venv` is the modern convention and is automatically detected by editors like VS Code and PyCharm.

### Create a Project Folder

```bash
mkdir contabo-downloader
cd contabo-downloader
```

Place your `download.py` script inside this folder.

### Create the Virtual Environment

**macOS / Linux:**

```bash
python3 -m venv .venv
```

**Windows:**

```bash
python -m venv .venv
```

### Activate the Virtual Environment

**macOS / Linux:**

```bash
source .venv/bin/activate
```

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**

```cmd
.venv\Scripts\activate.bat
```

Once activated, you should see `(.venv)` at the beginning of your terminal prompt.

## 2. Install Dependencies

With the virtual environment active, install `boto3` and `python-dotenv`:

```bash
pip install boto3 python-dotenv tqdm
```

## 3. Configure Credentials (`.env`)

Create a file named `.env` in the same folder as `download.py` and add your Contabo S3 credentials and settings:

```env
CONTABO_ENDPOINT_URL=https://eu2.contabostorage.com
CONTABO_ACCESS_KEY=your_access_key_here
CONTABO_SECRET_KEY=your_secret_key_here
CONTABO_BUCKET_NAME=your_bucket_name
LOCAL_DIR=./bucket-download
MAX_WORKERS=10
```

> **Notes:**
>
> * Do not include the `id:` prefix in `CONTABO_BUCKET_NAME` when authenticating with S3 API keys.
> * **Git & Security tip:** If you use Git, add both `.env` and `.venv/` to your `.gitignore` file so neither your credentials nor your local environment folder are committed to version control.

## 4. Run the Script

### Download All Files (Default)

Run the script without arguments (or pass `0`) to download the entire bucket:

```bash
python download.py
```

Or explicitly:

```bash
python download.py --limit 0
```

### Download a Specific Number of Files

Use `--limit` (or `-n`) to download only the first *N* files—useful for testing or sampling:

```bash
python download.py --limit 10
```

Shorthand:

```bash
python download.py -n 10
```

### View Available Options

```bash
python download.py --help
```

## 5. Deactivate the Virtual Environment

When you are finished, exit the virtual environment by running:

```bash
deactivate
```

## Behavior & Tips

* **Resume Support:** The script checks whether each file already exists locally with the exact same byte size. Already-downloaded files are marked `[SKIP]` and will not be re-downloaded.
* **Retry Failed Downloads:** If any files fail due to a network interruption, simply re-run the same command. Completed files will be skipped and only missing or incomplete files will be downloaded.
* **Adjusting Speed:** You can increase or decrease `MAX_WORKERS` in your `.env` file (typically between `5` and `20`) depending on your internet bandwidth.

## Data Guide

See the [data guide](./data-guide.md) for the structure of the exported JSON files and how to access the records and S3 images.