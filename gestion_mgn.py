"""Contrôleur des fichiers .mgn : chargement du fichier choisi et édition de ses paramètres. Sans interface."""
import datetime
import logging
import os
import shutil

import google_io as g_io
from modeleGN import GN


def preparer_mgn_choisi(chemin_choisi: str, mon_gn: GN, m_print=print):
    """Place le .mgn choisi par l'utilisateur à l'emplacement de travail, avant le téléchargement.

    L'emplacement de travail (dossier local et nom de sauvegarde du GN) est celui que MAGnet compare au Drive.
    - s'il est vide, ou contient une version plus ancienne du même GN, le fichier choisi y est copié ;
    - s'il contient une version au moins aussi récente, c'est elle qui est utilisée ;
    - s'il contient un autre GN du même nom, ce fichier est renommé « ... (écarté le ...) » avant la copie.
    Le Drive est consulté ensuite : la plus récente des trois versions l'emporte.

    :param chemin_choisi: fichier .mgn sélectionné dans l'interface
    :param mon_gn: GN déjà chargé depuis ce fichier
    :param m_print: fonction d'affichage des messages à l'utilisateur
    :return: le GN à utiliser, ou None si le fichier de travail existant est illisible"""
    chemin_travail = mon_gn.get_chemin_local_archive()
    logging.info(f"mgn choisi : {chemin_choisi} (sauvegardé le {mon_gn.get_last_save()})")
    logging.info(f"emplacement de travail : {os.path.abspath(chemin_travail)}")

    if not os.path.exists(chemin_travail):
        logging.info("aucun fichier à l'emplacement de travail")
    elif os.path.samefile(chemin_choisi, chemin_travail):
        logging.info("le fichier choisi est déjà le fichier de travail")
        return mon_gn
    else:
        existant = GN.load(chemin_travail, m_print=m_print)
        if existant is None:
            logging.info("le fichier de travail existant est illisible : abandon")
            return None
        logging.info(f"fichier de travail existant, sauvegardé le {existant.get_last_save()}")

        if not mon_gn.est_le_meme_gn(existant):
            horodatage = datetime.datetime.now().strftime("%Y-%m-%d %H-%M-%S")
            chemin_ecarte = f"{chemin_travail[:-4]} (écarté le {horodatage}).mgn"
            os.replace(chemin_travail, chemin_ecarte)
            logging.info(f"autre GN du même nom, mis de côté : {chemin_ecarte}")
            m_print(f"Un autre GN du même nom a été mis de côté : {chemin_ecarte}")
        elif existant.get_last_save() >= mon_gn.get_last_save():
            logging.info("le fichier de travail est au moins aussi récent : il est utilisé")
            m_print(f"Une version au moins aussi récente existe, elle est utilisée : {chemin_travail}")
            return existant

    os.makedirs(os.path.dirname(chemin_travail) or os.curdir, exist_ok=True)
    shutil.copy2(chemin_choisi, chemin_travail)
    logging.info("fichier choisi copié à l'emplacement de travail")
    m_print(f"Le fichier choisi a été copié vers {chemin_travail}")
    return mon_gn


def charger_mgn_choisi(chemin: str, api_drive, m_print=print):
    """Charge la version la plus récente du GN : fichier choisi, dossier local ou Drive.

    :return: le GN, ou None s'il ne peut pas être lu"""
    gn = GN.load(chemin, m_print=m_print)
    if gn is not None:
        gn = preparer_mgn_choisi(chemin, gn, m_print=m_print)
    if gn is not None:
        gn = g_io.charger_gn_from_gn(gn, api_drive, m_print=m_print)
    return gn


def preparer_changements(gn: GN, config_parser, api_drive):
    """Contrôle la saisie de l'éditeur.

    :return: (nouveaux paramètres, ou None s'ils sont refusés ; résultats des tests)"""
    ok, resultats, nouveau = g_io.valider_config_parser(api_drive, config_parser)
    if not ok:
        return None, resultats
    # Ancien code : la date illisible est maintenant refusée par g_io.verifier_dict_config
    # if nouveau.get('date_gn', '') is None:
    #     return None, [["Date GN", "", "Date illisible"]]
    # non affiché par l'éditeur : on le conserve
    nouveau['dossier_local_fichier_sauvegarde'] = gn.dict_config['dossier_local_fichier_sauvegarde']
    return nouveau, resultats


def avertissement(gn: GN, nouveau: dict) -> str:
    """Message à faire confirmer si les fichiers changent de place ou de nom, sinon chaîne vide."""
    changements = [libelle for clef, libelle in [('dossier_output', "le dossier de sortie"),
                                                 ('nom_fichier_sauvegarde', "le nom de sauvegarde")]
                   if gn.dict_config.get(clef) != nouveau.get(clef)]
    if not changements:
        return ''
    return (f"Vous modifiez {' et '.join(changements)}.\n\n"
            "Si d'autres organisateurs utilisent MAGnet, prévenez-les du déplacement et du renommage "
            "des fichiers.\n\nConfirmer ?")


def enregistrer_dans_gn(gn: GN, nouveau: dict, api_drive, m_print=print) -> bool:
    """Enregistre les paramètres dans le GN et l'envoie sur le Drive.

    En cas d'échec de l'envoi, le GN et le fichier local sont remis dans leur état précédent.

    :return: False, sans rien enregistrer, si une version plus récente est apparue depuis l'ouverture"""
    derniere = g_io.charger_gn_from_gn(gn, api_drive, m_print=m_print)
    if derniere is None or derniere.get_last_save() != gn.get_last_save():
        return False

    ancien = gn.dict_config
    gn.dict_config = nouveau
    try:
        g_io.sauvegarder_et_uploader_gn(gn, api_drive, restaurer_si_echec=True)
    except Exception:
        gn.dict_config = ancien
        raise
    return True


def enregistrer_parametres(gn: GN, config_parser, api_drive, confirmer):
    """Valide, fait confirmer, enregistre et envoie les paramètres saisis.

    :param confirmer: fonction recevant un message et renvoyant True si l'utilisateur accepte
    :return: (statut, détails) ; statut vaut 'invalide', 'annule', 'perime' ou 'enregistre',
        et les détails sont les résultats des tests pour 'invalide'"""
    nouveau, resultats = preparer_changements(gn, config_parser, api_drive)
    if nouveau is None:
        return 'invalide', resultats
    if (texte := avertissement(gn, nouveau)) and not confirmer(texte):
        return 'annule', None
    if not enregistrer_dans_gn(gn, nouveau, api_drive):
        return 'perime', None
    return 'enregistre', None
