

import ipaddress
import re


def depuis_regex(motif, mode='match'):
    fonction = getattr(re.compile(motif), mode)
    return lambda chaine: fonction(chaine) is not None


def parseur_ipaddress(chaine):
    try:
        ipaddress.IPv4Address(chaine)
        return True
    except ValueError:
        return False

CIBLES = {
    'plaque':{
        'naive_sans_ancrage': depuis_regex(r'[A-Z]{2}-\d{3}-[A-Z]{2}'),
        'ancree_dollar': depuis_regex(r'^[A-Z]{2}-[0-9]{3}-[A-Z]{2}$'),
        'presque_stricte': depuis_regex(
    r'(?!SS|WW)[A-HJ-NP-TV-Z]{2}-(?!000)\d{3}-(?!SS)[A-HJ-NP-TV-Z]{2}', 'fullmatch'),
    },
    'ipv4': {
        'naive': depuis_regex(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$'),
        'stackoverflow': depuis_regex(
            r'^((25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(25[0-5]|2[0-4]\d|[01]?\d\d?)$'),
        'module_ipaddress': parseur_ipaddress,
    },

    'nir': {
        'quinze_chiffres': depuis_regex(r'^[12]\d{14}$'),
        'avec_mois' : depuis_regex(r'^[12]\d{2}(0[1-9]|1[0-2])\d{10}$'),
    },

    'email': {
        'classique_w': depuis_regex(r'^[\w.+-]+@[\w-]+\.[\w.-]+$'),
        'non_espaces': depuis_regex(r'^\S+@\S+\.\S+$'),
        'owasp': depuis_regex(
            r'^[a-zA-Z0-9_+&*-]+(?:\.[a-zA-Z0-9_+&*-]+)*@(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,7}$'
        ),


    }
}