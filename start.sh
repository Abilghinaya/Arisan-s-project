#!/usr/bin/env sh
# Entry point produksi: siapkan database lalu jalankan Gunicorn.
set -eu

echo "Menyiapkan database Kocokin..."
percobaan=1
until python -m database.init_db; do
  if [ "$percobaan" -ge 10 ]; then
    echo "Database belum siap setelah 10 percobaan. Hentikan container." >&2
    exit 1
  fi
  echo "Database belum siap (percobaan ${percobaan}/10), coba lagi 3 detik..."
  percobaan=$((percobaan + 1))
  sleep 3
done

echo "Menjalankan Kocokin di port ${PORT:-8000}..."
exec gunicorn app:app \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-2}" \
  --threads "${WEB_THREADS:-4}" \
  --timeout "${WEB_TIMEOUT:-60}" \
  --access-logfile - \
  --error-logfile -
