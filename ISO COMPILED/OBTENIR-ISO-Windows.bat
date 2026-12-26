@echo off
setlocal
title GivreOS 3.1
cd /d "%~dp0"
set "N=givreos-3.1-amd64.iso"
set "U=https://raw.githubusercontent.com/castelog836-art/givreos/main/ISO%%20COMPILED"
set "H=789480d4d5f132d1c749a2749fc6fbe14b1368c5b36118bcee466b8c7f290fef"
if exist "%N%" goto verif
echo GivreOS 3.1 : telechargement et assemblage de l'ISO (3,6 Go, 7,2 Go libres necessaires)
echo.
for %%P in (01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37) do (
  if not exist "%N%.part%%P" (
    echo Morceau %%P sur 37...
    curl.exe -fL --retry 5 -o "%N%.part%%P.tmp" "%U%/%N%.part%%P" || goto erreur
    ren "%N%.part%%P.tmp" "%N%.part%%P" || goto erreur
  )
)
echo Assemblage...
copy /b "%N%.part01"+"%N%.part02"+"%N%.part03"+"%N%.part04"+"%N%.part05"+"%N%.part06"+"%N%.part07"+"%N%.part08"+"%N%.part09"+"%N%.part10"+"%N%.part11"+"%N%.part12"+"%N%.part13"+"%N%.part14"+"%N%.part15"+"%N%.part16"+"%N%.part17"+"%N%.part18"+"%N%.part19"+"%N%.part20"+"%N%.part21"+"%N%.part22"+"%N%.part23"+"%N%.part24"+"%N%.part25"+"%N%.part26"+"%N%.part27"+"%N%.part28"+"%N%.part29"+"%N%.part30"+"%N%.part31"+"%N%.part32"+"%N%.part33"+"%N%.part34"+"%N%.part35"+"%N%.part36"+"%N%.part37" "%N%" >nul || goto erreur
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
