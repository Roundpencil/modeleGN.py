# Propositions rédigées le 17/12/2026, NI APPLIQUÉES NI TESTÉES. Tout est en commentaire.
# Reprendre dans cet ordre (voir aussi la todo en tête de MAGnet_lib.py) :
#   1. historique des paramètres
#   2. renvoi vers le nouvel emplacement (ancien « 4b »)
#   3. confirmation avant de créer un nouveau GN quand aucune archive n'est trouvée
#   4. avertissement quand un .ini diffère du GN, avec renvoi
#   5. É14 et les dates, puis exécutable, manuel et publication
# Ne rien diffuser avant la fin de l'étape 4 : un poste ne suit un renvoi que si son MAGnet sait le faire.
# Le modèle 1.4.20261217 n'a pas été diffusé : on peut lui ajouter le champ sans nouvelle version
# (supprimer alors les .mgn de test déjà en 1.4.20261217, en local et sur le Drive de test).
#
# ---------------------------------------------------------------------------------------------------------
# ÉTAPE 1 : HISTORIQUE DES PARAMÈTRES
# ---------------------------------------------------------------------------------------------------------
#
# --- modeleGN.py, dans GN.__init__ (ajout) ---
#         self.historique_parametres = []  # changements de paramètres, du plus ancien au plus récent
#
# --- gestion_mgn.py ---
# def appliquer_parametres(gn: GN, nouveaux: dict, origine: str) -> list:
#     """Remplace les paramètres du GN et note chaque différence dans son historique.
#
#     :param origine: 'editeur' ou 'ini'
#     :return: les noms des paramètres modifiés, préfixés par leur section"""
#     def a_plat(dict_config):
#         # même présentation qu'un .ini : l'ordre des dossiers ne compte pas.
#         # La section fait partie de la clef : nom_fichier_sauvegarde existe dans les deux sections.
#         config = g_io.creer_configparser(dict_config)
#         return {f"{section}.{clef}": valeur
#                 for section in config.sections() for clef, valeur in config.items(section)}
#
#     avant, apres = a_plat(gn.dict_config), a_plat(nouveaux)
#     modifies = sorted(clef for clef in avant.keys() | apres.keys() if avant.get(clef) != apres.get(clef))
#     date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
#     gn.historique_parametres += [{'date': date, 'parametre': clef, 'ancien': avant.get(clef),
#                                   'nouveau': apres.get(clef), 'origine': origine} for clef in modifies]
#     gn.dict_config = nouveaux
#     return modifies
#
#
# def charger_gn_depuis_ini(dict_config: dict, api_drive, m_print=print):
#     """Charge la dernière version du GN, puis lui applique les paramètres du .ini."""
#     gn = g_io.charger_gn_from_dict(dict_config, api_drive, m_print=m_print, updater_dict_config=False)
#     if gn is None:
#         chemin = os.path.join(dict_config['dossier_local_fichier_sauvegarde'],
#                               normaliser_nom_gn(dict_config['nom_fichier_sauvegarde']))
#         # un fichier présent mais illisible ne doit pas être remplacé par un GN vide
#         return None if os.path.exists(chemin) else GN(dict_config=dict_config)
#     appliquer_parametres(gn, dict_config, 'ini')
#     return gn
#
# --- gestion_mgn.enregistrer_dans_gn ---
# remplacer
#     ancien = gn.dict_config
#     gn.dict_config = nouveau
# par
#     ancien, taille = gn.dict_config, len(gn.historique_parametres)
#     appliquer_parametres(gn, nouveau, 'editeur')
# et ajouter, à la restauration après un envoi raté :
#     del gn.historique_parametres[taille:]
#
# --- MAGnet_lib.py ---
# remplacer les deux appels à g_io.charger_gn_from_dict(...) de la génération depuis un .ini par
#     gestion_mgn.charger_gn_depuis_ini(dict_config, api_drive, m_print=m_print)
# et, dans « repartir de zéro » :
#         if ancien:
#             new_gn.identifiant = ancien.identifiant
#             new_gn.historique_parametres = ancien.historique_parametres
#
# Tests : changement noté depuis l'éditeur et depuis un .ini ; renommage avec un dossier local renseigné ;
# aucun bruit si seul l'ordre des dossiers change ; rien de noté après un envoi raté ; historique conservé
# en repartant de zéro.
#
# ---------------------------------------------------------------------------------------------------------
# ÉTAPE 2 : RENVOI DEPUIS L'ÉDITEUR
# ---------------------------------------------------------------------------------------------------------
# A adapter à l'étape 1 : le déplacement se déduit des paramètres renvoyés par appliquer_parametres
# (Essentiels.dossier_output, Essentiels.nom_fichier_sauvegarde), pour que le .ini réutilise le même envoi.
#
# --- gestion_mgn.py (import tempfile) ---
# def envoyer_renvoi(gn: GN, ancien_dossier: str, ancien_nom: str, api_drive):
#     """Dépose à l'ancien emplacement une copie du GN, qui contient ses nouveaux paramètres."""
#     with tempfile.TemporaryDirectory() as dossier:
#         chemin = os.path.join(dossier, ancien_nom)
#         gn.save(chemin)  # la date de sauvegarde ne change pas
#         g_io.uploader_archive(chemin, ancien_dossier, api_drive, current_date=gn.get_last_save())
#
#
# def _emplacement(gn: GN):
#     return gn.get_dossier_outputs_drive(), gn.get_nom_fichier_sauvegarde()
#
#
# def charger_en_suivant_les_renvois(gn: GN, api_drive, m_print=print):
#     """Charge la dernière version du GN, même s'il a été déplacé ou renommé."""
#     visites = set()
#     while gn is not None and _emplacement(gn) not in visites:
#         depart = _emplacement(gn)
#         visites.add(depart)  # évite de tourner en rond si le GN est revenu à un ancien emplacement
#         gn = g_io.charger_gn_from_gn(gn, api_drive, m_print=m_print)
#         if gn is None or _emplacement(gn) == depart:
#             break
#         m_print("Ce GN a été déplacé ou renommé : recherche au nouvel emplacement")
#         renvoi = os.path.join(gn.get_dossier_local_fichier_sauvegarde(), depart[1])
#         gn = preparer_mgn_choisi(renvoi, gn, m_print=m_print)
#     return gn
#
# Dans charger_mgn_choisi, remplacer g_io.charger_gn_from_gn(...) par charger_en_suivant_les_renvois(...).
#
# Fin de enregistrer_parametres (statut supplémentaire 'renvoi_echoue') :
#     ancien_dossier, ancien_nom = _emplacement(gn)
#     if not enregistrer_dans_gn(gn, nouveau, api_drive):
#         return 'perime', None
#     if _emplacement(gn) != (ancien_dossier, ancien_nom):
#         try:
#             envoyer_renvoi(gn, ancien_dossier, ancien_nom, api_drive)
#         except Exception as e:  # le GN est déjà enregistré : on prévient, sans revenir en arrière
#             return 'renvoi_echoue', e
#     return 'enregistre', None
#
# --- IHM_4_editer_config.enregistrer_dans_gn ---
#         elif statut == 'renvoi_echoue':
#             messagebox.showwarning("Renvoi non envoyé",
#                                    "Le GN est enregistré, mais les autres postes ne seront pas redirigés. "
#                                    f"Prévenez les autres organisateurs.\n{details}")
#
# Tests (faux Drive) : renommage, changement de dossier, génération faite après le déplacement, échec de
# l'envoi du renvoi.
