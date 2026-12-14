@echo off
if not exist backups mkdir backups
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set TGL=%%i

echo [DR BACKUP] Membuat full logical dump database kost_dwh...
docker exec kost_postgres pg_dump -U kost_user -d kost_dwh > backups\kost_dwh_backup_%TGL%.sql

if %errorlevel% equ 0 (
    echo [SUKSES] Backup tersimpan di: backups\kost_dwh_backup_%TGL%.sql
    echo Cara Restore: docker exec -i kost_postgres psql -U kost_user -d kost_dwh ^< backups\kost_dwh_backup_%TGL%.sql
) else (
    echo [GAGAL] Pastikan container kost_postgres sedang berjalan!
)