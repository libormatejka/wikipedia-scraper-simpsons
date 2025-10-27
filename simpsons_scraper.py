#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Stažení dílů Simpsonových z Wikipedie
"""

import requests
from bs4 import BeautifulSoup
import json
import re


def stahnout_dily_simpsonu():
    """Stáhne všechny díly Simpsonových s názvy a daty"""
    
    # URL hlavní stránky se seznamem dílů
    url = "https://cs.wikipedia.org/wiki/Seznam_d%C3%ADl%C5%AF_seri%C3%A1lu_Simpsonovi"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    print("📥 Stahuji seznam dílů Simpsonových...")
    
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Najdi všechny tabulky s díly
    tabulky = soup.find_all('table', {'class': 'wikitable'})
    
    vsechny_dily = []
    
    for tabulka in tabulky:
        radky = tabulka.find_all('tr')
        
        for radek in radky[1:]:  # Přeskoč hlavičku
            bunky = radek.find_all(['td', 'th'])
            
            if len(bunky) >= 3:
                # Extrahuj data
                cislo = bunky[0].get_text(strip=True)
                nazev = bunky[1].get_text(strip=True)
                datum = bunky[2].get_text(strip=True) if len(bunky) > 2 else ""
                
                if nazev and nazev != 'Název':  # Přeskoč hlavičky
                    dil = {
                        'cislo': cislo,
                        'nazev': nazev,
                        'datum': datum
                    }
                    vsechny_dily.append(dil)
    
    print(f"✓ Staženo {len(vsechny_dily)} dílů")
    
    # Ulož do JSON
    with open('simpsons_dily.json', 'w', encoding='utf-8') as f:
        json.dump(vsechny_dily, f, ensure_ascii=False, indent=2)
    
    print("✓ Uloženo do: simpsons_dily.json")
    
    # Vypiš prvních 10
    print("\nPrvních 10 dílů:")
    for dil in vsechny_dily[:10]:
        print(f"  {dil['cislo']} - {dil['nazev']} ({dil['datum']})")
    
    return vsechny_dily


def stahnout_jeden_dil(nazev_stranky):
    """Stáhne detail jednoho dílu"""
    
    url = f"https://cs.wikipedia.org/wiki/{nazev_stranky.replace(' ', '_')}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    print(f"📥 Stahuji: {nazev_stranky}...")
    
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Získej název
    nadpis = soup.find('h1', {'class': 'firstHeading'})
    nazev = nadpis.get_text() if nadpis else nazev_stranky
    
    # Získej infobox
    infobox = soup.find('table', {'class': 'infobox'})
    info = {}
    
    if infobox:
        radky = infobox.find_all('tr')
        for radek in radky:
            th = radek.find('th')
            td = radek.find('td')
            if th and td:
                klic = th.get_text(strip=True)
                hodnota = td.get_text(strip=True)
                info[klic] = hodnota
    
    # Získej obsah
    obsah_div = soup.find('div', {'id': 'mw-content-text'})
    odstavce = obsah_div.find_all('p') if obsah_div else []
    text = '\n\n'.join([p.get_text(strip=True) for p in odstavce if p.get_text(strip=True)])
    
    dil_data = {
        'nazev': nazev,
        'url': url,
        'infobox': info,
        'text': text
    }
    
    print(f"✓ Staženo")
    
    return dil_data


if __name__ == "__main__":
    
    print("=" * 60)
    print("STAHOVÁNÍ DÍLŮ SIMPSONOVÝCH")
    print("=" * 60)
    print()
    
    # 1. Stáhni seznam všech dílů
    vsechny_dily = stahnout_dily_simpsonu()
    
    print("\n" + "=" * 60)
    print("PŘÍKLAD: Stažení jednoho konkrétního dílu")
    print("=" * 60)
    print()
    
    # 2. Stáhni detail jednoho dílu
    dil_detail = stahnout_jeden_dil("Vánoce u Simpsonových")
    
    # Ulož detail
    with open('vanocni_dil_detail.json', 'w', encoding='utf-8') as f:
        json.dump(dil_detail, f, ensure_ascii=False, indent=2)
    
    print("\n📁 VÝSTUPNÍ SOUBORY:")
    print("  - simpsons_dily.json (všechny díly)")
    print("  - vanocni_dil_detail.json (detail jednoho dílu)")
