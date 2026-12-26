@echo off
setlocal
title GivreOS 8.0
cd /d "%~dp0"
set "N=givreos-8.0-amd64.iso"
set "U=https://raw.githubusercontent.com/castelog836-art/givreos/main/ISO%%20COMPILED"
set "H=4fbf10cb0861ba93a9de79cf44c549f75237d99ec3c5a8f5cf3892204e988f86"
if exist "%N%" goto verif
echo GivreOS 8.0 : telechargement et assemblage de l'ISO (8,8 Go, 17,7 Go libres necessaires)
echo.
for %%P in (01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 66 67 68 69 70 71 72 73 74 75 76 77 78 79 80 81 82 83 84 85 86 87 88 89 90) do (
  if not exist "%N%.part%%P" (
    echo Morceau %%P sur 90...
    curl.exe -fL --retry 5 -o "%N%.part%%P.tmp" "%U%/%N%.part%%P" || goto erreur
    ren "%N%.part%%P.tmp" "%N%.part%%P" || goto erreur
  )
)
echo Assemblage...
copy /b "%N%.part01"+"%N%.part02"+"%N%.part03"+"%N%.part04"+"%N%.part05"+"%N%.part06"+"%N%.part07"+"%N%.part08"+"%N%.part09"+"%N%.part10"+"%N%.part11"+"%N%.part12"+"%N%.part13"+"%N%.part14"+"%N%.part15"+"%N%.part16"+"%N%.part17"+"%N%.part18"+"%N%.part19"+"%N%.part20"+"%N%.part21"+"%N%.part22"+"%N%.part23"+"%N%.part24"+"%N%.part25"+"%N%.part26"+"%N%.part27"+"%N%.part28"+"%N%.part29"+"%N%.part30"+"%N%.part31"+"%N%.part32"+"%N%.part33"+"%N%.part34"+"%N%.part35"+"%N%.part36"+"%N%.part37"+"%N%.part38"+"%N%.part39"+"%N%.part40"+"%N%.part41"+"%N%.part42"+"%N%.part43"+"%N%.part44"+"%N%.part45"+"%N%.part46"+"%N%.part47"+"%N%.part48"+"%N%.part49"+"%N%.part50"+"%N%.part51"+"%N%.part52"+"%N%.part53"+"%N%.part54"+"%N%.part55"+"%N%.part56"+"%N%.part57"+"%N%.part58"+"%N%.part59"+"%N%.part60"+"%N%.part61"+"%N%.part62"+"%N%.part63"+"%N%.part64"+"%N%.part65"+"%N%.part66"+"%N%.part67"+"%N%.part68"+"%N%.part69"+"%N%.part70"+"%N%.part71"+"%N%.part72"+"%N%.part73"+"%N%.part74"+"%N%.part75"+"%N%.part76"+"%N%.part77"+"%N%.part78"+"%N%.part79"+"%N%.part80"+"%N%.part81"+"%N%.part82"+"%N%.part83"+"%N%.part84"+"%N%.part85"+"%N%.part86"+"%N%.part87"+"%N%.part88"+"%N%.part89"+"%N%.part90" "%N%" >nul || goto erreur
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
