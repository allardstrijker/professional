# Professional

Dit is de automatisch gesynchroniseerde openbare kopie van [allardstrijker/website](https://github.com/allardstrijker/website). De website is beschikbaar via https://allardstrijker.github.io/professional/.

## Inhoud bewerken

Bewerk pagina's, afbeeldingen, navigatie en vormgeving in Website, op branch main. Ook de bewerklinks in Professional verwijzen naar Website. Professional is de publicatiekopie; directe wijzigingen aan de gekopieerde bestanden worden bij de volgende synchronisatie vervangen (de Git geschiedenis blijft behouden).

## Synchronisatie en publicatie

De workflow Synchroniseer Website en publiceer Professional controleert de bron twee keer per uur, op minuut 17 en 47, en is handmatig te starten bij Actions. Wijzigingen worden zonder een persoonlijk toegangstoken opgehaald, gecontroleerd en naar dit repository gekopieerd. Alleen Professional heeft de synchronisatieworkflow en publicatiecontrole. SYNC_STATUS.json vermeldt het overgenomen broncommit en de maand van de laatste periodieke controle. Bij fouten wordt de vorige publicatie behouden voor zover de publicatie nog niet is uitgevoerd; controleer de workflowlog.

Het CNAME-bestand van Website wordt niet gekopieerd. De oorspronkelijke website behoudt het eigen domein www.allardstrijker.nl. Professional gebruikt de standaard GitHub Pages URL. De 404-pagina wordt aangepast aan het projectpad. Alle gewone sitebestanden, inclusief Markdownpagina's en afbeeldingen, worden overgenomen.
