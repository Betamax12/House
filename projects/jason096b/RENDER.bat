@echo off
cd /d "%~dp0"
echo ===== Jason vs SCP-096: The Rematch - Blender render on your GPU, then glow + captions + sound =====
set "LAST=2239"
set "NAME=jason096b"
where ffmpeg >nul 2>nul || (echo ffmpeg is missing. Open Command Prompt and run: winget install ffmpeg   then run this again. & pause & exit /b)
set "BL="
for /d %%D in ("C:\Program Files\Blender Foundation\*") do if exist "%%~D\blender.exe" set "BL=%%~D\blender.exe"
if exist "C:\Blender\blender.exe" set "BL=C:\Blender\blender.exe"
if not defined BL for /f "delims=" %%B in ('where blender 2^>nul') do set "BL=%%B"
if not defined BL (echo Could not find Blender. Install it from blender.org, then run this again. & pause & exit /b)
echo Using Blender: "%BL%"
if not exist data\frames.json (echo data\frames.json is missing - run: python story.py   then run this again. & pause & exit /b)
echo Step 1/2: rendering frames 0-%LAST% at 1080x1920. Safe to stop and re-run: it resumes where it left off.
"%BL%" -b -P scene3d.py -- --data data --chars data3d/chars --out frames --aspect 9:16 --scale 1.0 --engine EEVEE --samples 16 --frames 0-%LAST% --resume
if not exist frames\f%LAST%.jpg (echo. & echo RENDER STOPPED EARLY - screenshot the error above. Re-running this file resumes. & pause & exit /b)
if not exist Rendered mkdir Rendered
set "OUT=Rendered\%NAME%.mp4"
set /a N=1
:find
if not exist "%OUT%" goto go
set /a N+=1
set "OUT=Rendered\%NAME%_v%N%.mp4"
goto find
:go
echo Step 2/2: glow, captions and sound -^> %OUT%
ffmpeg -y -framerate 30 -i frames\f%%04d.jpg -i audio\mix.wav -filter_complex "[0:v]scale=1080:1920,format=gbrp,split[a][b];[b]curves=all='0/0 0.5/0 1/1',gblur=sigma=20[g];[a][g]blend=all_mode=screen:all_opacity=0.4,format=yuv420p,vignette=angle=PI/5,ass=captions.ass:fontsdir=../../tools/fonts[v]" -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 18 -c:a aac -b:a 192k -shortest -movflags +faststart "%OUT%"
echo.
echo Done: %OUT%
pause
