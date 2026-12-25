@echo off
setlocal
title GivreOS 1.1
cd /d "%~dp0"
set "N=givreos-1.1-amd64.iso"
set "U=https://raw.githubusercontent.com/castelog836-art/givreos/main/ISO%%20COMPILED"
set "H=32508ff18bb19e31cd513b345ddceb0046a0406ca267589069fb6de3819a2122"
if exist "%N%" goto verif
echo GivreOS 1.1 : telechargement et assemblage de l'ISO (1 Go, 2,2 Go libres necessaires)
echo.
for %%P in (01 02 03 04 05 06 07 08 09 10 11) do (
  if not exist "%N%.part%%P" (
    echo Morceau %%P sur 11...
    curl.exe -fL --retry 5 -o "%N%.part%%P.tmp" "%U%/%N%.part%%P" || goto erreur
    ren "%N%.part%%P.tmp" "%N%.part%%P" || goto erreur
  )
)
echo Assemblage...
copy /b "%N%.part01"+"%N%.part02"+"%N%.part03"+"%N%.part04"+"%N%.part05"+"%N%.part06"+"%N%.part07"+"%N%.part08"+"%N%.part09"+"%N%.part10"+"%N%.part11" "%N%" >nul || goto erreur
:verif
echo Verification...
certutil -hashfile "%N%" SHA256 | findstr /i "%H%" >nul || goto abime
echo.
echo C'est pret : %CD%\%N%
echo Tu peux maintenant supprimer les fichiers .part
pause
exit /b 0
:abime
echo.
echo L'ISO est incomplete ou abimee. Supprime "%N%" et les fichiers .part, puis relance.
pause
exit /b 1
:erreur
echo.
echo Echec. Verifie ta connexion et la place libre, puis relance : ce qui est deja recu est garde.
pause
exit /b 1
