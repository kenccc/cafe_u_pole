# Café U Pole - Digitální objednávkový systém

Tento projekt je webová aplikace pro kavárnu **"U Pole"**, která umožňuje zákazníkům zadávat objednávky přímo z jejich stolů a zaměstnancům spravovat tyto objednávky efektivně. Aplikace je postavena na frameworku **Django** a je kompletně připravena k běhu v **Dockeru**.

---

## Funkce

### Zákaznická část
- Každý stůl má vlastní stránku s unikátním QR kódem.
- Zákazníci mohou vybírat nápoje a jejich typy (např. `Tea - Green`, `Coffee - Latte`).
- Objednávky se okamžitě ukládají do systému a jsou synchronizovány s dashboardem pro zaměstnance.
- Zákazníci vidí své objednávky a jejich stav (`CREATED`, `ACCEPTED`, `COMPLETED`, `MISSED`, `REJECTED`, `LATE`).

### Zaměstnanecká část
- Přístupná pouze po přihlášení.
- Zobrazuje všechny objednávky ze všech stolů.
- U každé nové objednávky se zobrazují tlačítka:
  - `Accept` – přijetí objednávky
  - `Reject` – odmítnutí objednávky
  - `Complete` – dokončení objednávky (po přijetí)
- Objednávky se automaticky označí jako `MISSED` pokud nejsou přijaty do 10 minut od vytvoření.
- Objednávky se automaticky označí jako `LATE` pokud nejsou dokončeny do 15 minut od přijetí.

---

## Technické detaily

- **Framework:** Django 6.x
- **Databáze:** SQLite (default), lze nahradit PostgreSQL nebo MySQL
- **Frontend:** Standardní HTML, CSS a JS (bez externích knihoven)
- **QR kód:** Použití knihovny `django-qr-code`
- **Docker:** Kompletní vývojové prostředí spustitelné na jakémkoliv PC
- **Synchronizace:** Dynamické načítání objednávek pro zákazníky i zaměstnance pomocí AJAX (fetch API)

---

## Instalace a spuštění projektu

1. **Klonujte repozitář a přejděte do složky projektu**

   git clone <URL_REPOZITÁŘE>  
   cd cafe_u_pole

2. **Sestavte a spusťte Docker kontejnery**

   docker-compose build  
   docker-compose up -d

   > Po tomto kroku by měl být Django server dostupný na `http://localhost:8000/`.

3. **Vytvořte superuživatele pro přístup do zaměstnanecké části**

   docker-compose run web python manage.py createsuperuser

   > Budete vyzváni k zadání username, email a password. Tento účet použijete k přihlášení do dashboardu zaměstnanců.

4. **Přístup k aplikaci**

   - Zákazníci: `http://localhost:8000/table/<cislo_stolu>/`  
     Nahraďte `<cislo_stolu>` číslem stolu, např. `1`.
   - Zaměstnanci: `http://localhost:8000/staff/`  

5. **Spuštění testů (volitelné)**

   docker-compose run web python manage.py test orders

   > Testy ověřují automatické změny stavů objednávek (`MISSED`, `LATE`), funkčnost tlačítek `Accept`, `Reject`, `Complete` a synchronizaci mezi zákazníkem a zaměstnancem.

6. **Zastavení Docker kontejnerů**

   docker-compose down




