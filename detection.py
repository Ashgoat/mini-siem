import ipaddress
import re
from collections import Counter
from typing import Iterable

IP_PATTERN = re.compile(r"\bfrom\s+([0-9.]+)\b")


def compter_tentatives(lignes: Iterable[str]) -> dict[str, int]:
    """Count failed-password log entries by valid source IPv4 address."""
    tentatives: Counter[str] = Counter()

    for ligne in lignes:
        if "Failed password" not in ligne:
            continue

        resultat_ip = IP_PATTERN.search(ligne)
        if not resultat_ip:
            continue

        try:
            ip = str(ipaddress.ip_address(resultat_ip.group(1)))
        except ValueError:
            continue

        tentatives[ip] += 1

    return dict(tentatives)


def detecter_brute_force(
    tentatives: dict[str, int], seuil: int = 5
) -> dict[str, int]:
    """Return source IPs whose failed-login count meets the threshold."""
    if seuil < 1:
        raise ValueError("Le seuil doit être supérieur ou égal à 1.")

    return {
        ip: compteur
        for ip, compteur in tentatives.items()
        if compteur >= seuil
    }
