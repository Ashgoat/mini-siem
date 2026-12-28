import unittest

from detection import compter_tentatives, detecter_brute_force


class TestDetection(unittest.TestCase):
    def test_compter_tentatives_pour_une_ip(self):
        lignes = [
            "Failed password for admin from 192.168.1.10",
            "Failed password for root from 192.168.1.10",
            "Failed password for user from 192.168.1.10",
        ]
        self.assertEqual(compter_tentatives(lignes), {"192.168.1.10": 3})

    def test_ignorer_connexions_reussies(self):
        lignes = ["Accepted password for admin from 192.168.1.10"]
        self.assertEqual(compter_tentatives(lignes), {})

    def test_compter_plusieurs_adresses(self):
        lignes = [
            "Failed password for admin from 192.168.1.10",
            "Failed password for admin from 10.0.0.8",
            "Failed password for admin from 10.0.0.8",
        ]
        self.assertEqual(
            compter_tentatives(lignes),
            {"192.168.1.10": 1, "10.0.0.8": 2},
        )

    def test_ignorer_adresse_ip_invalide(self):
        lignes = ["Failed password for admin from 999.999.999.999"]
        self.assertEqual(compter_tentatives(lignes), {})

    def test_detecter_brute_force_au_seuil(self):
        self.assertEqual(
            detecter_brute_force({"192.168.1.10": 5}),
            {"192.168.1.10": 5},
        )

    def test_ne_pas_signaler_sous_le_seuil(self):
        self.assertEqual(detecter_brute_force({"192.168.1.10": 4}), {})

    def test_seuil_personnalisable(self):
        self.assertEqual(
            detecter_brute_force({"192.168.1.10": 3}, seuil=3),
            {"192.168.1.10": 3},
        )

    def test_refuser_un_seuil_invalide(self):
        with self.assertRaises(ValueError):
            detecter_brute_force({}, seuil=0)


if __name__ == "__main__":
    unittest.main()
