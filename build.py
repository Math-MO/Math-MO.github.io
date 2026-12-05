#!/usr/bin/env python3
"""Builds the studio site into this folder: `python3 build.py`.

Standard library only. The file reads top to bottom:
  1. SITE    the one block to edit when the studio name, tagline, e-mail or address changes
  2. words   the interface texts, in every language
  3. GAMES   one entry per game: adding a game is one entry here, its images, and a rebuild
  4. pages   the studio pages (home, studio, press, legal...)
  5. engine  layout, helpers, and the files written
"""
import hashlib
import html
import json
import os
import posixpath
import re
import struct

ROOT = os.path.dirname(os.path.abspath(__file__))


def L(en, fr):
    """A text in both languages."""
    return {'en': en, 'fr': fr}


# =====================================================================================
# 1. SITE: the single config block
# =====================================================================================
SITE = {
    'name': 'Isula Games',                      # working name of the studio: change it here only
    'tagline': L('Small handcrafted mobile games', 'Petits jeux mobiles faits main'),
    'email': 'matheo.riba2a@gmail.com',
    'base_url': 'https://math-mo.github.io/',   # with the final slash
    'publisher': 'Mathéo Riba',
    'publisher_role': L('independent developer', 'développeur indépendant'),
    'country': L('France', 'France'),
    'host': L('GitHub Pages, GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA',
              'GitHub Pages, GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis'),
    'legal_date': (2026, 12, 5),                # printed on the legal pages
    'languages': ('en', 'fr'),                  # the first one lives at /, the others under /<code>/
    'theme_colour': '#0e2f3a',
}

MONTHS = {
    'en': ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
           'November', 'December'),
    'fr': ('janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre',
           'novembre', 'décembre'),
}
LANGUAGE_NAMES = {'en': 'English', 'fr': 'Français'}
OG_LOCALES = {'en': 'en_GB', 'fr': 'fr_FR'}

# =====================================================================================
# 2. Words of the interface
# =====================================================================================
UI = {
    'skip': L('Skip to content', 'Aller au contenu'),
    'home': L('Home', 'Accueil'),
    'games': L('Games', 'Jeux'),
    'studio': L('Studio', 'Studio'),
    'press': L('Press', 'Presse'),
    'press_kit': L('Press kit', 'Kit presse'),
    'contact': L('Contact', 'Contact'),
    'main_nav': L('Main menu', 'Menu principal'),
    'breadcrumb': L('Breadcrumb', 'Fil d’Ariane'),
    'language': L('Language', 'Langue'),
    'legal': L('Legal', 'Légal'),
    'site_privacy': L('Site privacy', 'Confidentialité du site'),
    'terms': L('Terms of use', 'Conditions d’utilisation'),
    'legal_notice': L('Legal notice', 'Mentions légales'),
    'support': L('Support', 'Assistance'),
    'privacy_policy': L('Privacy policy', 'Politique de confidentialité'),
    'no_tracking': L('No cookies, no trackers, no sign-up.', 'Ni cookies, ni traceurs, ni inscription.'),
    'trademarks': L('Apple, iPhone, iPad and App Store are trademarks of Apple Inc.',
                    'Apple, iPhone, iPad et App Store sont des marques d’Apple Inc.'),
    'published_by': L('Games published by {publisher}, {role}, {country}.',
                      'Jeux édités par {publisher}, {role}, {country}.'),
    'updated': L('Last updated: {date}', 'Dernière mise à jour : {date}'),
    'view_game': L('View the game', 'Voir le jeu'),
    'visit_site': L('Visit its site', 'Voir son site'),
    'external': L('(external site)', '(site externe)'),
    'write_us': L('Write to {email}', 'Écrire à {email}'),
    'download': L('Download', 'Télécharger'),
    'status': {
        'soon': L('Coming soon', 'Bientôt disponible'),
        'dev': L('In development', 'En développement'),
    },
    'facts': {
        'developer': L('Developer', 'Développeur'),
        'platforms': L('Platforms', 'Plateformes'),
        'release': L('Release', 'Sortie'),
        'price': L('Price', 'Prix'),
        'languages': L('Languages', 'Langues'),
        'genre': L('Genre', 'Genre'),
        'website': L('Website', 'Site'),
        'contact': L('Contact', 'Contact'),
        'bundle': L('Bundle ID', 'Identifiant de l’app'),
    },
}

