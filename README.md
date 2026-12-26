# Citabl : mode d'emploi

Le site se met à jour **tout seul** : à chaque modification sur GitHub, il est régénéré et publié sur citabl.fr en une à deux minutes.

## Ajouter ou modifier une startup (sans rien installer)
1. Sur GitHub, ouvrez `startups.csv`, cliquez sur le crayon (« Edit »).
2. Ajoutez une ligne par startup, en respectant les colonnes, séparées par `;`.
3. Cliquez sur « Commit changes ». C'est tout.

Pour un gros import, ouvrez le fichier dans Excel ou Google Sheets, puis déposez la nouvelle version (« Add file » › « Upload files »).
`startups-exemple.csv` contient 15 fiches fictives pour voir le format.

## Réglages (en haut de `build.py`)
- `PRICE` (39 € HT, à vie) et `PRICE_MODIF` (9 € HT par modification).
- `STRIPE_LINK` et `STRIPE_LINK_MODIF` : vos liens de paiement Stripe. Pour une offre payante, le formulaire redirige vers le bon paiement ; le nom, le site et la description sont saisis sur la page Stripe et se lisent dans le détail du paiement.
- `FORM_ACTION` : adresse d'un service de formulaire (ex. Formspree). Ne sert qu'à la fiche gratuite. Vide = la demande part par email vers `CONTACT_EMAIL`.
- `CONTACT_EMAIL`, `SITE_URL`, `DEMO`.

## Colonnes de startups.csv
| Colonne | Exemple | Conseil |
|---|---|---|
| nom | Vigilynx | |
| domaine | Défense & dual | Toujours écrit de la même façon |
| sous_categorie | Lutte anti-drones | Crée une question « Quelles startups travaillent sur… » |
| resume | Vigilynx conçoit des capteurs… | **Une phrase factuelle** « [Nom] + verbe + quoi + pour qui ». C'est la phrase que les IA reprennent. |
| description | 1 à 3 phrases | |
| ville, region | Lille ; Hauts-de-France | |
| annee_creation | 2024 | |
| fondateurs | Claire Martin, Hugo Bernard | séparés par des virgules |
| effectif | 11-50 | |
| financement | Amorçage de 2,5 M€ (2025) | toujours avec l'année |
| site, linkedin | https://… | |
| siren | 123456789 | |
| mots_cles | radar, détection de drones | séparés par des virgules |
| clients_references | | |
| verifiee | oui / non | « oui » = fiche payante validée |
| date_maj | 2026-12-15 | format AAAA-MM-JJ |
| sources | Communiqué (2025) | |

## En local (facultatif)
`python3 build.py` génère le site dans `docs/`.
