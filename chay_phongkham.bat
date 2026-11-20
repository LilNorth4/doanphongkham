@echo off
rem Mo phong kham bang Docker (MySQL + backend + Apache) tai http://localhost.
rem   chay_phongkham.bat            bat he thong (Docker Desktop chua chay thi tu mo) roi mo trinh duyet
rem   chay_phongkham.bat /capnhat   build lai sau khi sua code (docker compose up -d --build)
rem   chay_phongkham.bat /tat       tat cac container (du lieu van giu trong volume db_data)
rem Docker Desktop tu bat khi dang nhap Windows thi cac container (restart: unless-stopped) cung tu chay lai.
cd /d "%~dp0"

rem Cong web lay tu .env (mac dinh 80)
set "WEB_PORT=80"
for /f "tokens=1,* delims==" %%a in ('findstr /b /c:"WEB_PORT=" ".env" 2^>nul') do set "WEB_PORT=%%b"
set "DIA_CHI=http://localhost"
if not "%WEB_PORT%"=="80" set "DIA_CHI=http://localhost:%WEB_PORT%"

if /i "%~1"=="/tat" (
  docker compose stop
  goto :eof
)

docker info >nul 2>&1
if not errorlevel 1 goto docker_san
echo Dang mo Docker Desktop...
start "" "%ProgramFiles%\Docker\Docker\Docker Desktop.exe"
set /a dem=0
:cho_docker
rem ping thay cho timeout: timeout khong cho khi dau vao bi chuyen huong (chay tu script khac)
ping -n 4 127.0.0.1 >nul
docker info >nul 2>&1 && goto docker_san
set /a dem+=1
if %dem% geq 60 (
  echo Docker Desktop chua san sang sau 3 phut. Hay mo Docker Desktop roi chay lai file nay.
  pause
  goto :eof
)
goto cho_docker

:docker_san
if /i "%~1"=="/capnhat" (
  docker compose up -d --build
) else (
  docker compose up -d
)
if errorlevel 1 (
  pause
  goto :eof
)

rem Cho backend khoi dong xong (toi da ~2 phut)
set /a dem=0
:cho_may_chu
powershell -NoProfile -Command "try { Invoke-RestMethod -TimeoutSec 3 %DIA_CHI%/api/cau-hinh | Out-Null; exit 0 } catch { exit 1 }" >nul 2>&1 && goto xong
set /a dem+=1
if %dem% geq 40 (
  echo May chu chua len. Xem log: docker compose logs backend
  pause
  goto :eof
)
ping -n 3 127.0.0.1 >nul
goto cho_may_chu

:xong
echo Phong kham dang chay tai %DIA_CHI%
start "" %DIA_CHI%