# =====================================================================================
# 3. GAMES: one entry per game
# =====================================================================================
# Texts go through `rich`: [label](target) makes a link (a site path such as /games/junkpaws/, a full URL,
# or mailto:), **bold** makes bold, {email} {publisher} {studio} {date} are filled from SITE, and
# {p:4.99} prints a price in euros the way the language writes it.
#
# A game with 'pages': True gets its own page, support page and privacy policy from the fields below
# (images are looked up in assets/games/<slug>/, made by tools/make_assets.py).
# A game with 'link' is only listed, with a typographic card that points to its own site.
GAMES = [
    {
        'slug': 'junkpaws',
        'name': 'Junkpaws',
        'pages': True,
        'featured': True,
        'bundle_id': 'com.junkpaws.game',
        'status': 'soon',
        'status_text': L('Coming soon on the App Store', 'Bientôt sur l’App Store'),
        'platforms': L('iPhone', 'iPhone'),
        'genre': L('Puzzle (sorting)', 'Casse-tête (tri)'),
        'languages': L('English and French', 'Français et anglais'),
        'price': L('Free, with ads and optional in-app purchases',
                   'Gratuit, avec publicités et achats intégrés facultatifs'),
        'tagline': L('Sort the heap. Fill the bins. Keep the tray clear.',
                     'Trie le tas. Remplis les bennes. Garde l’établi dégagé.'),
        'pitch': L('A free sorting puzzle for iPhone: pick the right objects out of a junk heap and '
                   'send them to the bins that ask for them, before your tray fills up.',
                   'Un casse-tête de tri gratuit pour iPhone : sors les bons objets d’un tas de '
                   'bric-à-brac et envoie-les dans les bennes qui les demandent, avant que ton établi soit plein.'),
        'card_text': L('A junk heap, three bins and a raccoon who knows where everything goes.',
                       'Un tas de bric-à-brac, trois bennes et un raton laveur qui sait où tout se range.'),
        'long': [
            L('Junkpaws is a sorting puzzle with a raccoon as your guide. Every level starts with a heap of '
              'objects and three open bins, each asking for one kind of object. Tap a piece the bins ask for and '
              'it goes in. Pieces that no bin wants wait on a tray of six slots, and when the tray is full the '
              'level is lost.',
              'Junkpaws est un casse-tête de tri guidé par un raton laveur. Chaque niveau commence par un tas '
              'd’objets et trois bennes ouvertes, qui demandent chacune une sorte d’objet. Touche une pièce que '
              'les bennes demandent et elle y part. Les pièces dont aucune benne ne veut attendent sur un établi '
              'de six cases, et quand l’établi est plein le niveau est perdu.'),
            L('There are 30 families of objects and six places unlocked in turn (The Scrapyard, The Harbor, '
              'The Farm, The Garage, The Beach and The Mountain), each with its own objects. Three boosters help '
              'in a tight spot: the magnet pulls three wanted pieces out of the heap, undo sends the last piece '
              'back, and the extra slot opens a seventh place on the tray.',
              'Il y a 30 familles d’objets et six lieux débloqués tour à tour (La casse, Le port, La ferme, '
              'L’atelier, La plage et La montagne), chacun avec ses objets. Trois boosters dépannent quand ça '
              'coince : l’aimant sort du tas trois pièces demandées, le retour renvoie la dernière pièce, et la '
              'case en plus ouvre une septième place sur l’établi.'),
            L('Around the levels: combos and a frenzy mode, express bins on a timer, a hidden golden object in '
              'every level, mystery gifts, hard levels and bonus levels, daily quests, trophies, and a daily '
              'reward with a day streak. You can pinch to zoom and drag to move around the heap.',
              'Autour des niveaux : des combos et un mode frénésie, des bennes express chronométrées, un objet '
              'doré caché dans chaque niveau, des cadeaux mystère, des niveaux difficiles et des niveaux bonus, '
              'des défis du jour, des trophées, et une récompense quotidienne avec une série de jours. On peut '
              'écarter deux doigts pour zoomer et glisser pour se déplacer sur le tas.'),
            L('Junkpaws is free, in English and French. It is financed by ads (optional rewarded videos, and '
              'full-screen ads between levels from level 6) and offers optional in-app purchases. No account is '
              'needed: progress is saved on the device.',
              'Junkpaws est gratuit, en français et en anglais. Il est financé par la publicité (vidéos '
              'récompensées facultatives, et publicités plein écran entre les niveaux à partir du niveau 6) et '
              'propose des achats intégrés facultatifs. Aucun compte n’est nécessaire : la progression est '
              'enregistrée sur l’appareil.'),
        ],
        # Colours of its pages and cards: the warm wood, cream and red of the game.
        'theme': {'bg': '#4a2713', 'bg-deep': '#33190b', 'panel': '#fff4da', 'panel-edge': '#e8cf9d',
                  'ink': '#3a1e0e', 'soft': '#6b4a33', 'accent': '#b92d23', 'action': '#2f7d1f',
                  'gold': '#ffc145', 'cover': 'radial-gradient(circle at 50% 60%, #ffd35a 0%, #f79a1f 55%, '
                                              '#e9731a 100%)'},
        'mascot': 'raccoon-wave',               # cut-out character of the hero and cards
        'support_mascot': 'raccoon-think',      # on the support page
        'help_mascot': 'raccoon-thumb',         # next to the support and privacy links
        'hero_poster': 'place-scrapyard',
        'hero_shots': L(['en-home', 'en-level'], ['fr-home', 'fr-level']),
        'art_alt': {
            'icon': L('Junkpaws app icon: a raccoon cheering in a blue recycling bin',
                      'Icône de Junkpaws : un raton laveur qui jubile dans une benne de tri bleue'),
            'mascot': L('The Junkpaws raccoon in overalls, waving hello',
                        'Le raton laveur de Junkpaws en salopette, qui fait bonjour'),
            'poster': L('Illustration: the raccoon sitting on a stack of tyres in the scrapyard',
                        'Illustration : le raton laveur assis sur une pile de pneus dans la casse'),
            'support_mascot': L('The raccoon thinking, a paw on his chin',
                                'Le raton laveur qui réfléchit, une patte au menton'),
        },
        'shots': {
            'en': [
                ('en-home', 'The home screen', 'Junkpaws home screen: the raccoon on the harbor quay under the '
                                               'wooden Junkpaws sign, with a Level 5 button'),
                ('en-level', 'A heap, three bins, one tray', 'A level: three bins asking for bottles, scrap '
                                                             'metal and cans, an empty tray, and a heap of objects'),
                ('en-won', 'Level cleared', 'The “Level 1 cleared!” panel with three stars and 266 coins'),
                ('en-places', 'Six places to unlock', 'The Places panel: The Scrapyard, The Harbor, The Farm, '
                                                      'The Garage, The Beach and The Mountain'),
                ('en-quests', 'Daily quests', 'The Daily quests panel: sort 100 items, fill 20 bins, get a 12 '
                                              'combo'),
                ('en-shop', 'The shop, with every price', 'The Shop panel: No ads, Welcome pack and four coin '
                                                          'bags with their prices in euros'),
                ('en-trophies', 'Trophies', 'The Trophies panel: sort 250 items, win 5 levels, find 3 golden '
                                            'items'),
            ],
            'fr': [
                ('fr-home', 'L’accueil', 'Écran d’accueil de Junkpaws : le raton laveur sur le quai du port, '
                                         'sous l’enseigne en bois Junkpaws, avec un bouton Niveau 5'),
                ('fr-level', 'Un tas, trois bennes, un établi', 'Un niveau : trois bennes qui demandent pneus, '
                                                                'mobilier et électronique, un établi vide et un '
                                                                'tas d’objets'),
                ('fr-frenzy', 'En pleine frénésie', 'Un niveau en cours : une benne presque pleine, une pièce '
                                                    'sur l’établi et la mention Frénésie x3'),
                ('fr-won', 'Niveau réussi', 'Le panneau « Niveau 1 réussi ! » avec trois étoiles et 263 pièces'),
                ('fr-places', 'Six lieux à débloquer', 'Le panneau Les lieux : La casse, Le port, La ferme, '
                                                       'L’atelier, La plage et La montagne'),
                ('fr-quests', 'Les défis du jour', 'Le panneau Défis du jour : trier 100 objets, remplir 20 '
                                                   'bennes, faire un combo de 12'),
                ('fr-shop', 'La boutique, avec tous les prix', 'Le panneau Boutique : Sans pubs, Pack de '
                                                               'bienvenue et quatre sacs de pièces avec leurs '
                                                               'prix en euros'),
                ('fr-beach', 'La plage', 'Un niveau à la plage : un tas d’objets sur le sable'),
                ('fr-mountain', 'La montagne', 'Un niveau à la montagne : un tas d’objets dans la neige'),
            ],
        },
        'steps': [
            (L('Read the bins', 'Regarde les bennes'),
             L('Three bins are open at a time. Each one shows the kind of object it wants, and how many.',
               'Trois bennes sont ouvertes à la fois. Chacune affiche la sorte d’objet qu’elle veut, et '
               'combien.')),
            (L('Dig through the heap', 'Fouille le tas'),
             L('Tap an object the bins ask for and it goes straight in. Something in the way? Move it first.',
               'Touche un objet que les bennes demandent : il y part aussitôt. Quelque chose gêne ? '
               'Enlève-le d’abord.')),
            (L('Mind the tray', 'Surveille l’établi'),
             L('A piece that no bin wants waits on the tray: six slots, and a seventh you can unlock. When the '
               'tray is full, the level is lost.',
               'Une pièce dont aucune benne ne veut attend sur l’établi : six cases, et une septième à '
               'débloquer. Quand l’établi est plein, le niveau est perdu.')),
        ],
        'features': [
            (L('30 families of objects', '30 familles d’objets'),
             L('Bottles, cans, toys, shoes, tools, shells… and each place brings its own.',
               'Bouteilles, canettes, jouets, chaussures, outils, coquillages… et chaque lieu apporte les '
               'siens.')),
            (L('Three boosters', 'Trois boosters'),
             L('The magnet pulls three wanted pieces out of the heap. Undo sends the last piece back. The extra '
               'slot opens a seventh place on the tray.',
               'L’aimant sort du tas trois pièces demandées. Le retour renvoie la dernière pièce. La case en '
               'plus ouvre une septième place sur l’établi.')),
            (L('Combos and frenzy', 'Combos et frénésie'),
             L('Combos to build, and a frenzy mode when things heat up.',
               'Des combos à enchaîner, et un mode frénésie quand ça chauffe.')),
            (L('Express bins', 'Bennes express'),
             L('Some bins run on a timer: fill them in time for a bonus.',
               'Certaines bennes sont chronométrées : remplis-les à temps pour un bonus.')),
            (L('A golden object', 'Un objet doré'),
             L('One golden object is hidden in every level.', 'Un objet doré est caché dans chaque niveau.')),
            (L('Mystery gifts', 'Cadeaux mystère'),
             L('A gift hides an object: clear it to open it.',
               'Un cadeau cache un objet : dégage-le pour l’ouvrir.')),
            (L('Hard and bonus levels', 'Niveaux difficiles et bonus'),
             L('Winning a hard level pays more. In a bonus level, every object pays double.',
               'Gagner un niveau difficile rapporte plus. Dans un niveau bonus, chaque objet rapporte '
               'double.')),
            (L('Daily quests and trophies', 'Défis du jour et trophées'),
             L('New quests every day, trophies to collect, and a daily reward with a day streak.',
               'De nouveaux défis chaque jour, des trophées à décrocher, et une récompense quotidienne avec '
               'une série de jours.')),
            (L('Zoom in on the heap', 'Zoome sur le tas'),
             L('Pinch with two fingers to zoom, drag to move around.',
               'Écarte deux doigts pour zoomer, glisse pour te déplacer.')),
        ],
        'places_intro': L('Six places are unlocked in turn, each with its own objects.',
                          'Six lieux se débloquent tour à tour, chacun avec ses objets.'),
        'places': [
            ('place-scrapyard', L('The Scrapyard', 'La casse'),
             L('The raccoon sitting on a stack of tyres among scrap, a rusty car and an old television',
               'Le raton laveur assis sur une pile de pneus, entre ferraille, voiture rouillée et vieille télé')),
            ('place-harbor', L('The Harbor', 'Le port'),
             L('The raccoon looking through a spyglass on a crate, in front of cranes, containers and a boat',
               'Le raton laveur à la longue-vue sur une caisse, devant des grues, des conteneurs et un bateau')),
            ('place-farm', L('The Farm', 'La ferme'),
             L('The raccoon driving an old red tractor in front of a barn',
               'Le raton laveur au volant d’un vieux tracteur rouge, devant une grange')),
            ('place-garage', L('The Garage', 'L’atelier'),
             L('The raccoon holding a big spanner in a workshop, a car on the lift behind him',
               'Le raton laveur avec une grande clé dans un atelier, une voiture sur le pont derrière lui')),
            ('place-beach', L('The Beach', 'La plage'),
             L('The raccoon in sunglasses building a sandcastle on the beach',
               'Le raton laveur en lunettes de soleil qui construit un château de sable sur la plage')),
            ('place-mountain', L('The Mountain', 'La montagne'),
             L('The raccoon in a red scarf sledging down a snowy slope',
               'Le raton laveur en écharpe rouge qui dévale une pente enneigée en luge')),
        ],
        'money_intro': L('Everything the game can cost, before you download it.',
                         'Tout ce que le jeu peut coûter, avant de le télécharger.'),
        'money': [
            (L('The game', 'Le jeu'), L('Free to download and to play.', 'Gratuit à télécharger et à jouer.')),
            (L('Ads', 'Publicités'),
             L('The game is financed by ads. Rewarded videos are optional: you choose to watch one. Full-screen '
               'ads are shown between levels from level 6.',
               'Le jeu est financé par la publicité. Les vidéos récompensées sont facultatives : c’est toi qui '
               'choisis d’en regarder une. Des publicités plein écran s’affichent entre les niveaux à partir du '
               'niveau 6.')),
            (L('No Ads', 'Sans pubs'),
             L('**{p:4.99}**, optional. Removes the ads between levels and lets the game run offline.',
               '**{p:4.99}**, facultatif. Retire les publicités entre les niveaux et permet de jouer sans '
               'connexion.')),
            (L('Welcome Pack', 'Pack de bienvenue'), L('**{p:1.99}**, optional.', '**{p:1.99}**, facultatif.')),
            (L('Coin bags', 'Sacs de pièces'),
             L('Four bags, from **{p:0.99}** to **{p:19.99}**, optional.',
               'Quatre sacs, de **{p:0.99}** à **{p:19.99}**, facultatifs.')),
            (L('Internet', 'Internet'),
             L('The game needs an internet connection to run, because it is financed by ads. With No Ads, it '
               'runs offline.',
               'Le jeu a besoin d’une connexion internet pour fonctionner, parce qu’il est financé par la '
               'publicité. Avec Sans pubs, il fonctionne hors connexion.')),
            (L('Your progress', 'Ta progression'),
             L('Saved on your device only, without an account. Deleting the app erases it.',
               'Enregistrée sur ton appareil uniquement, sans compte. Supprimer l’app l’efface.')),
        ],
        'money_note': L('Prices in euros, as shown in the game in France. Payment and refunds are handled by '
                        'Apple. See the [terms of use](/terms/).',
                        'Prix en euros, tels qu’affichés dans le jeu en France. Le paiement et les '
                        'remboursements sont gérés par Apple. Voir les [conditions d’utilisation](/terms/).'),
        'support_intro': L('Answers to the most common questions about Junkpaws. Something missing? '
                           '[Write to me](#contact).',
                           'Les réponses aux questions les plus courantes sur Junkpaws. Il manque quelque '
                           'chose ? [Écris-moi](#contact).'),
        'faq': [
            (L('When does Junkpaws come out?', 'Quand sort Junkpaws ?'),
             L('Junkpaws is coming soon on the App Store, for iPhone. There is no release date yet.',
               'Junkpaws arrive bientôt sur l’App Store, pour iPhone. Il n’y a pas encore de date de '
               'sortie.')),
            (L('Where is my progress saved?', 'Où est enregistrée ma progression ?'),
             L('On your device only. The game has no account, so your progress is not kept anywhere else. '
               'Deleting the app erases it, coins and boosters included.',
               'Sur ton appareil uniquement. Le jeu n’a pas de compte : ta progression n’est conservée nulle '
               'part ailleurs. Supprimer l’app l’efface, pièces et boosters compris.')),
            (L('Why does the game need an internet connection?', 'Pourquoi le jeu a-t-il besoin d’internet ?'),
             L('Junkpaws is free and financed by ads, so it needs a connection to run. If the game says '
               '“No connection”, check your Wi-Fi or mobile data, then tap Retry. Buying No Ads lets the game '
               'run offline.',
               'Junkpaws est gratuit et financé par la publicité : il lui faut une connexion pour fonctionner. '
               'Si le jeu affiche « Pas de connexion », vérifie le Wi-Fi ou les données mobiles, puis touche '
               'Réessayer. L’achat Sans pubs permet de jouer sans connexion.')),
            (L('When do ads appear?', 'Quand les publicités apparaissent-elles ?'),
             L('Full-screen ads are shown between levels from level 6. Rewarded videos are optional: you only '
               'see one when you choose to watch it.',
               'Des publicités plein écran s’affichent entre les niveaux à partir du niveau 6. Les vidéos '
               'récompensées sont facultatives : tu n’en vois une que si tu choisis de la regarder.')),
            (L('What does No Ads do?', 'Que fait l’achat Sans pubs ?'),
             L('No Ads ({p:4.99}) removes the full-screen ads between levels and lets the game run without a '
               'connection. Rewarded videos stay optional.',
               'Sans pubs ({p:4.99}) retire les publicités plein écran entre les niveaux et permet de jouer '
               'sans connexion. Les vidéos récompensées restent facultatives.')),
            (L('How do I restore my purchases?', 'Comment restaurer mes achats ?'),
             L('Open the Shop and tap “Restore purchases”. Only No Ads is restored. Coins and boosters are not: '
               'they are saved with your progress, on your device.',
               'Ouvre la Boutique et touche « Restaurer mes achats ». Seul Sans pubs est restauré. Les pièces '
               'et les boosters ne le sont pas : ils sont enregistrés avec ta progression, sur ton appareil.')),
            (L('How do I get a refund?', 'Comment obtenir un remboursement ?'),
             L('Purchases are paid to Apple, and refunds are handled by Apple: go to '
               '[reportaproblem.apple.com](https://reportaproblem.apple.com), sign in and pick the purchase. '
               'The studio cannot refund a purchase itself.',
               'Les achats sont payés à Apple, et les remboursements sont gérés par Apple : va sur '
               '[reportaproblem.apple.com](https://reportaproblem.apple.com), connecte-toi et choisis l’achat. '
               'Le studio ne peut pas rembourser un achat lui-même.')),
            (L('How do I change my choice about ads and consent?',
               'Comment changer mon choix sur les publicités et le consentement ?'),
             L('In the game, open Settings, then Ad choices. That button is shown where the law requires '
               'consent (European Economic Area, United Kingdom, Switzerland). On iPhone you can also '
               'change the tracking permission in the device’s Settings, Privacy & Security, Tracking. '
               'The [privacy policy](/games/junkpaws/privacy/) has the details; the Privacy button in Settings '
               'opens it.',
               'Dans le jeu, ouvre Réglages, puis Choix des pubs. Ce bouton s’affiche là où la loi exige un '
               'consentement (Espace économique européen, Royaume-Uni, Suisse). Sur iPhone, tu peux aussi '
               'modifier l’autorisation de suivi dans Réglages de l’appareil, Confidentialité et sécurité, '
               'Suivi. La [politique de confidentialité](/games/junkpaws/privacy/) donne le détail ; le bouton '
               'Confidentialité des Réglages l’ouvre.')),
            (L('I am stuck on a level. What can I do?', 'Je bloque sur un niveau. Que faire ?'),
             L('If an object is stuck, first remove what is on top of it: pieces that no bin wants wait on the '
               'tray. Three boosters can help: the magnet pulls three wanted pieces out of the heap, undo sends '
               'the last piece back, and the extra slot opens a seventh place on the tray. You can also pinch '
               'with two fingers to zoom and drag to move around the heap.',
               'Si un objet est coincé, enlève d’abord ce qui est posé dessus : les pièces dont aucune benne '
               'ne veut attendent sur l’établi. Trois boosters peuvent aider : l’aimant sort du tas trois '
               'pièces demandées, le retour renvoie la dernière pièce, et la case en plus ouvre une septième '
               'place sur l’établi. Tu peux aussi écarter deux doigts pour zoomer et glisser pour te déplacer '
               'sur le tas.')),
            (L('Which languages does the game speak?', 'Dans quelles langues est le jeu ?'),
             L('English and French. The game is in French on a device set to French, and in English on every '
               'other one.',
               'Français et anglais. Le jeu est en français sur un appareil réglé en français, et en anglais '
               'sur tous les autres.')),
        ],
        'support_contact': L('A bug, a question, an idea? Write to [{email}](mailto:{email}). It helps to say '
                             'which device you play on, its iOS version and what happened.',
                             'Un bug, une question, une idée ? Écris à [{email}](mailto:{email}). Indique si '
                             'possible ton appareil, sa version d’iOS et ce qui s’est passé.'),
        # The privacy policy, block by block.
        'privacy': [
            ('p', L('This game is published by {publisher}, independent developer, France. '
                    'Contact: [{email}](mailto:{email}).',
                    'Ce jeu est édité par {publisher}, développeur indépendant, France. Pour toute question : '
                    '[{email}](mailto:{email}).')),
            ('p', L('The game asks for no account, name or e-mail address. Your progress is stored on your '
                    'device only.',
                    'Le jeu ne demande ni compte, ni nom, ni adresse e-mail. Ta progression est enregistrée sur '
                    'ton appareil uniquement.')),
            ('h2', L('What is collected, and by whom', 'Ce qui est collecté, et par qui')),
            ('p', L('The game uses four outside services. Each receives technical data from your device. '
                    'Nothing is sold, and nothing is used to identify you by name.',
                    'Le jeu utilise quatre services extérieurs. Chacun reçoit des données techniques de ton '
                    'appareil. Rien n’est vendu, et rien ne sert à t’identifier par ton nom.')),
            ('table',
             [L('Service', 'Service'), L('Purpose', 'À quoi il sert'), L('What it receives', 'Ce qu’il reçoit')],
             [
                 ['Google AdMob', L('Showing ads', 'Afficher les publicités'),
                  L('Device identifier (advertising identifier only if you allow it), IP address and '
                    'approximate country or region, ads seen and tapped, performance and crash data.',
                    'Identifiant de l’appareil (identifiant publicitaire seulement si tu l’autorises), adresse '
                    'IP et pays ou région approximative, publicités vues et touchées, données de performance et '
                    'de plantage.')],
                 ['GameAnalytics', L('Measuring how the game is used, to improve it',
                                     'Mesurer l’usage du jeu pour l’améliorer'),
                  L('Device identifier, levels played, wins and losses, durations, coins earned and spent, ads '
                    'seen, purchases (product, amount), technical errors.',
                    'Identifiant de l’appareil, niveaux joués, réussites et échecs, durées, pièces gagnées et '
                    'dépensées, publicités vues, achats (produit, montant), erreurs techniques.')],
                 [L('Unity (in-app purchases)', 'Unity (achats intégrés)'),
                  L('Running the shop', 'Faire fonctionner la boutique'),
                  L('Device identifier, purchases made, technical session data.',
                    'Identifiant de l’appareil, achats effectués, données techniques de la session.')],
                 ['Apple', L('Processing payments', 'Encaisser les achats'),
                  L('Payment is handled by Apple. The game never sees your payment details.',
                    'Le paiement est traité par Apple. Le jeu ne voit jamais tes moyens de paiement.')],
             ]),
            ('h2', L('Advertising and consent', 'Publicité et consentement')),
            ('p', L('If you are in the European Economic Area, the United Kingdom or Switzerland, the game asks '
                    'for your consent at first launch, with Google’s consent form, before showing personalised '
                    'ads. You can change your mind at any time in the game: Settings, then Ad choices (the '
                    'button is shown where the law requires it).',
                    'Si tu es dans l’Espace économique européen, au Royaume-Uni ou en Suisse, le jeu te demande '
                    'ton accord au premier lancement, avec le formulaire de consentement de Google, avant '
                    'd’afficher des publicités personnalisées. Tu peux changer d’avis à tout moment dans le '
                    'jeu : Réglages, puis Choix des pubs (le bouton s’affiche là où la loi l’exige).')),
            ('p', L('On iPhone, the system also asks whether you allow tracking. If you refuse, ads are still '
                    'shown but are not personalised with your advertising identifier, and GameAnalytics does not '
                    'receive it either. You can change this in the device’s Settings, Privacy & Security, '
                    'Tracking.',
                    'Sur iPhone, le système te demande aussi si tu autorises le suivi. Si tu refuses, les '
                    'publicités restent affichées mais ne sont pas personnalisées avec ton identifiant '
                    'publicitaire, et GameAnalytics ne le reçoit pas non plus. Tu peux modifier ce choix dans '
                    'Réglages de l’appareil, Confidentialité et sécurité, Suivi.')),
            ('p', L('Google explains how it uses data here: [policies.google.com/technologies/partner-sites]'
                    '(https://policies.google.com/technologies/partner-sites).',
                    'Google explique son usage des données ici : [policies.google.com/technologies/'
                    'partner-sites](https://policies.google.com/technologies/partner-sites).')),
            ('h2', L('Legal bases', 'Bases légales')),
            ('p', L('Personalised ads and the advertising identifier: your consent, which you can withdraw as '
                    'described above. Non-personalised ads and usage statistics: the publisher’s legitimate '
                    'interest in financing a free game and improving it. Purchases: the performance of the sale '
                    'you ask for.',
                    'Publicités personnalisées et identifiant publicitaire : ton consentement, que tu peux '
                    'retirer comme indiqué plus haut. Publicités non personnalisées et statistiques d’usage : '
                    'l’intérêt légitime de l’éditeur à financer un jeu gratuit et à l’améliorer. Achats : '
                    'l’exécution de la vente que tu demandes.')),
            ('h2', L('Transfers outside Europe', 'Transferts hors d’Europe')),
            ('p', L('Google, GameAnalytics, Unity and Apple may process data in the United States and other '
                    'countries. They rely on the safeguards the GDPR provides for this, such as the European '
                    'Commission’s standard contractual clauses or the EU-U.S. Data Privacy Framework.',
                    'Google, GameAnalytics, Unity et Apple peuvent traiter des données aux États-Unis et dans '
                    'd’autres pays. Ils s’appuient pour cela sur les garanties prévues par le RGPD, comme les '
                    'clauses contractuelles types de la Commission européenne ou le cadre de protection des '
                    'données UE-États-Unis.')),
            ('h2', L('Retention', 'Durée de conservation')),
            ('p', L('Data is kept by the services above under their own rules: '
                    '[Google](https://policies.google.com/privacy), '
                    '[GameAnalytics](https://gameanalytics.com/privacy), '
                    '[Unity](https://unity.com/legal/privacy-policy), '
                    '[Apple](https://www.apple.com/legal/privacy/). '
                    'The publisher keeps no personal data on servers of its own.',
                    'Les données sont conservées par les services ci-dessus selon leurs propres règles : '
                    '[Google](https://policies.google.com/privacy), '
                    '[GameAnalytics](https://gameanalytics.com/privacy), '
                    '[Unity](https://unity.com/legal/privacy-policy), '
                    '[Apple](https://www.apple.com/legal/privacy/). '
                    'L’éditeur du jeu ne conserve aucune donnée personnelle sur ses propres serveurs.')),
            ('h2', L('Children', 'Enfants')),
            ('p', L('The game is not directed at children under 13 and does not knowingly collect their data.',
                    'Le jeu ne s’adresse pas aux enfants de moins de 13 ans et ne collecte pas sciemment leurs '
                    'données.')),
            ('h2', L('Your rights', 'Tes droits')),
            ('p', L('You can ask for access to your data, for its correction or deletion, or object to its '
                    'processing by writing to the address above; the publisher passes the request on to the '
                    'services concerned. Deleting the game erases the progress stored on your device. Resetting '
                    'the advertising identifier (Settings, Privacy & Security, Tracking, or refusing tracking) '
                    'breaks the link with past ad data. You can also contact your country’s data protection '
                    'authority (in France, the CNIL).',
                    'Tu peux demander l’accès à tes données, leur rectification ou leur effacement, ou t’opposer '
                    'à leur traitement en écrivant à l’adresse ci-dessus ; l’éditeur transmet la demande aux '
                    'services concernés. Supprimer le jeu efface la progression enregistrée sur ton appareil. '
                    'Refuser le suivi (Réglages, Confidentialité et sécurité, Suivi) coupe le lien avec les '
                    'données publicitaires passées. Tu peux aussi saisir l’autorité de protection des données de '
                    'ton pays (en France, la CNIL).')),
            ('h2', L('Changes', 'Modifications')),
            ('p', L('This page is updated when the game changes. The date at the top shows the latest version.',
                    'Cette page est mise à jour quand le jeu change. La date en haut indique la dernière '
                    'version.')),
        ],
    },
    {
        'slug': 'lanternhold',
        'name': 'Lanternhold: Kingdom Runs',
        'name_parts': ('Lanternhold', 'Kingdom Runs'),   # big word and small line of its typographic card
        'link': L('https://math-mo.github.io/lanternhold-site/en/', 'https://math-mo.github.io/lanternhold-site/'),
        'privacy_link': L('https://math-mo.github.io/lanternhold-site/en/privacy/',
                          'https://math-mo.github.io/lanternhold-site/privacy/'),
        'status': 'dev',
        'status_text': L('In development', 'En développement'),
        'platforms': L('iOS', 'iOS'),
        'card_text': L('Set out on thumb-controlled expeditions, bring back loot and grow your kingdom.',
                       'Partez en expédition au pouce, rapportez du butin et faites grandir votre royaume.'),
        'theme': {'bg': '#17193a', 'bg-deep': '#0d0f26', 'ink': '#f8ecd2', 'gold': '#f4b24a',
                  'cover': 'radial-gradient(circle at 50% 38%, #4a3a6e 0%, #23234f 38%, #111330 100%)'},
    },
]

