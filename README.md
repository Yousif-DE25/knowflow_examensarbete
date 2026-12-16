# knowflow_examensarbete

En kunskapsassistent som svarar på frågor om ett påhittat företags interna dokument, med källhänvisning.

## Frågeställning
Hur påverkar valet av chunkings strategi träffsäkerheten i en RAG-lösning för interna företagsdokument?

## Krav
- Läsa in PDF-, Word- och Markdown-filer
- Uppdatera indexet när filer läggs till, ändras eller tas bort
- Svara på frågor med källhänvisning
- Säga till när svaret saknas i dokumenten
- Jämföra två chunkings strategier

## Avgränsningar
 All data är påhittad. Alltså Ingen inloggning, behörighetsstyrning eller integration mot externa system.

## Kom igång
    git clone <https://github.com/Yousif-DE25/knowflow_examensarbete.git>
    cd knowflow_examensarbete
    uv sync
