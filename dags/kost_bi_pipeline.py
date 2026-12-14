import logging
import subprocess
import sys
import time
from datetime import datetime

# Konfigurasi Logging Audit Pipeline
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("etl_pipeline.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)

# Definisi DAG Tasks & Dependency berurutan:
# Ingestion -> Quality Profiling -> DWH Load -> Data Mart -> ML Forecasting -> ML Clustering -> Scalability Test
PIPELINE_TASKS = [
    ("1_extract_raw", [sys.executable, "etl/extract.py"]),
    ("2_data_profiling", [sys.executable, "etl/profile_raw.py"]),
    ("3_transform_load_dwh", [sys.executable, "etl/transform_load.py"]),
    ("4_ml_forecasting", [sys.executable, "ml/train_forecasting.py"]),
    ("5_ml_clustering_daerah", [sys.executable, "ml/Claustering_asal_daerah.py"]),
    ("6_scalability_check", [sys.executable, "etl/test_scalability.py"]),
]


def run_task_with_retry(task_name, command, max_retries=3, delay_sec=5):
    for attempt in range(1, max_retries + 1):
        start = time.time()
        logging.info(f"[START] Task '{task_name}' (Percobaan {attempt}/{max_retries})")
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            durasi = round(time.time() - start, 2)
            logging.info(f"[SUCCESS] Task '{task_name}' selesai dalam {durasi} detik.")
            return True
        except subprocess.CalledProcessError as e:
            logging.error(f"[FAILED] Task '{task_name}' gagal (kode {e.returncode}): {e.stderr.strip()[:300]}")
            if attempt < max_retries:
                logging.warning(f"[RETRY] Menunggu {delay_sec} detik sebelum mencoba ulang...")
                time.sleep(delay_sec)
            else:
                logging.critical(f"[ABORT] Task '{task_name}' gagal permanen setelah {max_retries} percobaan.")
                return False


def main():
    logging.info("=" * 70)
    logging.info(f"ORKESTRASI PIPELINE BIG DATA KOST BU RATNA — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logging.info("=" * 70)

    for name, cmd in PIPELINE_TASKS:
        ok = run_task_with_retry(name, cmd)
        if not ok:
            logging.error("Pipeline dihentikan demi menjaga integritas Data Warehouse.")
            sys.exit(1)

    logging.info("SELURUH DAG PIPELINE END-TO-END SELESAI DENGAN SUKSES.")


if __name__ == "__main__":
    main()