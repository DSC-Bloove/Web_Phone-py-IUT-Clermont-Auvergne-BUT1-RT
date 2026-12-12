# -*- coding: utf-8 -*-
"""R107 · Le téléphone en marche

Complétez les fonctions ci-dessous : remplacez « pass » par votre code, puis enregistrez (Ctrl+S).
Pour lancer le téléphone, ouvrez telephone.py dans VS Code et cliquez sur ▶ (page : http://127.0.0.1:8765).

Tant qu'une fonction n'est pas correcte, le téléphone utilise une version « démo ».
Quand elle réussit tous ses tests, le câble se branche.

« pass » veut dire « ne rien faire pour l'instant » : une fonction ne peut pas être vide.
Supprimez cette ligne et écrivez votre code à la place.

Une fonction renvoie son résultat avec « return » (pas avec print).
Gardez exactement les noms de fonctions et de paramètres de l'énoncé.
"""


# PARTIE 0 · Vos fonctions de la séance (copiez celles de votre TP)

def barres_wifi(signal):
    """Nombre de barres Wi-Fi : 75 à 100 -> 4 ; 50 à 74 -> 3 ; 25 à 49 -> 2 ; 0 à 24 -> 1."""
    if (signal >= 75):
        return 4
    elif (signal >= 50):
        return 3
    elif (signal >= 25):
        return 2
    else:
        return 1


def meilleur_point(s1, s2):
    """Renvoie "Borne 1", "Borne 2" ou "Égalité" (avec le É) selon le meilleur signal."""
    if (s1 > s2):
        return "Borne 1"
    elif (s2 > s1):
        return "Borne 2"
    else:
        return"Égalité"


def etat_batterie(pct, en_charge):
    """Renvoie "Pleine" (60 % ou plus), "Moyenne" (20 % ou plus),
    "Faible" (moins de 20 % ET en_charge vaut "oui"), sinon "Critique"."""
    if pct >= 60:
        return "Pleine"
    elif pct >= 20 : 
        return "Moyenne"
    elif pct < 20 and en_charge == "oui" : 
        return "Faible"
    else: 
        return "Critique"


# EXERCICE 1 · Envoyer un message

def peut_envoyer(pct, signal):
    """Renvoie True si le téléphone peut envoyer un message, sinon False.
    Il faut AU MOINS 10 % de batterie ET AU MOINS 2 barres de Wi-Fi.
    Indice : réutilisez votre fonction barres_wifi.
    Exemples : peut_envoyer(50, 80) -> True ; peut_envoyer(9, 80) -> False ; peut_envoyer(50, 20) -> False
    """
    if pct >= 10 and barres_wifi(signal) >= 2 :
        return True
    else : 
        return False


# EXERCICE 2 · L'autonomie

def recharger(pct, gain=10):
    """Recharge la batterie de « gain » points, sans dépasser 100.
    Le gain vaut 10 si on ne le précise pas (valeur par défaut).
    Exemples : recharger(85, 30) -> 100 ; recharger(40, 30) -> 70 ; recharger(50) -> 60
    """
    if pct + gain >= 100 : 
        return 100
    else: 
        return pct + gain 


def minutes_restantes(pct, conso):
    """Minutes restantes avant la panne : conso est la consommation en % par heure.
    Résultat entier (on arrondit vers le bas) : minutes_restantes(35, 12) -> 175
    """
    if pct <= 0 or conso <= 0:
        return 0
    return int(pct * 60 / conso)


def format_duree(minutes):
    """Transforme des minutes en texte : format_duree(175) -> "2 h 55 min" ; format_duree(59) -> "0 h 59 min"."""
    if minutes < 0:
        minutes = 0
    heures = minutes // 60
    reste = minutes % 60
    return str(heures) + " h " + str(reste) + " min"


def autonomie(pct, conso):
    """Renvoie l'autonomie sous forme de texte, en APPELANT les deux fonctions précédentes.
    autonomie(100, 25) -> "4 h 0 min"
    """
    minutes = minutes_restantes(pct, conso)
    return format_duree(minutes)


# EXERCICE 3 · Le film de la journée

def simuler(pct, conso, heures):
    """Simule des heures qui passent avec une BOUCLE : à chaque heure, la batterie perd « conso »,
    et elle ne descend jamais sous 0. Renvoie la batterie à la fin.
    Attention : le return se place APRÈS la boucle.
    Exemples : simuler(100, 10, 3) -> 70 ; simuler(20, 15, 3) -> 0 ; simuler(50, 0, 5) -> 50
    """
    batterie = pct

    for heure in range(heures):
        batterie = batterie - conso
        if batterie < 0:
            batterie = 0

    return batterie


# DÉFI · Deux téléphones (débloqué quand les exercices 1 à 3 sont réussis)

def message_possible(pct_a, signal_a, pct_b, signal_b):
    """Le téléphone A envoie un message au téléphone B.
    A doit pouvoir envoyer (peut_envoyer). B doit avoir plus de 0 % de batterie ET au moins 2 barres.
    Renvoie "Message envoyé", "Échec : téléphone A", "Échec : téléphone B" ou "Échec : les deux".
    Indice : calculez d'abord deux booléens, « a_ok » (A peut envoyer ?) et « b_ok » (B peut recevoir ?), puis comparez-les.
        """
    a_ok = peut_envoyer(pct_a, signal_a)
    b_ok = pct_b > 0 and barres_wifi(signal_b) >= 2

    if a_ok and b_ok:
        return "Message envoyé"
    elif not a_ok and not b_ok:
        return "Échec : les deux"
    elif not a_ok:
        return "Échec : téléphone A"
    else:
        return "Échec : téléphone B"