# =====================================================================================
# 4. Studio pages
# =====================================================================================
PRINCIPLES = [
    (L('Small and handcrafted', 'Petits et faits main'),
     L('One developer, one game at a time. Each game stays small enough to be designed, built and polished by '
       'the same pair of hands.',
       'Un seul développeur, un jeu à la fois. Chaque jeu reste assez petit pour être conçu, construit et '
       'peaufiné par la même paire de mains.')),
    (L('Fair monetisation', 'Monétisation honnête'),
     L('What a game costs, which ads it shows and what its purchases do is written on its page, with prices, '
       'before you download anything. In Junkpaws, rewarded videos are your choice and one purchase removes '
       'the ads between levels.',
       'Ce qu’un jeu coûte, les publicités qu’il affiche et ce que font ses achats sont écrits sur sa page, '
       'prix compris, avant tout téléchargement. Dans Junkpaws, les vidéos récompensées sont un choix et un '
       'seul achat retire les publicités entre les niveaux.')),
    (L('No account needed', 'Pas de compte'),
     L('No sign-up, no e-mail address, no login. Your progress is saved on your device.',
       'Pas d’inscription, pas d’adresse e-mail, pas d’identifiant. La progression est enregistrée sur '
       'l’appareil.')),
    (L('Made for short sessions', 'Pensés pour les parties courtes'),
     L('Games you can pick up for a few minutes and put down again: a level fits in a break.',
       'Des jeux qu’on lance pour quelques minutes et qu’on repose : un niveau tient dans une pause.')),
]

