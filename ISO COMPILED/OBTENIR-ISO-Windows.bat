@echo off
setlocal
title GivreOS 2.0
cd /d "%~dp0"
set "N=givreos-2.0-amd64.iso"
set "U=https://raw.githubusercontent.com/castelog836-art/givreos/main/ISO%%20COMPILED"
set "H=ff30c06063949456502145de51e914dd14eccc8eff322c37c80b12f4c6ad77ae"
if exist "%N%" goto verif
echo GivreOS 2.0 : telechargement et assemblage de l'ISO (1,4 Go, 2,8 Go libres necessaires)
echo.
for %%P in (01 02 03 04 05 06 07 08 09 10 11 12 13 14) do (
  if not exist "%N%.part%%P" (
    echo Morceau %%P sur 14...
    curl.exe -fL --retry 5 -o "%N%.part%%P.tmp" "%U%/%N%.part%%P" || goto erreur
    ren "%N%.part%%P.tmp" "%N%.part%%P" || goto erreur
  )
)
echo Assemblage...
copy /b "%N%.part01"+"%N%.part02"+"%N%.part03"+"%N%.part04"+"%N%.part05"+"%N%.part06"+"%N%.part07"+"%N%.part08"+"%N%.part09"+"%N%.part10"+"%N%.part11"+"%N%.part12"+"%N%.part13"+"%N%.part14" "%N%" >nul || goto erreur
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