HOME = {
    'title': L('{studio}: small handcrafted mobile games', '{studio} : petits jeux mobiles faits main'),
    'description': L('{studio} is the one-person mobile game studio of Mathéo Riba, independent developer in '
                     'France. First game: Junkpaws, a sorting puzzle for iPhone, coming soon.',
                     '{studio} est le studio de jeux mobiles de Mathéo Riba, développeur indépendant en France. '
                     'Premier jeu : Junkpaws, un casse-tête de tri pour iPhone, bientôt disponible.'),
    'eyebrow': L('Independent mobile game studio · France', 'Studio indépendant de jeux mobiles · France'),
    'h1': L('Small games, <em>made by hand</em>.', 'De petits jeux, <em>faits main</em>.'),
    'lead': L('{studio} is the one-person studio of Mathéo Riba, an independent developer in France. '
              'First game on the way: Junkpaws, a sorting puzzle for iPhone.',
              '{studio} est le studio d’une seule personne : Mathéo Riba, développeur indépendant en France. '
              'Premier jeu en route : Junkpaws, un casse-tête de tri pour iPhone.'),
    'cta_game': L('Discover Junkpaws', 'Découvrir Junkpaws'),
    'cta_games': L('All games', 'Tous les jeux'),
    'featured_label': L('First game', 'Premier jeu'),
    'featured_points': [
        L('Free, on iPhone', 'Gratuit, sur iPhone'),
        L('30 families of objects, six places to unlock', '30 familles d’objets, six lieux à débloquer'),
        L('In English and French, no account needed', 'En français et en anglais, sans compte'),
    ],
    'games_h2': L('The games', 'Les jeux'),
    'games_lead': L('One is about to come out, one is in the works.',
                    'L’un s’apprête à sortir, l’autre est en chantier.'),
    'how_h2': L('How the games are made', 'Comment les jeux sont faits'),
    'how_lead': L('Four rules that fit a studio of one.', 'Quatre règles à la mesure d’un studio d’une personne.'),
    'about_h2': L('An island of one', 'Une île, une personne'),
    'about': [
        L('“Isula” means “island” in Corsican. The studio is about that size: Mathéo Riba designs, programs '
          'and publishes each game himself.',
          '« Isula » veut dire « île » en corse. Le studio a cette taille-là : Mathéo Riba conçoit, programme '
          'et publie lui-même chaque jeu.'),
    ],
    'about_link': L('More about the studio', 'En savoir plus sur le studio'),
    'contact_h2': L('Say hello', 'Un mot à dire ?'),
    'contact': L('A question, a bug, a press request? One address, and the person who makes the games reads it.',
                 'Une question, un bug, une demande presse ? Une seule adresse, lue par la personne qui fait '
                 'les jeux.'),
}

GAMES_PAGE = {
    'title': L('Games', 'Jeux'),
    'description': L('The mobile games of {studio}: Junkpaws, a sorting puzzle coming soon on the App Store, '
                     'and Lanternhold: Kingdom Runs, in development.',
                     'Les jeux mobiles de {studio} : Junkpaws, un casse-tête de tri bientôt sur l’App Store, '
                     'et Lanternhold: Kingdom Runs, en développement.'),
    'lead': L('Every game made by {studio}, with its real status. No store link is shown before a game is '
              'actually out.',
              'Tous les jeux de {studio}, avec leur état réel. Aucun lien vers un store n’est affiché avant '
              'la sortie effective d’un jeu.'),
}

STUDIO_PAGE = {
    'title': L('The studio', 'Le studio'),
    'description': L('{studio} is the name Mathéo Riba, independent developer in France, gives to the mobile '
                     'games he makes on his own. Who is behind it and how the games are made.',
                     '{studio} est le nom que Mathéo Riba, développeur indépendant en France, donne aux jeux '
                     'mobiles qu’il réalise seul. Qui est derrière, et comment les jeux sont faits.'),
    'lead': L('{studio} is the name Mathéo Riba, an independent developer in France, gives to the mobile games '
              'he makes on his own.',
              '{studio} est le nom que Mathéo Riba, développeur indépendant en France, donne aux jeux mobiles '
              'qu’il réalise seul.'),
    'name_h2': L('Why “Isula”', 'Pourquoi « Isula »'),
    'name': L('“Isula” means “island” in Corsican. An island is small by nature, and so is the studio: one '
              'person, one game at a time.',
              '« Isula » veut dire « île » en corse. Une île est petite par nature, le studio aussi : une '
              'personne, un jeu à la fois.'),
    'how_h2': L('How the games are made', 'Comment les jeux sont faits'),
    'games_h2': L('The games so far', 'Les jeux à ce jour'),
    'who_h2': L('Who publishes the games', 'Qui édite les jeux'),
    'who': L('The games are published by {publisher}, independent developer, France. Details are in the '
             '[legal notice](/legal/).',
             'Les jeux sont édités par {publisher}, développeur indépendant, France. Le détail figure dans les '
             '[mentions légales](/legal/).'),
    'contact_h2': L('Contact', 'Contact'),
    'contact': L('For anything about the studio or its games: [{email}](mailto:{email}). Journalists and '
                 'creators will find images and descriptions in the [press kit](/press/).',
                 'Pour tout ce qui concerne le studio ou ses jeux : [{email}](mailto:{email}). Journalistes et '
                 'créateurs trouveront images et descriptions dans le [kit presse](/press/).'),
}

PRESS_PAGE = {
    'title': L('Press kit', 'Kit presse'),
    'description': L('Press kit of {studio} and Junkpaws: fact sheet, descriptions, app icon, screenshots in '
                     'English and French, logos and contact.',
                     'Kit presse de {studio} et de Junkpaws : fiche technique, descriptions, icône, captures '
                     'd’écran en français et en anglais, logos et contact.'),
    'lead': L('Facts, descriptions and images to write about {studio} and its games.',
              'Des faits, des descriptions et des images pour parler de {studio} et de ses jeux.'),
    'studio_h2': L('The studio', 'Le studio'),
    'studio_facts': [
        (L('Studio', 'Studio'), '{studio}'),
        (L('Publisher', 'Éditeur'), L('{publisher}, independent developer', '{publisher}, développeur indépendant')),
        (L('Based in', 'Pays'), 'France'),
        (L('Team', 'Équipe'), L('One person', 'Une personne')),
        (L('Website', 'Site'), '[{host}]({base})'),
        (L('Contact', 'Contact'), '[{email}](mailto:{email})'),
    ],
    'studio_text': L('{studio} is the one-person mobile game studio of Mathéo Riba, an independent developer in '
                     'France. “Isula” means “island” in Corsican. The studio makes small handcrafted games, '
                     'playable in short sessions, without an account, and says plainly what they cost.',
                     '{studio} est le studio de jeux mobiles d’une seule personne : Mathéo Riba, développeur '
                     'indépendant en France. « Isula » veut dire « île » en corse. Le studio fait de petits '
                     'jeux faits main, jouables par courtes sessions, sans compte, et dit clairement ce qu’ils '
                     'coûtent.'),
    'logos_h3': L('Logos', 'Logos'),
    'logos': [
        ('assets/brand/mark.svg', L('Mark, SVG', 'Symbole, SVG')),
        ('assets/brand/mark-512.png', L('Mark, PNG 512 px', 'Symbole, PNG 512 px')),
        ('assets/brand/logo-dark-text.png', L('Logo for light backgrounds, PNG', 'Logo pour fond clair, PNG')),
        ('assets/brand/logo-light-text.png', L('Logo for dark backgrounds, PNG', 'Logo pour fond sombre, PNG')),
    ],
    'logo_alt': L('{studio} mark: a sand-coloured island under a sun, above the sea',
                  'Symbole de {studio} : une île couleur sable sous un soleil, au-dessus de la mer'),
    'facts_h3': L('Fact sheet', 'Fiche technique'),
    'short_h3': L('Short description', 'Description courte'),
    'long_h3': L('Long description', 'Description longue'),
    'icon_h3': L('App icon', 'Icône de l’app'),
    'icon_link': L('Icon, PNG 1024 px', 'Icône, PNG 1024 px'),
    'shots_h3': L('Screenshots', 'Captures d’écran'),
    'shots_note': L('Phone screenshots, 1080 × 2340 px, JPEG. Select a picture to open it at full size.',
                    'Captures de téléphone, 1080 × 2340 px, JPEG. Sélectionne une image pour l’ouvrir en '
                    'taille réelle.'),
    'shots_lang': {'en': L('English interface', 'Interface en anglais'),
                   'fr': L('French interface', 'Interface en français')},
    'zip': L('Download everything (ZIP, {size})', 'Tout télécharger (ZIP, {size})'),
    'usage_h2': L('Using these images', 'Utiliser ces images'),
    'usage': L('The images on this page may be used in articles, videos and posts about {studio} and its '
               'games. Please do not alter them in a misleading way.',
               'Les images de cette page peuvent être utilisées dans des articles, des vidéos et des '
               'publications sur {studio} et ses jeux. Merci de ne pas les modifier de façon trompeuse.'),
    'contact_h2': L('Press contact', 'Contact presse'),
    'contact': L('{publisher}: [{email}](mailto:{email}).', '{publisher} : [{email}](mailto:{email}).'),
}

CONTACT_PAGE = {
    'title': L('Contact', 'Contact'),
    'description': L('How to reach {studio}: one e-mail address for support, press and privacy requests.',
                     'Comment joindre {studio} : une seule adresse e-mail pour l’assistance, la presse et les '
                     'demandes liées aux données.'),
    'lead': L('One address for everything. The person who makes the games reads it.',
              'Une seule adresse pour tout. C’est la personne qui fait les jeux qui la lit.'),
    'cards': [
        (L('Help with a game', 'De l’aide sur un jeu'),
         L('Check the game’s support page first: the answer may already be there. '
           '[Junkpaws support](/games/junkpaws/support/).',
           'Regarde d’abord la page d’assistance du jeu : la réponse y est peut-être déjà. '
           '[Assistance Junkpaws](/games/junkpaws/support/).')),
        (L('Press and creators', 'Presse et créateurs'),
         L('Images, descriptions and facts are in the [press kit](/press/).',
           'Images, descriptions et faits sont dans le [kit presse](/press/).')),
        (L('Your data', 'Tes données'),
         L('To ask about your data or have it erased, write to the same address. See the '
           '[site privacy page](/privacy/) and each game’s policy.',
           'Pour une question sur tes données ou leur effacement, écris à la même adresse. Voir la page '
           '[confidentialité du site](/privacy/) et la politique de chaque jeu.')),
    ],
}

SITE_PRIVACY = {
    'title': L('Site privacy', 'Confidentialité du site'),
    'description': L('This site collects nothing: no cookies, no analytics, no trackers, no forms. What the '
                     'host receives, and where to find each game’s privacy policy.',
                     'Ce site ne collecte rien : ni cookies, ni mesure d’audience, ni traceurs, ni formulaire. '
                     'Ce que reçoit l’hébergeur, et où trouver la politique de chaque jeu.'),
    'blocks': [
        ('p', L('This page is about this website. Each game has its own privacy policy, linked below.',
                'Cette page concerne ce site web. Chaque jeu a sa propre politique de confidentialité, '
                'indiquée plus bas.')),
        ('h2', L('This site collects nothing', 'Ce site ne collecte rien')),
        ('ul', [
            L('No cookies and nothing stored in your browser.', 'Aucun cookie et rien d’enregistré dans ton '
                                                                'navigateur.'),
            L('No analytics, no advertising, no trackers.', 'Aucune mesure d’audience, aucune publicité, aucun '
                                                            'traceur.'),
            L('No forms, no accounts, no newsletter.', 'Aucun formulaire, aucun compte, aucune newsletter.'),
            L('No fonts, scripts or images loaded from other companies: everything comes from this site.',
              'Aucune police, aucun script ni aucune image chargés chez d’autres sociétés : tout vient de ce '
              'site.'),
        ]),
        ('h2', L('Hosting', 'Hébergement')),
        ('p', L('The site is hosted by GitHub Pages (GitHub, Inc., USA). Like any web host, GitHub receives the '
                'technical data needed to deliver the pages, such as your IP address, and may keep it in its '
                'logs. The publisher of this site has no access to those logs. See the '
                '[GitHub Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/'
                'github-general-privacy-statement).',
                'Le site est hébergé par GitHub Pages (GitHub, Inc., États-Unis). Comme tout hébergeur, GitHub '
                'reçoit les données techniques nécessaires pour servir les pages, comme ton adresse IP, et peut '
                'les conserver dans ses journaux. L’éditeur de ce site n’a pas accès à ces journaux. Voir la '
                '[déclaration de confidentialité de GitHub](https://docs.github.com/fr/site-policy/'
                'privacy-policies/github-general-privacy-statement).')),
        ('h2', L('If you write by e-mail', 'Si tu écris par e-mail')),
        ('p', L('Your address and your message are used to answer you, and for nothing else.',
                'Ton adresse et ton message servent à te répondre, et à rien d’autre.')),
        ('h2', L('Privacy policies of the games', 'Politiques de confidentialité des jeux')),
        ('games_privacy',),
        ('h2', L('Your rights and contact', 'Tes droits et contact')),
        ('p', L('For any question about your data: [{email}](mailto:{email}). You can also contact your '
                'country’s data protection authority (in France, the CNIL).',
                'Pour toute question sur tes données : [{email}](mailto:{email}). Tu peux aussi saisir '
                'l’autorité de protection des données de ton pays (en France, la CNIL).')),
    ],
}

TERMS = {
    'title': L('Terms of use', 'Conditions d’utilisation'),
    'description': L('Terms of use of the games published by {studio}: Apple’s standard licence agreement, '
                     'in-app purchases, virtual items and refunds.',
                     'Conditions d’utilisation des jeux édités par {studio} : contrat de licence standard '
                     'd’Apple, achats intégrés, objets virtuels et remboursements.'),
    'blocks': [
        ('p', L('These terms apply to the games published by {publisher} under the name {studio}.',
                'Ces conditions s’appliquent aux jeux édités par {publisher} sous le nom {studio}.')),
        ('h2', L('Licence', 'Licence')),
        ('p', L('The games are distributed on Apple’s App Store. Their use is governed by Apple’s standard '
                '[Licensed Application End User License Agreement](https://www.apple.com/legal/'
                'internet-services/itunes/dev/stdeula/).',
                'Les jeux sont distribués sur l’App Store d’Apple. Leur utilisation est régie par le '
                '[contrat de licence utilisateur final standard d’Apple pour les applications sous licence]'
                '(https://www.apple.com/legal/internet-services/itunes/dev/stdeula/).')),
        ('h2', L('Purchases', 'Achats')),
        ('p', L('In-app purchases are optional. Their prices are shown in the game and on the game’s page on '
                'this site. Purchases are paid to Apple, which processes the payment.',
                'Les achats intégrés sont facultatifs. Leurs prix sont affichés dans le jeu et sur la page du '
                'jeu sur ce site. Les achats sont payés à Apple, qui traite le paiement.')),
        ('h2', L('Virtual items', 'Objets virtuels')),
        ('p', L('Coins, boosters and other virtual items can only be used inside the game. They have no cash '
                'value, cannot be exchanged for money, and are not refundable by the studio.',
                'Les pièces, les boosters et les autres objets virtuels ne servent qu’à l’intérieur du jeu. Ils '
                'n’ont aucune valeur monétaire, ne peuvent pas être échangés contre de l’argent, et ne sont pas '
                'remboursables par le studio.')),
        ('h2', L('Refunds', 'Remboursements')),
        ('p', L('Refunds are handled by Apple: [reportaproblem.apple.com](https://reportaproblem.apple.com). '
                'The studio cannot refund a purchase itself. These terms do not limit the rights the law of '
                'your country gives you as a consumer.',
                'Les remboursements sont gérés par Apple : [reportaproblem.apple.com]'
                '(https://reportaproblem.apple.com). Le studio ne peut pas rembourser un achat lui-même. Ces '
                'conditions ne limitent pas les droits que la loi de ton pays te donne en tant que '
                'consommateur.')),
        ('h2', L('Privacy', 'Confidentialité')),
        ('p', L('Each game has its own privacy policy, listed on the [site privacy page](/privacy/).',
                'Chaque jeu a sa propre politique de confidentialité, indiquée sur la page '
                '[confidentialité du site](/privacy/).')),
        ('h2', L('Contact', 'Contact')),
        ('p', L('[{email}](mailto:{email})', '[{email}](mailto:{email})')),
    ],
}

LEGAL = {
    'title': L('Legal notice', 'Mentions légales'),
    'description': L('Legal notice of the {studio} site: publisher, publication director, host and '
                     'intellectual property.',
                     'Mentions légales du site {studio} : éditeur, directeur de la publication, hébergeur et '
                     'propriété intellectuelle.'),
    'blocks': [
        ('h2', L('Publisher', 'Éditeur')),
        ('p', L('This site and the games it presents are published by {publisher}, independent developer, '
                'France. {studio} is the name under which the games are presented. '
                'Contact: [{email}](mailto:{email}).',
                'Ce site et les jeux qu’il présente sont édités par {publisher}, développeur indépendant, '
                'France. {studio} est le nom sous lequel les jeux sont présentés. '
                'Contact : [{email}](mailto:{email}).')),
        ('p', L('Publication director: {publisher}.', 'Directeur de la publication : {publisher}.')),
        ('h2', L('Host', 'Hébergeur')),
        ('p', L('{hosting}.', '{hosting}.')),
        ('h2', L('Intellectual property', 'Propriété intellectuelle')),
        ('p', L('Unless stated otherwise, the texts, images and logos of this site and of the games belong to '
                '{publisher}. The images of the [press kit](/press/) may be reused under the conditions given '
                'on that page.',
                'Sauf mention contraire, les textes, images et logos de ce site et des jeux appartiennent à '
                '{publisher}. Les images du [kit presse](/press/) peuvent être réutilisées dans les conditions '
                'indiquées sur cette page.')),
        ('p', L('Headings are set in Baloo 2, © 2019 The Baloo 2 Project Authors, under the '
                '[SIL Open Font License 1.1](asset:assets/fonts/OFL-Baloo2.txt).',
                'Les titres sont composés en Baloo 2, © 2019 The Baloo 2 Project Authors, sous '
                '[licence SIL Open Font License 1.1](asset:assets/fonts/OFL-Baloo2.txt).')),
        ('p', L('Apple, iPhone, iPad and App Store are trademarks of Apple Inc.',
                'Apple, iPhone, iPad et App Store sont des marques d’Apple Inc.')),
        ('h2', L('Personal data', 'Données personnelles')),
        ('p', L('This site uses no cookies and collects no personal data. See the '
                '[site privacy page](/privacy/).',
                'Ce site n’utilise aucun cookie et ne collecte aucune donnée personnelle. Voir la page '
                '[confidentialité du site](/privacy/).')),
    ],
}

NOT_FOUND = {
    'title': L('Page not found', 'Page introuvable'),
    'text': L('The raccoon looked everywhere: this page is not in the heap.',
              'Le raton laveur a cherché partout : cette page n’est pas dans le tas.'),
    'home': L('Back to the home page', 'Retour à l’accueil'),
    'alt': L('The Junkpaws raccoon looking through a magnifying glass',
             'Le raton laveur de Junkpaws qui regarde à la loupe'),
}

# =====================================================================================
# 5. Engine
# =====================================================================================
BASE = SITE['base_url']
BASE_PATH = '/' + BASE.split('//', 1)[1].split('/', 1)[1]          # '/' for a user site
DEFAULT_LANG = SITE['languages'][0]
WRITTEN = []


def esc(text):
    return html.escape(text, quote=True)


def image_size(path):
    """Width and height of a WebP, PNG or JPEG file."""
    with open(os.path.join(ROOT, path), 'rb') as f:
        d = f.read()
    if d[:4] == b'RIFF' and d[8:12] == b'WEBP':
        if d[12:16] == b'VP8 ':
            w, h = struct.unpack('<HH', d[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if d[12:16] == b'VP8L':
            bits = int.from_bytes(d[21:25], 'little')
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        return int.from_bytes(d[24:27], 'little') + 1, int.from_bytes(d[27:30], 'little') + 1
    if d[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', d[16:24])
    at = 2
    while at < len(d):                                               # JPEG: look for the frame header
        marker, size = d[at + 1], struct.unpack('>H', d[at + 2:at + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack('>HH', d[at + 5:at + 9])
            return w, h
        at += 2 + size
    raise ValueError('unknown image: ' + path)


def file_size(path, lang):
    size = os.path.getsize(os.path.join(ROOT, path))
    if size >= 1024 * 1024:
        text, unit = '%.1f' % (size / 1024 / 1024), L('MB', 'Mo')
    else:
        text, unit = '%d' % round(size / 1024), L('KB', 'ko')
    return (text.replace('.', ',') if lang == 'fr' else text) + '\u00a0' + unit[lang]


def game(slug):
    return next(g for g in GAMES if g['slug'] == slug)


class Page:
    """One page being written: its language, its place in the site, and helpers that depend on both."""

    def __init__(self, lang, path, absolute=False):
        self.lang, self.path, self.absolute = lang, path, absolute

    # ---- addresses
    def full_path(self, path=None, lang=None):
        lang = lang or self.lang
        path = self.path if path is None else path
        return ('' if lang == DEFAULT_LANG else lang + '/') + path

    def _to(self, target):
        if self.absolute:
            return BASE_PATH + target
        here = posixpath.dirname(self.full_path())
        url = posixpath.relpath(target or '.', here or '.')
        if target.endswith('/') or target == '':
            url += '/'
        return './' if url == './/' or url == './' else url

    def href(self, path, lang=None):
        """Address of a page of the site, given without its language: '' is home, 'games/' the games."""
        return self._to(self.full_path(path, lang))

    def asset(self, path):
        return self._to(path)

    def url(self, path=None, lang=None):
        return BASE + self.full_path(path, lang)

    # ---- texts
    def t(self, value):
        return value[self.lang] if isinstance(value, dict) else value

    def fill(self, text):
        y, m, d = SITE['legal_date']
        tokens = {
            'studio': SITE['name'], 'email': SITE['email'], 'publisher': SITE['publisher'],
            'role': SITE['publisher_role'][self.lang], 'country': SITE['country'][self.lang],
            'hosting': SITE['host'][self.lang], 'base': BASE, 'host': BASE.split('//')[1].strip('/'),
            'date': '%d %s %d' % (d, MONTHS[self.lang][m - 1], y),
        }
        for key, value in tokens.items():
            text = text.replace('{%s}' % key, value)
        return re.sub(r'\{p:([\d.]+)\}', lambda m: self.price(m.group(1)), text)

    def price(self, amount):
        return '%s\u00a0€' % amount.replace('.', ',') if self.lang == 'fr' else '€' + amount

    def typo(self, text):
        text = text.replace("'", '’')
        if self.lang == 'fr':
            text = re.sub(r' ([:;!?»])', '\u00a0\\1', text).replace('« ', '«\u00a0')
        return text

    def plain(self, value):
        """A text for an attribute or a title: filled, typeset, escaped."""
        return esc(self.typo(self.fill(self.t(value))))

    def rich(self, value):
        """A text with links and bold: see the note above GAMES."""
        text = esc(self.typo(self.fill(self.t(value))))

        def link(m):
            label, target = m.group(1), m.group(2)
            if target.startswith('asset:'):
                return '<a href="%s">%s</a>' % (self.asset(target[6:]), label)
            if target.startswith('/'):
                return '<a href="%s">%s</a>' % (self.href(target[1:]), label)
            return '<a href="%s">%s</a>' % (target, label)
        text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, text)
        return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)

    # ---- pictures
    def img(self, path, alt, cls='', lazy=True, widths=None, sizes=None):
        """An <img>. With `widths`, `path` has no extension and the -400/-800 WebP files are offered."""
        if widths:
            files = ['%s-%d.webp' % (path, w) for w in widths]
            w, h = image_size(files[0])
            source = ' srcset="%s" sizes="%s"' % (
                ', '.join('%s %dw' % (self.asset(f), width) for f, width in zip(files, widths)), sizes)
            path = files[0]
        else:
            w, h = image_size(path)
            source = ''
        return '<img src="%s"%s width="%d" height="%d" alt="%s"%s%s decoding="async">' % (
            self.asset(path), source, w, h, self.plain(alt) if alt else '',
            ' class="%s"' % cls if cls else '', ' loading="lazy"' if lazy else '')

    def shot(self, slug, name, alt, lazy=True, sizes='(min-width: 700px) 260px, 60vw'):
        return self.img('assets/games/%s/%s' % (slug, name), alt, '', lazy, (400, 800), sizes)


def theme_style(g):
    return ';'.join('--g-%s:%s' % (key, value) for key, value in g.get('theme', {}).items())


def status_pill(p, g):
    return '<p class="pill pill-%s"><span class="dot" aria-hidden="true"></span>%s</p>' % (
        g['status'], p.plain(g['status_text']))


def game_href(p, g):
    return p.href('games/%s/' % g['slug']) if g.get('pages') else p.t(g['link'])


def game_card(p, g, heading='h3'):
    """A game in a grid: a cover made of its art (or of its name when it has none) and a few words."""
    slug = g['slug']
    if g.get('pages'):
        cover = '<div class="card-cover art">%s%s</div>' % (
            p.img('assets/games/%s/icon-256.webp' % slug, g['art_alt']['icon'], 'card-icon'),
            p.img('assets/games/%s/%s.webp' % (slug, g['mascot']), '', 'card-mascot'))
        action = '%s <span aria-hidden="true">→</span>' % p.plain(UI['view_game'])
    else:
        big, small = g['name_parts']
        cover = ('<div class="card-cover type" aria-hidden="true"><span class="type-rule"></span>'
                 '<span class="type-big">%s</span><span class="type-small">%s</span>'
                 '<span class="type-rule"></span></div>') % (esc(big), esc(small))
        action = '%s <span aria-hidden="true">↗</span><span class="visually-hidden"> %s</span>' % (
            p.plain(UI['visit_site']), p.plain(UI['external']))
    return ('<article class="game-card" style="%s">%s<div class="card-body">%s<%s><a class="card-link" '
            'href="%s">%s</a></%s><p>%s</p><p class="card-meta">%s</p><p class="card-action" '
            'aria-hidden="true">%s</p></div></article>') % (
        theme_style(g), cover, status_pill(p, g), heading, game_href(p, g), esc(g['name']), heading,
        p.plain(g['card_text']), p.plain(g['platforms']), action)


def games_grid(p, heading='h3'):
    return '<div class="games-grid">%s</div>' % ''.join(game_card(p, g, heading) for g in GAMES)


def principles(p, heading='h3'):
    items = ''.join('<li><span class="num" aria-hidden="true">%02d</span><%s>%s</%s><p>%s</p></li>' % (
        i + 1, heading, p.plain(title), heading, p.rich(text)) for i, (title, text) in enumerate(PRINCIPLES))
    return '<ol class="principles">%s</ol>' % items


def blocks(p, items):
    """Long-form content: paragraphs, headings, lists, tables."""
    out = []
    for item in items:
        kind = item[0]
        if kind in ('p', 'h2', 'h3'):
            out.append('<%s>%s</%s>' % (kind, p.rich(item[1]), kind))
        elif kind == 'ul':
            out.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % p.rich(line) for line in item[1]))
        elif kind == 'table':
            head = ''.join('<th scope="col">%s</th>' % p.rich(cell) for cell in item[1])
            rows = ''
            for row in item[2]:
                cells = '<th scope="row">%s</th>' % p.rich(row[0])
                for label, cell in zip(item[1][1:], row[1:]):
                    cells += '<td data-label="%s">%s</td>' % (p.plain(label), p.rich(cell))
                rows += '<tr>%s</tr>' % cells
            out.append('<div class="table-wrap"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
                       % (head, rows))
        elif kind == 'games_privacy':
            lines = []
            for g in GAMES:
                target = p.href('games/%s/privacy/' % g['slug']) if g.get('pages') else p.t(g['privacy_link'])
                lines.append('<li><a href="%s">%s</a>%s</li>' % (
                    target, esc(g['name']), '' if g.get('pages') else ' ' + p.plain(UI['external'])))
            out.append('<ul>%s</ul>' % ''.join(lines))
    return '\n'.join(out)


def facts_list(p, rows):
    return '<dl class="facts">%s</dl>' % ''.join(
        '<div><dt>%s</dt><dd>%s</dd></div>' % (p.plain(key), p.rich(value)) for key, value in rows)


def game_facts(p, g, website=True):
    rows = [
        (UI['facts']['developer'], '{studio} ({publisher})'),
        (UI['facts']['platforms'], g['platforms']),
        (UI['facts']['release'], g['status_text']),
        (UI['facts']['price'], g['price']),
        (UI['facts']['languages'], g['languages']),
        (UI['facts']['genre'], g['genre']),
        (UI['facts']['bundle'], g['bundle_id']),
    ]
    if website:
        rows.append((UI['facts']['website'], '[%s](%s)' % (p.url('games/%s/' % g['slug']).split('//')[1],
                                                         '/games/%s/' % g['slug'])))
    return rows


def crumbs(p, trail):
    """trail: [(label, path)], the current page last (not linked)."""
    items = ['<li><a href="%s">%s</a></li>' % (p.href(''), p.plain(UI['home']))]
    for label, path in trail[:-1]:
        items.append('<li><a href="%s">%s</a></li>' % (p.href(path), p.plain(label)))
    items.append('<li aria-current="page">%s</li>' % p.plain(trail[-1][0]))
    return '<nav class="crumbs" aria-label="%s"><ol>%s</ol></nav>' % (p.plain(UI['breadcrumb']), ''.join(items))


def crumbs_ld(p, trail):
    names = [(p.t(UI['home']), '')] + [(p.fill(p.t(label)), path) for label, path in trail]
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': name, 'item': p.url(path)}
        for i, (name, path) in enumerate(names)]}


def organisation_ld(p):
    return {
        '@context': 'https://schema.org', '@type': 'Organization', '@id': BASE + '#studio',
        'name': SITE['name'], 'url': BASE, 'email': SITE['email'],
        'logo': BASE + 'assets/brand/mark-512.png', 'description': p.t(SITE['tagline']),
        'founder': {'@type': 'Person', 'name': SITE['publisher']},
        'address': {'@type': 'PostalAddress', 'addressCountry': 'FR'},
    }


def page_header(p, title, lead=None, trail=None, date=False, art=''):
    return ('<header class="page-head"><div class="wrap narrow">%s<div class="head-row"><div><h1>%s</h1>%s%s'
            '</div>%s</div></div></header>' % (
                crumbs(p, trail) if trail else '', p.plain(title),
                '<p class="lead">%s</p>' % p.rich(lead) if lead else '',
                '<p class="date">%s</p>' % p.plain(UI['updated']) if date else '', art))


# ---------------------------------------------------------------- layout
NAV = (('games/', 'games'), ('studio/', 'studio'), ('press/', 'press'), ('contact/', 'contact'))
MARK = '<img class="mark" src="%s" width="%d" height="%d" alt="">'


def css_version():
    with open(os.path.join(ROOT, 'assets', 'site.css'), 'rb') as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


def layout(p, title, description, body, share=None, ld=(), body_class='', body_style='', index=True,
           twins=True):
    """The whole HTML document around `body`."""
    is_home = p.path == '' and not p.absolute
    full_title = p.plain(title) if is_home else '%s · %s' % (p.plain(title), esc(SITE['name']))
    share = BASE + (share or 'assets/brand/share.jpg')
    head = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<title>%s</title>' % full_title,
        '<meta name="description" content="%s">' % p.plain(description),
    ]
    if index:
        head.append('<link rel="canonical" href="%s">' % p.url())
    else:
        head.append('<meta name="robots" content="noindex">')
    if twins:
        head += ['<link rel="alternate" hreflang="%s" href="%s">' % (lang, p.url(lang=lang))
                 for lang in SITE['languages']]
        head.append('<link rel="alternate" hreflang="x-default" href="%s">' % p.url(lang=DEFAULT_LANG))
    head += [
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="%s">' % esc(SITE['name']),
        '<meta property="og:title" content="%s">' % p.plain(title),
        '<meta property="og:description" content="%s">' % p.plain(description),
        '<meta property="og:url" content="%s">' % p.url(),
        '<meta property="og:locale" content="%s">' % OG_LOCALES[p.lang],
        '<meta property="og:image" content="%s">' % share,
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:title" content="%s">' % p.plain(title),
        '<meta name="twitter:description" content="%s">' % p.plain(description),
        '<meta name="twitter:image" content="%s">' % share,
        '<meta name="theme-color" content="%s">' % SITE['theme_colour'],
        '<link rel="icon" href="%s" sizes="32x32">' % p.asset('favicon.ico'),
        '<link rel="icon" href="%s" type="image/svg+xml">' % p.asset('favicon.svg'),
        '<link rel="apple-touch-icon" href="%s">' % p.asset('apple-touch-icon.png'),
        '<link rel="manifest" href="%s">' % p.asset('site.webmanifest'),
        '<link rel="preload" href="%s" as="font" type="font/woff" crossorigin>'
        % p.asset('assets/fonts/baloo2-extrabold-latin.woff'),
        '<link rel="stylesheet" href="%s?v=%s">' % (p.asset('assets/site.css'), css_version()),
    ]
    head += ['<script type="application/ld+json">%s</script>'
             % json.dumps(item, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') for item in ld]

    nav = ''.join('<li><a href="%s"%s>%s</a></li>' % (
        p.href(path), ' aria-current="page"' if p.path == path else
        (' aria-current="true"' if p.path.startswith(path) else ''), p.plain(UI[key])) for path, key in NAV)
    switch = ''.join(
        '<a href="%s" lang="%s" hreflang="%s" aria-label="%s" title="%s"%s>%s</a>' % (
            p.href(p.path if twins else '', lang), lang, lang, LANGUAGE_NAMES[lang], LANGUAGE_NAMES[lang],
            ' aria-current="true"' if lang == p.lang else '', lang.upper()) for lang in SITE['languages'])
    mark = MARK % (p.asset('assets/brand/mark.svg'), 36, 36)
    header = ('<a class="skip" href="#main">%s</a><header class="site-header"><div class="wrap bar">'
              '<a class="brand" href="%s">%s<span>%s</span></a>'
              '<nav class="main-nav" aria-label="%s"><ul>%s</ul></nav>'
              '<div class="lang-switch" role="group" aria-label="%s">%s</div></div></header>') % (
        p.plain(UI['skip']), p.href(''), mark, esc(SITE['name']), p.plain(UI['main_nav']), nav,
        p.plain(UI['language']), switch)

    def column(title, links):
        return '<div><h2>%s</h2><ul>%s</ul></div>' % (p.plain(title), ''.join(
            '<li><a href="%s">%s</a></li>' % (target, label) for label, target in links))
    footer = ('<footer class="site-footer"><div class="wrap"><div class="foot-grid"><div class="foot-brand">'
              '<a class="brand" href="%s">%s<span>%s</span></a><p>%s</p><p class="quiet">%s</p></div>%s%s%s'
              '</div><div class="foot-base"><p>© %d %s. %s</p><p>%s</p></div></div></footer>') % (
        p.href(''), MARK % (p.asset('assets/brand/mark-on-dark.svg'), 36, 36), esc(SITE['name']),
        p.plain(SITE['tagline']), p.plain(UI['no_tracking']),
        column(UI['games'], [(esc(g['name']), game_href(p, g)) for g in GAMES]),
        column(UI['studio'], [(p.plain(UI[key]), p.href(path)) for path, key in
                              (('studio/', 'studio'), ('press/', 'press_kit'), ('contact/', 'contact'))]),
        column(UI['legal'], [(p.plain(UI[key]), p.href(path)) for path, key in
                             (('privacy/', 'site_privacy'), ('terms/', 'terms'), ('legal/', 'legal_notice'))]),
        SITE['legal_date'][0], esc(SITE['publisher']), p.plain(UI['published_by']), p.plain(UI['trademarks']))
    return ('<!doctype html>\n<html lang="%s">\n<head>\n%s\n</head>\n<body%s%s>\n%s\n<main id="main">\n%s\n'
            '</main>\n%s\n</body>\n</html>\n') % (
        p.lang, '\n'.join(head), ' class="%s"' % body_class if body_class else '',
        ' style="%s"' % body_style if body_style else '', header, body, footer)


def write(path, content):
    target = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    WRITTEN.append(path)


# ---------------------------------------------------------------- the pages
def home(p):
    g = next(g for g in GAMES if g.get('featured'))
    slug = g['slug']
    front, back = p.t(g['hero_shots'])
    alts = {name: alt for name, _, alt in g['shots'][p.lang]}
    hero_art = (
        '<div class="hero-art"><div class="phone back">%s</div><div class="phone front">%s</div>%s</div>' % (
            p.shot(slug, back, alts[back], lazy=False, sizes='(min-width: 900px) 250px, 42vw'),
            p.shot(slug, front, alts[front], lazy=False, sizes='(min-width: 900px) 270px, 46vw'),
            p.img('assets/games/%s/icon-256.webp' % slug, g['art_alt']['icon'], 'hero-icon', lazy=False)))
    hero = ('<section class="hero"><div class="wrap hero-grid"><div class="hero-text"><p class="eyebrow">%s</p>'
            '<h1>%s</h1><p class="lead">%s</p><p class="actions"><a class="btn btn-sun" href="%s">%s</a>'
            '<a class="btn btn-ghost" href="%s">%s</a></p></div>%s</div>%s</section>') % (
        p.plain(HOME['eyebrow']), p.typo(p.t(HOME['h1'])), p.rich(HOME['lead']), p.href('games/%s/' % slug),
        p.plain(HOME['cta_game']), p.href('games/'), p.plain(HOME['cta_games']), hero_art, WAVE)
    featured = (
        '<section class="section featured" aria-labelledby="featured-title"><div class="wrap">'
        '<div class="feature-card" style="%s"><div class="feature-art">%s%s</div><div class="feature-text">'
        '<p class="eyebrow">%s</p><h2 id="featured-title">%s</h2>%s<p class="feature-tagline">%s</p><p>%s</p>'
        '<ul class="ticks">%s</ul><p class="actions"><a class="btn btn-game" href="%s">%s</a></p></div></div>'
        '</div></section>') % (
        theme_style(g),
        p.img('assets/games/%s/%s' % (slug, g['hero_poster']), g['art_alt']['poster'], 'feature-poster',
              widths=(400, 800), sizes='(min-width: 900px) 380px, 80vw'),
        p.img('assets/games/%s/%s.webp' % (slug, g['mascot']), g['art_alt']['mascot'], 'feature-mascot'),
        p.plain(HOME['featured_label']), esc(g['name']), status_pill(p, g), p.plain(g['tagline']),
        p.plain(g['card_text']), ''.join('<li>%s</li>' % p.plain(point) for point in HOME['featured_points']),
        p.href('games/%s/' % slug), p.plain(HOME['cta_game']))
    games = ('<section class="section" aria-labelledby="games-title"><div class="wrap"><div class="section-head">'
             '<h2 id="games-title">%s</h2><p>%s</p></div>%s</div></section>') % (
        p.plain(HOME['games_h2']), p.plain(HOME['games_lead']), games_grid(p))
    how = ('<section class="section sand" aria-labelledby="how-title"><div class="wrap"><div class="section-head">'
           '<h2 id="how-title">%s</h2><p>%s</p></div>%s</div></section>') % (
        p.plain(HOME['how_h2']), p.plain(HOME['how_lead']), principles(p))
    about = ('<section class="section" aria-labelledby="about-title"><div class="wrap about"><div class="about-mark">'
             '%s</div><div><h2 id="about-title">%s</h2>%s<p><a class="arrow-link" href="%s">%s '
             '<span aria-hidden="true">→</span></a></p></div></div></section>') % (
        MARK % (p.asset('assets/brand/mark.svg'), 220, 220),
        p.plain(HOME['about_h2']), ''.join('<p>%s</p>' % p.rich(line) for line in HOME['about']),
        p.href('studio/'), p.plain(HOME['about_link']))
    contact = contact_band(p, HOME['contact_h2'], HOME['contact'])
    ld = [organisation_ld(p), {
        '@context': 'https://schema.org', '@type': 'WebSite', 'name': SITE['name'], 'url': BASE,
        'inLanguage': list(SITE['languages']), 'publisher': {'@id': BASE + '#studio'}}]
    return layout(p, HOME['title'], HOME['description'], hero + featured + games + how + about + contact, ld=ld,
                  body_class='home')


WAVE = ('<svg class="wave" viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
        '<path d="M0 34c120-28 240-28 360 0s240 28 360 0 240-28 360 0 240 28 360 0v26H0z"/></svg>')


def contact_band(p, title, text):
    return ('<section class="contact-band" id="contact" aria-labelledby="contact-title"><div class="wrap narrow">'
            '<h2 id="contact-title">%s</h2><p>%s</p><p><a class="btn btn-sun" href="mailto:%s">%s</a></p>'
            '</div></section>') % (p.plain(title), p.rich(text), SITE['email'], p.plain(UI['write_us']))


def games_index(p):
    body = page_header(p, GAMES_PAGE['title'], GAMES_PAGE['lead'], [(GAMES_PAGE['title'], 'games/')])
    body += '<section class="section"><div class="wrap">%s</div></section>' % games_grid(p, 'h2')
    ld = [crumbs_ld(p, [(GAMES_PAGE['title'], 'games/')])]
    return layout(p, GAMES_PAGE['title'], GAMES_PAGE['description'], body, ld=ld)


def game_ld(p, g):
    slug = g['slug']
    return {
        '@context': 'https://schema.org', '@type': ['VideoGame', 'MobileApplication'],
        'name': g['name'], 'url': p.url('games/%s/' % slug), 'description': p.fill(p.t(g['pitch'])),
        'image': BASE + 'press/%s/icon-1024.png' % slug,
        'screenshot': [BASE + 'press/%s/%s.jpg' % (slug, name) for name, _, _ in g['shots'][p.lang]],
        'applicationCategory': 'GameApplication', 'operatingSystem': 'iOS', 'gamePlatform': 'iOS',
        'genre': 'Puzzle', 'inLanguage': ['en', 'fr'],
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'},
        'author': {'@type': 'Person', 'name': SITE['publisher']},
        'publisher': {'@type': 'Organization', '@id': BASE + '#studio', 'name': SITE['name'], 'url': BASE},
    }


GAME_WORDS = {
    'plays': L('How it plays', 'Comment ça se joue'),
    'see_plays': L('See how it plays', 'Voir comment ça se joue'),
    'shots': L('Screenshots', 'Captures d’écran'),
    'shots_hint': L('Swipe sideways to see them all.', 'Fais défiler sur le côté pour toutes les voir.'),
    'features': L('What is in the game', 'Ce qu’il y a dans le jeu'),
    'places': L('The six places', 'Les six lieux'),
    'place': L('Place {n}', 'Lieu {n}'),
    'money': L('What it costs', 'Ce que ça coûte'),
    'facts': L('Fact sheet', 'Fiche technique'),
    'help': L('Help and privacy', 'Aide et confidentialité'),
    'help_support': L('Questions about progress, purchases, ads or the internet connection.',
                      'Les questions sur la progression, les achats, les publicités ou la connexion.'),
    'help_privacy': L('What the game collects, who receives it, and how to change your choices.',
                      'Ce que le jeu collecte, qui le reçoit, et comment changer tes choix.'),
    'support_title': L('{name} support', 'Assistance {name}'),
    'support_description': L('Help for {name}: progress, internet connection, No Ads, restoring purchases, '
                             'refunds, ad consent, languages, and how to contact the developer.',
                             'Aide pour {name} : progression, connexion internet, Sans pubs, restauration des '
                             'achats, remboursements, consentement publicitaire, langues, et contact.'),
    'faq': L('Frequently asked questions', 'Questions fréquentes'),
    'support_contact': L('Contact', 'Contact'),
    'privacy_title': L('{name} privacy policy', 'Politique de confidentialité de {name}'),
    'privacy_description': L('Privacy policy of {name}: no account, progress stored on the device, and what '
                             'Google AdMob, GameAnalytics, Unity and Apple receive.',
                             'Politique de confidentialité de {name} : pas de compte, progression enregistrée '
                             'sur l’appareil, et ce que reçoivent Google AdMob, GameAnalytics, Unity et Apple.'),
    'game_label': L('Game: {name}', 'Jeu : {name}'),
    'back': L('Back to {name}', 'Retour à {name}'),
}


def named(text, g):
    return {lang: value.replace('{name}', g['name']) for lang, value in text.items()}


def game_page(p, g):
    slug, base = g['slug'], 'games/%s/' % g['slug']
    art = 'assets/games/%s/' % slug
    front = p.t(g['hero_shots'])[0]
    alts = {name: alt for name, _, alt in g['shots'][p.lang]}
    trail = [(UI['games'], 'games/'), (g['name'], base)]
    hero = (
        '<header class="g-hero"><div class="wrap g-hero-grid"><div class="g-hero-text">%s<div class="g-title">%s'
        '<h1>%s</h1></div><p class="g-tagline">%s</p>%s<p class="lead">%s</p><ul class="chips"><li>%s</li>'
        '<li>%s</li><li>%s</li></ul><p class="actions"><a class="btn btn-game" href="#plays">%s</a>'
        '<a class="btn btn-ghost" href="%s">%s</a></p></div><div class="g-hero-art"><div class="poster">%s</div>'
        '<div class="phone">%s</div>%s</div></div></header>') % (
        crumbs(p, trail), p.img(art + 'icon-256.webp', g['art_alt']['icon'], 'g-icon', lazy=False),
        esc(g['name']), p.plain(g['tagline']), status_pill(p, g), p.plain(g['pitch']),
        p.plain(L('Free', 'Gratuit')), p.plain(g['platforms']), p.plain(g['languages']),
        p.plain(GAME_WORDS['see_plays']), p.href(base + 'support/'), p.plain(UI['support']),
        p.img(art + g['hero_poster'], g['art_alt']['poster'], '', False, (400, 800),
              '(min-width: 900px) 330px, 52vw'),
        p.shot(slug, front, alts[front], lazy=False, sizes='(min-width: 900px) 220px, 38vw'),
        p.img(art + g['mascot'] + '.webp', g['art_alt']['mascot'], 'g-mascot', lazy=False))
    steps = ''.join('<li><span class="num" aria-hidden="true">%d</span><h3>%s</h3><p>%s</p></li>' % (
        i + 1, p.plain(title), p.plain(text)) for i, (title, text) in enumerate(g['steps']))
    plays = ('<section class="g-section" id="plays" aria-labelledby="plays-title"><div class="wrap">'
             '<h2 id="plays-title">%s</h2><ol class="steps">%s</ol></div></section>') % (
        p.plain(GAME_WORDS['plays']), steps)
    shots = ''.join('<li><figure><div class="phone">%s</div><figcaption>%s</figcaption></figure></li>' % (
        p.shot(slug, name, alt), p.plain(caption)) for name, caption, alt in g['shots'][p.lang])
    gallery = ('<section class="g-section g-dark" aria-labelledby="shots-title"><div class="wrap">'
               '<h2 id="shots-title">%s</h2><p class="hint">%s</p></div><div class="gallery-scroll" tabindex="0" '
               'role="region" aria-labelledby="shots-title"><ul class="gallery">%s</ul></div></section>') % (
        p.plain(GAME_WORDS['shots']), p.plain(GAME_WORDS['shots_hint']), shots)
    features = ''.join('<li><h3>%s</h3><p>%s</p></li>' % (p.plain(title), p.plain(text))
                       for title, text in g['features'])
    feats = ('<section class="g-section" aria-labelledby="features-title"><div class="wrap">'
             '<h2 id="features-title">%s</h2><ul class="features">%s</ul></div></section>') % (
        p.plain(GAME_WORDS['features']), features)
    places = ''.join(
        '<li><figure>%s<figcaption><span>%s</span><strong>%s</strong></figcaption></figure></li>' % (
            p.img(art + name, alt, '', True, (400, 800),
                  '(min-width: 900px) 170px, (min-width: 700px) 30vw, 45vw'),
            p.plain(GAME_WORDS['place']).replace('{n}', str(i + 1)), p.plain(title))
        for i, (name, title, alt) in enumerate(g['places']))
    places = ('<section class="g-section g-dark" aria-labelledby="places-title"><div class="wrap">'
              '<h2 id="places-title">%s</h2><p class="hint">%s</p><ol class="places">%s</ol></div></section>') % (
        p.plain(GAME_WORDS['places']), p.plain(g['places_intro']), places)
    money = ('<section class="g-section" id="price" aria-labelledby="money-title"><div class="wrap split">'
             '<div><h2 id="money-title">%s</h2><p class="hint">%s</p>%s<p class="note">%s</p></div>'
             '<div><h2 id="facts-title">%s</h2>%s</div></div></section>') % (
        p.plain(GAME_WORDS['money']), p.plain(g['money_intro']), facts_list(p, g['money']),
        p.rich(g['money_note']), p.plain(GAME_WORDS['facts']), facts_list(p, game_facts(p, g, website=False)))
    helps = ('<section class="g-section g-dark" aria-labelledby="help-title"><div class="wrap"><h2 id="help-title">'
             '%s</h2><div class="help-grid"><a class="help-card" href="%s"><h3>%s</h3><p>%s</p></a>'
             '<a class="help-card" href="%s"><h3>%s</h3><p>%s</p></a>%s</div></div></section>') % (
        p.plain(GAME_WORDS['help']), p.href(base + 'support/'), p.plain(UI['support']),
        p.plain(GAME_WORDS['help_support']), p.href(base + 'privacy/'), p.plain(UI['privacy_policy']),
        p.plain(GAME_WORDS['help_privacy']),
        p.img(art + g['help_mascot'] + '.webp', '', 'help-mascot') if g.get('help_mascot') else '')
    title = L('%s: %s' % (g['name'], g['tagline']['en']), '%s : %s' % (g['name'], g['tagline']['fr']))
    return layout(p, title, g['pitch'], hero + plays + gallery + feats + places + money + helps,
                  share=art + 'share.jpg', ld=[game_ld(p, g), crumbs_ld(p, trail)], body_class='game',
                  body_style=theme_style(g))


def game_sub_header(p, g, title, trail, lead=None, date=False, mascot=None, mascot_alt=None):
    art = 'assets/games/%s/' % g['slug']
    return ('<header class="g-hero g-hero-small"><div class="wrap narrow">%s<div class="g-sub-title"><div>'
            '<h1>%s</h1>%s%s</div>%s</div></div></header>') % (
        crumbs(p, trail), p.plain(title), '<p class="lead">%s</p>' % p.rich(lead) if lead else '',
        '<p class="date">%s · %s</p>' % (p.plain(named(GAME_WORDS['game_label'], g)), p.plain(UI['updated']))
        if date else '',
        p.img(art + mascot + '.webp', mascot_alt, 'g-sub-mascot', lazy=False) if mascot else '')


def game_support(p, g):
    base = 'games/%s/' % g['slug']
    title = named(GAME_WORDS['support_title'], g)
    trail = [(UI['games'], 'games/'), (g['name'], base), (UI['support'], base + 'support/')]
    faq = ''.join('<details><summary><h3>%s</h3></summary><div class="answer"><p>%s</p></div></details>' % (
        p.plain(q), p.rich(a)) for q, a in g['faq'])
    body = game_sub_header(p, g, title, trail, g['support_intro'], mascot=g.get('support_mascot'),
                           mascot_alt=g['art_alt'].get('support_mascot'))
    body += ('<section class="g-section"><div class="wrap narrow"><h2>%s</h2><div class="faq">%s</div>'
             '<div class="panel" id="contact"><h2>%s</h2><p>%s</p><p class="actions"><a class="btn btn-game" '
             'href="mailto:%s">%s</a></p></div><p class="back"><a href="%s"><span aria-hidden="true">←</span> %s'
             '</a> · <a href="%s">%s</a></p></div></section>') % (
        p.plain(GAME_WORDS['faq']), faq, p.plain(GAME_WORDS['support_contact']), p.rich(g['support_contact']),
        SITE['email'], p.plain(UI['write_us']), p.href(base), p.plain(named(GAME_WORDS['back'], g)),
        p.href(base + 'privacy/'), p.plain(UI['privacy_policy']))

    def text_only(value):
        return re.sub(r'<[^>]+>', '', html.unescape(p.rich(value)))
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': text_only(q), 'acceptedAnswer': {'@type': 'Answer', 'text': text_only(a)}}
        for q, a in g['faq']]}, crumbs_ld(p, trail)]
    return layout(p, title, named(GAME_WORDS['support_description'], g), body, ld=ld, body_class='game',
                  share='assets/games/%s/share.jpg' % g['slug'], body_style=theme_style(g))


def game_privacy(p, g):
    base = 'games/%s/' % g['slug']
    title = named(GAME_WORDS['privacy_title'], g)
    trail = [(UI['games'], 'games/'), (g['name'], base), (UI['privacy_policy'], base + 'privacy/')]
    body = game_sub_header(p, g, title, trail, date=True)
    body += ('<section class="g-section"><div class="wrap narrow"><div class="panel prose">%s</div>'
             '<p class="back"><a href="%s"><span aria-hidden="true">←</span> %s</a> · <a href="%s">%s</a></p>'
             '</div></section>') % (
        blocks(p, g['privacy']), p.href(base), p.plain(named(GAME_WORDS['back'], g)),
        p.href(base + 'support/'), p.plain(UI['support']))
    return layout(p, title, named(GAME_WORDS['privacy_description'], g), body, ld=[crumbs_ld(p, trail)],
                  body_class='game', share='assets/games/%s/share.jpg' % g['slug'], body_style=theme_style(g))


def studio(p):
    s = STUDIO_PAGE
    trail = [(s['title'], 'studio/')]
    listing = ''
    for g in GAMES:
        state = p.plain(g['status_text'])
        listing += '<li><a href="%s">%s</a>: %s. %s</li>' % (
            game_href(p, g), esc(g['name']), state[0].lower() + state[1:], p.plain(g['card_text']))
    body = page_header(p, s['title'], s['lead'], trail,
                       art=MARK.replace('"mark"', '"mark head-art"') % (p.asset('assets/brand/mark.svg'), 132, 132))
    body += ('<section class="section"><div class="wrap narrow prose"><h2>%s</h2><p>%s</p><h2>%s</h2>%s'
             '<h2>%s</h2><ul>%s</ul><h2>%s</h2><p>%s</p><h2>%s</h2><p>%s</p></div></section>') % (
        p.plain(s['name_h2']), p.rich(s['name']), p.plain(s['how_h2']), principles(p), p.plain(s['games_h2']),
        listing, p.plain(s['who_h2']), p.rich(s['who']), p.plain(s['contact_h2']), p.rich(s['contact']))
    return layout(p, s['title'], s['description'], body, ld=[organisation_ld(p), crumbs_ld(p, trail)])


def press(p):
    s = PRESS_PAGE
    trail = [(s['title'], 'press/')]
    body = page_header(p, s['title'], s['lead'], trail)
    logos = ''.join('<li><a href="%s" download>%s</a></li>' % (p.asset(path), p.plain(label))
                    for path, label in s['logos'])
    parts = ['<h2>%s</h2>%s<p>%s</p><h3>%s</h3><div class="logo-row">%s<ul>%s</ul></div>' % (
        p.plain(s['studio_h2']), facts_list(p, s['studio_facts']), p.rich(s['studio_text']),
        p.plain(s['logos_h3']), p.img('assets/brand/mark-512.png', s['logo_alt'], 'press-mark'), logos)]
    for g in GAMES:
        if not g.get('pages'):
            continue
        slug = g['slug']
        kit = 'press/%s/' % slug
        galleries = ''
        for lang in sorted(g['shots'], key=lambda code: code != p.lang):
            thumbs = ''.join(
                '<li><a href="%s">%s<span class="visually-hidden"> (JPEG, 1080 × 2340)</span></a></li>' % (
                    p.asset(kit + name + '.jpg'),
                    p.img('assets/games/%s/%s-400.webp' % (slug, name), caption, ''))
                for name, caption, _ in g['shots'][lang])
            galleries += '<h4>%s</h4><ul class="thumbs" lang="%s">%s</ul>' % (
                p.plain(s['shots_lang'][lang]), lang, thumbs)
        zip_path = kit + '%s-press-kit.zip' % slug
        parts.append(
            '<h2 id="%s">%s</h2><p>%s</p><h3>%s</h3>%s<h3>%s</h3><blockquote><p>%s</p></blockquote><h3>%s</h3>'
            '<blockquote>%s</blockquote><h3>%s</h3><div class="logo-row">%s<ul><li><a href="%s" download>%s</a>'
            '</li></ul></div><h3>%s</h3><p>%s</p>%s<p><a class="btn btn-ink" href="%s" download>%s</a></p>' % (
                slug, esc(g['name']), status_pill(p, g).replace('<p ', '<span ').replace('</p>', '</span>'),
                p.plain(s['facts_h3']), facts_list(p, game_facts(p, g)), p.plain(s['short_h3']),
                p.plain(g['pitch']), p.plain(s['long_h3']),
                ''.join('<p>%s</p>' % p.plain(line) for line in g['long']), p.plain(s['icon_h3']),
                p.img('assets/games/%s/icon-256.webp' % slug, g['art_alt']['icon'], 'press-icon'),
                p.asset(kit + 'icon-1024.png'), p.plain(s['icon_link']), p.plain(s['shots_h3']),
                p.plain(s['shots_note']), galleries, p.asset(zip_path),
                p.plain(s['zip']).replace('{size}', file_size(zip_path, p.lang))))
    parts.append('<h2>%s</h2><p>%s</p><h2>%s</h2><p>%s</p>' % (
        p.plain(s['usage_h2']), p.rich(s['usage']), p.plain(s['contact_h2']), p.rich(s['contact'])))
    body += '<section class="section"><div class="wrap narrow prose press">%s</div></section>' % ''.join(parts)
    return layout(p, s['title'], s['description'], body, ld=[crumbs_ld(p, trail)])


def contact(p):
    s = CONTACT_PAGE
    trail = [(s['title'], 'contact/')]
    cards = ''.join('<li><h2>%s</h2><p>%s</p></li>' % (p.plain(title), p.rich(text)) for title, text in s['cards'])
    body = page_header(p, s['title'], s['lead'], trail)
    body += ('<section class="section"><div class="wrap narrow"><p class="mail"><a href="mailto:%s">%s</a></p>'
             '<ul class="contact-cards">%s</ul></div></section>') % (SITE['email'], SITE['email'], cards)
    return layout(p, s['title'], s['description'], body, ld=[crumbs_ld(p, trail)])


def legal_page(source, path):
    def build(p):
        trail = [(source['title'], path)]
        body = page_header(p, source['title'], None, trail, date=True)
        body += '<section class="section"><div class="wrap narrow prose">%s</div></section>' % blocks(
            p, source['blocks'])
        return layout(p, source['title'], source['description'], body, ld=[crumbs_ld(p, trail)])
    return build


def not_found():
    """One page for every unknown address, in all languages at once, with links that work from anywhere."""
    p = Page(DEFAULT_LANG, '404.html', absolute=True)
    parts = []
    for lang in SITE['languages']:
        q = Page(lang, '404.html', absolute=True)
        heading = 'h1' if lang == DEFAULT_LANG else 'h2'
        parts.append('<div lang="%s"><%s>%s</%s><p>%s</p><p><a class="btn btn-ink" href="%s">%s</a></p></div>' % (
            lang, heading, q.plain(NOT_FOUND['title']), heading, q.plain(NOT_FOUND['text']), q.href(''),
            q.plain(NOT_FOUND['home'])))
    slug = next(g for g in GAMES if g.get('featured'))['slug']
    body = '<section class="section lost"><div class="wrap narrow">%s<div class="lost-text">%s</div></div></section>' % (
        p.img('assets/games/%s/raccoon-search.webp' % slug, NOT_FOUND['alt'], 'lost-mascot', lazy=False),
        ''.join(parts))
    return layout(p, NOT_FOUND['title'], NOT_FOUND['text'], body, index=False, twins=False)


def pages():
    """Every page of one language: path -> builder."""
    found = {
        '': home, 'games/': games_index, 'studio/': studio, 'press/': press, 'contact/': contact,
        'privacy/': legal_page(SITE_PRIVACY, 'privacy/'), 'terms/': legal_page(TERMS, 'terms/'),
        'legal/': legal_page(LEGAL, 'legal/'),
    }
    for g in GAMES:
        if g.get('pages'):
            base = 'games/%s/' % g['slug']
            found[base] = lambda p, g=g: game_page(p, g)
            found[base + 'support/'] = lambda p, g=g: game_support(p, g)
            found[base + 'privacy/'] = lambda p, g=g: game_privacy(p, g)
    return found


def sitemap(paths):
    entries = []
    for path in paths:
        for lang in SITE['languages']:
            p = Page(lang, path)
            links = ''.join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (other, p.url(lang=other))
                            for other in SITE['languages'])
            links += '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % p.url(lang=DEFAULT_LANG)
            entries.append('<url><loc>%s</loc>%s</url>' % (p.url(), links))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n%s\n</urlset>\n' % '\n'.join(entries))


def main():
    listing = os.path.join(ROOT, '.generated')
    before = open(listing).read().split('\n') if os.path.exists(listing) else []
    found = pages()
    for lang in SITE['languages']:
        for path, build in found.items():
            p = Page(lang, path)
            write(p.full_path() + 'index.html', build(p))
    write('404.html', not_found())
    write('sitemap.xml', sitemap(found))
    write('robots.txt', 'User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n' % BASE)
    write('app-ads.txt', 'google.com, pub-7978043243292237, DIRECT, f08c47fec0942fa0\n')
    write('.nojekyll', '')
    write('site.webmanifest', json.dumps({
        'name': SITE['name'], 'short_name': SITE['name'], 'description': SITE['tagline'][DEFAULT_LANG],
        'start_url': BASE_PATH, 'display': 'browser', 'background_color': '#fbf7ee',
        'theme_color': SITE['theme_colour'],
        'icons': [{'src': BASE_PATH + 'assets/brand/icon-%d.png' % size, 'sizes': '%dx%d' % (size, size),
                   'type': 'image/png', 'purpose': 'any'} for size in (192, 512)],
    }, ensure_ascii=False, indent=2) + '\n')
    for old in before:                      # pages that no longer exist
        if old and old not in WRITTEN and os.path.exists(os.path.join(ROOT, old)):
            os.remove(os.path.join(ROOT, old))
    with open(listing, 'w') as f:
        f.write('\n'.join(WRITTEN) + '\n')
    print('%d files written' % len(WRITTEN))


if __name__ == '__main__':
    main()
