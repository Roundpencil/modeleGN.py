import configparser
from tkinter import ttk, messagebox, filedialog
import tkinter as tk

import IHM_2_generation
import IHM_4_editer_config
import google_io as g_io
import lecteurGoogle
from IHM_lib import ToolTip, GidEntry

# addresse_fiche_intrigue = "https://docs.google.com/document/d/1TeZ6FQafiHyRAJb61wSI6NKTAXHioSI5RmKkgxkqU10"
# addresse_fiche_perso = "https://docs.google.com/document/d/1ZfbzOmGkbVEPzn_u1h6M6JZBZyMcYKgMcqL55k996uw"
# addresse_fiche_evenement = "https://docs.google.com/document/d/1EkEhr6ZwqbpQIZFJxwYC3nt3QA1Fu3L3OezzgMPgMxg/edit"
# addresse_fiche_objet = "https://docs.google.com/document/d/1zUwBTLSwDDt4Pu5T-_JikkzrUVPj9Cdx5O2_iKPNrnM"
# addresse_fichier_pj_pnj = "https://docs.google.com/spreadsheets/d/1eMcP6yyQOX6RmFzkzFB-9BuOOB7ClnjYDwpnZFX5jpU"
# addresse_fichier_factions = \
#     "https://docs.google.com/document/d/1Y4LjLqmdyyZF7KzOLzufHsj4Ufl2npd-UW5cb_EWwhk/edit?usp=sharing"

addresse_fiche_intrigue = "1TeZ6FQafiHyRAJb61wSI6NKTAXHioSI5RmKkgxkqU10"
addresse_fiche_perso = "1ZfbzOmGkbVEPzn_u1h6M6JZBZyMcYKgMcqL55k996uw"
addresse_fiche_evenement = "1EkEhr6ZwqbpQIZFJxwYC3nt3QA1Fu3L3OezzgMPgMxg"
addresse_fiche_objet = "1zUwBTLSwDDt4Pu5T-_JikkzrUVPj9Cdx5O2_iKPNrnM"
addresse_fichier_pj_pnj = "1eMcP6yyQOX6RmFzkzFB-9BuOOB7ClnjYDwpnZFX5jpU"
addresse_fichier_factions = "1Y4LjLqmdyyZF7KzOLzufHsj4Ufl2npd-UW5cb_EWwhk"


class WizzardGN(ttk.Frame):
    def __init__(self, parent, api_drive, api_doc, api_sheets):
        super().__init__(parent)
        self.api_sheets = api_sheets
        self.api_doc = api_doc
        self.api_drive = api_drive
        self.winfo_toplevel().title("Création d'un nouveau GN...")
        self.grid_propagate(True)
        # self.winfo_toplevel().geometry("665x535")

        # (previous widget definitions remain the same)

        # Nom fichier de sauvegarde
        nom_fichier_sauvegarde_label = tk.Label(self, text="Nom fichier de sauvegarde :")
        nom_fichier_sauvegarde_label.grid(column=0, row=10, sticky=tk.W, columnspan=1)
        self.nom_fichier_sauvegarde_entry = tk.Entry(self, width=50)
        self.nom_fichier_sauvegarde_entry.grid(column=1, row=10, columnspan=2, padx=(0, 10))
        # nom_fichier_sauvegarde_tooltip = tk.Label(self, text="?")
        nom_fichier_sauvegarde_tooltip = tk.Label(self, text="?",
                                                  font=("Arial", 14, "bold"),  # Larger, bold font
                                                  bd=2,  # Add border width
                                                  relief="solid",  # Solid border
                                                  padx=5, pady=5)  # Padding inside the label
        nom_fichier_sauvegarde_tooltip.grid(column=4, row=10, sticky=tk.W, columnspan=1)
        ToolTip(nom_fichier_sauvegarde_tooltip, "Nom du fichier mgn qui sera créé. \n "
                                                "Ce fichier sera utilisé pour accélérer les génerations "
                                                "(ne pas lire ce qui n'a pas changé) et stoqué en ligne "
                                                "parmi les fichiers de sortie")

        # Date GN en Français (vide si non utilisée) with checkbox
        self.date_gn_checkbox_var = tk.BooleanVar(value=False)

        date_gn_checkbox = tk.Checkbutton(self, text="Date GN en Français (vide si non utilisée):",
                                          variable=self.date_gn_checkbox_var, command=self.toggle_date_gn_entry)
        date_gn_checkbox.grid(column=0, row=20, columnspan=2, sticky=tk.W, pady=(10, 3))
        self.date_gn_entry = tk.Entry(self)
        self.date_gn_entry.grid(column=2, row=20, pady=(10, 3), sticky=tk.W, padx=(0, 10), columnspan=2)
        self.date_gn_entry['state'] = 'disabled'
        date_gn_tooltip = tk.Label(self, text="?",
                                   font=("Arial", 14, "bold"),  # Larger, bold font
                                   bd=2,  # Add border width
                                   relief="solid",  # Solid border
                                   padx=5, pady=5)  # Padding inside the label
        date_gn_tooltip.grid(column=4, row=20, sticky=tk.W, columnspan=1)
        ToolTip(date_gn_tooltip, "Si la date est remplie : \n"
                                 " - Le GN aura lieu en jeu à cette date (ex : 13 février 1965)\n"
                                 " - Chaque fois qu'une intrigue fera référence à une date par \"Il y a...\" "
                                 "cette date sera convertie en \"vraie\" date dans les squelettes générés par MAGnet \n"
                                 " - Il sera possible d'utiliser des balises dates pour dater précisément "
                                 "certaines scènes\n"
                                 "\n"
                                 "Format de la date :\n"
                                 " - Le jour, le mois et l'année sont obligatoires (ex : 13 février 1965, 13/02/1965)\n"
                                 " - L'heure est facultative (ex : 13 février 1965 18h00). Elle sert à classer les scènes "
                                 "d'un même jour, par exemple \"aujourd'hui à 17h\" et \"il y a 5 minutes\"\n"
                                 " - L'année s'écrit telle quelle, même très ancienne ou très lointaine : "
                                 "13 février 450, 12/05/45 (an 45), 15 mars -44 (avant l'an 1), 1 mai 12000\n"
                                 "\n"
                                 "Si la date est vide, toutes les dates seront en \"il y a ...\", dans les intrigues "
                                 "comme dans les squelettes. \n"
                                 "C'est utile pour les GN dont l'univers n'utilise pas notre calendrier : dans Star Wars, "
                                 "par exemple, \"12 janvier\" n'a aucun sens.")

        # Création fichiers
        self.creation_fichiers_var = tk.StringVar()
        self.creation_fichiers_var.set(1)
        creation_fichiers_options = [("Création automatique par MAGnet des fichiers dans le dossier google drive "
                                      "dont l'URL est ci-dessous ", 1),
                                     ("Création et saisie manuelle des fichiers et de leurs adresses"
                                      " par l'utilisateur", 0)]
        for text, value in creation_fichiers_options:
            tk.Radiobutton(self, text=text, variable=self.creation_fichiers_var, value=value,
                           command=self.toggle_creation_fichiers_entry).grid(column=0, row=30 + value, sticky=tk.W,
                                                                             columnspan=2)
        # Entry for Creation fichiers
        self.creation_fichiers_entry = GidEntry(self, state="normal")
        self.creation_fichiers_entry.grid(column=0, row=32, columnspan=3, sticky=tk.EW, padx=(10, 10), pady=(3, 10))
        self.creation_fichiers_entry['state'] = 'normal'
        creation_fichiers_tooltip = tk.Label(self, text="?",
                                             font=("Arial", 14, "bold"),  # Larger, bold font
                                             bd=2,  # Add border width
                                             relief="solid",  # Solid border
                                             padx=5, pady=5)  # Padding inside the label
        creation_fichiers_tooltip.grid(column=4, row=30, sticky=tk.W, columnspan=1)
        texte_tooltip_creation = """Création et saisie manuelle des fichiers : Cette option permet de réutiliser des 
        dossiers Intrigues / Personnages/ Evénèements / Objets 
        prééxistants sur le dire. Si elle est choisie, il sera demandé de les 
        saisir une par une dans l'écran suivant.\n
        Création automatique par MAGnet des fichiers : si cette option est choisie, 
        MAGnet créera automatiquement structure des dossiers nécessaire 
        et y copiera les modèles de fichiers pour permettre de commencer à écrire de 
        suite. C'est la solution la plus simple, dans laquelle il n'y a qu'à indiquer 
        l'url ou l'ID do dossier google drive où seront créé les fichiers."""
        ToolTip(creation_fichiers_tooltip, texte_tooltip_creation)

        # paramètres avancés
        self.avance = False
        self.panel_avance = ttk.Labelframe(self, text="Paramètres avancés")
        # self.container_avance = tk.Frame(self)
        # self.panel_avance = ttk.Labelframe(self.container_avance, text="Paramètres avancés")
        # self.panel_avance.grid(row=0, columnspan=4, sticky=tk.NSEW)
        self.bouton_avance = tk.Button(self, text="Afficher les paramètres avancés", command=self.toggle_avance)
        self.bouton_avance.grid(column=0, row=40)
        avance_tooltip = tk.Label(self, text="?",
                                  font=("Arial", 14, "bold"),
                                  bd=2,
                                  relief="solid",
                                  padx=5, pady=5)
        avance_tooltip.grid(column=4, row=40, sticky=tk.W, columnspan=1)
        ToolTip(avance_tooltip,
                "Afficher ou masquer les paramètres avancés pour personnaliser davantage la configuration.")

        # Mode association
        mode_association_label = tk.Label(self.panel_avance, text="Mode association:")
        mode_association_label.grid(column=0, row=35, sticky=tk.W)
        self.mode_association_var = tk.StringVar()
        self.mode_association_var.set("0 - Automatique")
        mode_association_options = ["0 - Automatique", "1 - Manuel via fiches"]
        mode_association_dropdown = ttk.Combobox(self.panel_avance, textvariable=self.mode_association_var,
                                                 values=mode_association_options, state="readonly")
        mode_association_dropdown.grid(column=1, row=35, columnspan=4)
        mode_association_tooltip = tk.Label(self.panel_avance, text="?",
                                            font=("Arial", 14, "bold"),
                                            bd=2,
                                            relief="solid",
                                            padx=5, pady=5)
        mode_association_tooltip.grid(column=5, row=35, sticky=tk.E)
        ToolTip(mode_association_tooltip,
                """\tDans l'immense majorité des cas, il est conseillé d'utiliser le mode Automatique.
                En mode “automatique”, les intrigues sont écrites en utilisant directement le nom des personnages, et 
                les rôles portent les mêmes noms que les personnages auxquels ils seront associés, 
                sans étape supplémentaire à réaliser. 
                En mode “manuel via fiche”, les intrigues peuvent être écrites en donnant des noms génériques aux roles 
                impliqués (PJ1, PJ2, etc. ou bien “celui qui écoute aux portes”, par exemple), et en mettant à plus 
                tard le fait de décider quel personnage sera finalement impliqué dans les scènes, en remplissant une
                colonne supplémentaire dans les "tableaux personnages" des fiches intrigues.
                Plus d'informations dans le manuel dans les définitions puis dans "Mode d'association" """)

        # # Mode de saisie des personnages

        # Utiliser un fichier des PJs et des PNJs
        self.utilisation_fichier_pjs_pnjs_var = tk.BooleanVar(value=True)
        utilisation_fichier_pjs_pnjs_checkbox = tk.Checkbutton(self.panel_avance,
                                                               text="Utiliser un fichier des PJs et des PNJs",
                                                               variable=self.utilisation_fichier_pjs_pnjs_var)
        utilisation_fichier_pjs_pnjs_checkbox.grid(column=0, row=40, sticky=tk.W, pady=(10, 3),
                                                   columnspan=2)
        utilisation_fichier_pjs_pnjs_tooltip = tk.Label(self.panel_avance, text="?",
                                                        font=("Arial", 14, "bold"),
                                                        bd=2,
                                                        relief="solid",
                                                        padx=5, pady=5)
        utilisation_fichier_pjs_pnjs_tooltip.grid(column=5, row=40, sticky=tk.E)
        ToolTip(utilisation_fichier_pjs_pnjs_tooltip,
                """\tL'utilisation d'un fichier des PJs et PNJs permet d'utiliser un fichier Google sheets pour 
                déclarer facilement l'ensemble des noms des PJs et PNJs (présents en jeu ou juste dans les back) 
                qui serviront de base de référence des noms de MAGnet.
                Ce fichier peut contenir toutes les colonnes nécessaires au suivi administratif du jeu (ex : état 
                d'envoi des documents, des paiements, etc.) ou des onglets supplémentaires, sans impact sur le 
                fonctionnement de MAGnet, pour regrouper au même endroit toutes les options clefs. 
                Depuis la version 1.2 de MAGnet, c'est la méthode  largement recommandée, les autres options ayant une 
                ergonomie beaucoup plus compliquée.
                """)

        # Utiliser un fichier faction
        self.utilisation_fichier_factions_var = tk.BooleanVar(value=True)
        utilisation_fichier_factions_checkbox = tk.Checkbutton(self.panel_avance, text="Utiliser un fichier factions",
                                                               variable=self.utilisation_fichier_factions_var)
        utilisation_fichier_factions_checkbox.grid(column=0, row=50, sticky=tk.W, pady=(10, 3),
                                                   columnspan=2)
        utilisation_fichier_factions_tooltip = tk.Label(self.panel_avance, text="?",
                                                        font=("Arial", 14, "bold"),
                                                        bd=2,
                                                        relief="solid",
                                                        padx=5, pady=5)
        utilisation_fichier_factions_tooltip.grid(column=5, row=50, sticky=tk.E)
        ToolTip(utilisation_fichier_factions_tooltip,
                """\tLe fichier des factions permet de gérer l'ajout en masses de personnages dans une scène. 
                S'il est vide ou non utilisé, cela n'a aucun impact""")

        # Nombre de dossiers Intrigues
        nombre_dossiers_intrigues_label = tk.Label(self.panel_avance, text="Nombre de dossiers Intrigues:")
        nombre_dossiers_intrigues_label.grid(column=0, row=65, sticky=tk.W, pady=(10, 3))
        self.nombre_dossiers_intrigues_spinbox = tk.Spinbox(self.panel_avance, from_=1, to=100, width=5)
        self.nombre_dossiers_intrigues_spinbox.grid(column=1, row=65, pady=(10, 3))
        nombre_dossiers_intrigues_tooltip = tk.Label(self.panel_avance, text="?",
                                                     font=("Arial", 14, "bold"),
                                                     bd=2,
                                                     relief="solid",
                                                     padx=5, pady=5)
        nombre_dossiers_intrigues_tooltip.grid(column=5, row=65, sticky=tk.E)
        ToolTip(nombre_dossiers_intrigues_tooltip,
                """\t Indiquez le nombre de dossiers d'intrigues à créer (minimum 1) où les fiches intrigues seront 
                lues par MAGnet. .
                Dans la plupart des cas, un seul suffit, mais, pour des raisons d'organisation, vous pouvez faire le 
                choix de les classer en plusieurs dossiers.""")

        # Nombre de dossiers Evenements
        nombre_dossiers_evenements_label = tk.Label(self.panel_avance, text="Nombre de dossiers Evenements:")
        nombre_dossiers_evenements_label.grid(column=0, row=70, sticky=tk.W, pady=(10, 3))
        self.nombre_dossiers_evenements_spinbox = tk.Spinbox(self.panel_avance, from_=0, to=100, width=5)
        self.nombre_dossiers_evenements_spinbox.grid(column=1, row=70, pady=(10, 3))
        self.nombre_dossiers_evenements_spinbox.delete(0, "end")  # Clear any existing value
        self.nombre_dossiers_evenements_spinbox.insert(0, 1)  # Insert the default value
        nombre_dossiers_evenements_tooltip = tk.Label(self.panel_avance, text="?",
                                                      font=("Arial", 14, "bold"),
                                                      bd=2,
                                                      relief="solid",
                                                      padx=5, pady=5)
        nombre_dossiers_evenements_tooltip.grid(column=5, row=70, sticky=tk.E)
        ToolTip(nombre_dossiers_evenements_tooltip,
                """\tIndiquez le nombre de dossiers à créer où seront lues des fiches événements.
                Ce paramètre n'est utile que si vous souhaitez créer des fiches évènements. 
                Cependant, disposer d'un dossier et ne rien y mettre n'a aucun impact, et laisse des possibilités 
                ouvertes. 
                """)

        # Nombre de dossiers Objet
        nombre_dossiers_objet_label = tk.Label(self.panel_avance, text="Nombre de dossiers Objet:")
        nombre_dossiers_objet_label.grid(column=0, row=80, sticky=tk.W, pady=(10, 3))
        self.nombre_dossiers_objet_spinbox = tk.Spinbox(self.panel_avance, from_=0, to=100, width=5)
        self.nombre_dossiers_objet_spinbox.grid(column=1, row=80, pady=(10, 3))
        self.nombre_dossiers_objet_spinbox.delete(0, "end")  # Clear any existing value
        self.nombre_dossiers_objet_spinbox.insert(0, 1)  # Insert the default value
        nombre_dossiers_objet_tooltip = tk.Label(self.panel_avance, text="?",
                                                 font=("Arial", 14, "bold"),
                                                 bd=2,
                                                 relief="solid",
                                                 padx=5, pady=5)
        nombre_dossiers_objet_tooltip.grid(column=5, row=80, sticky=tk.E)
        ToolTip(nombre_dossiers_objet_tooltip,
                """\tIndiquez le nombre de dossiers à créer où seront lues des fiches objets.
                Ce paramètre n'est utile que si vous souhaitez créer des fiches objets. 
                Cependant, disposer d'un dossier et ne rien y mettre n'a aucun impact, et laisse des possibilités 
                ouvertes. 
                """)

        # Nombre de dossiers PJs
        nombre_dossiers_pjs_label = tk.Label(self.panel_avance, text="Nombre de dossiers PJs:")
        nombre_dossiers_pjs_label.grid(column=0, row=90, sticky=tk.W, pady=(10, 3))
        self.nombre_dossiers_pjs_spinbox = tk.Spinbox(self.panel_avance, from_=0, to=100, width=5)
        self.nombre_dossiers_pjs_spinbox.grid(column=1, row=90, pady=(10, 3))
        self.nombre_dossiers_pjs_spinbox.delete(0, "end")  # Clear any existing value
        self.nombre_dossiers_pjs_spinbox.insert(0, 1)  # Insert the default value
        nombre_dossiers_pjs_tooltip = tk.Label(self.panel_avance, text="?",
                                               font=("Arial", 14, "bold"),
                                               bd=2,
                                               relief="solid",
                                               padx=5, pady=5)
        nombre_dossiers_pjs_tooltip.grid(column=5, row=90, sticky=tk.E)
        ToolTip(nombre_dossiers_pjs_tooltip,
                """\tIndiquez le nombre de dossiers à créer où seront lues des fiches pjs sources.
                Ce paramètre n'est utile que si vous souhaitez créer des fiches pj source. 
                Cependant, disposer d'un dossier et ne rien y mettre n'a aucun impact, et laisse des possibilités 
                ouvertes. 
                """)

        # Nombre de dossiers PNJs
        nombre_dossiers_pnjs_label = tk.Label(self.panel_avance, text="Nombre de dossiers PNJs:")
        nombre_dossiers_pnjs_label.grid(column=0, row=100, sticky=tk.W, pady=(10, 3))
        self.nombre_dossiers_pnjs_spinbox = tk.Spinbox(self.panel_avance, from_=0, to=100, width=5)
        self.nombre_dossiers_pnjs_spinbox.grid(column=1, row=100, pady=(10, 3))
        self.nombre_dossiers_pnjs_spinbox.delete(0, "end")  # Clear any existing value
        self.nombre_dossiers_pnjs_spinbox.insert(0, 1)  # Insert the default value
        nombre_dossiers_pnjs_tooltip = tk.Label(self.panel_avance, text="?",
                                                     font=("Arial", 14, "bold"),
                                                     bd=2,
                                                     relief="solid",
                                                     padx=5, pady=5)
        nombre_dossiers_pnjs_tooltip.grid(column=5, row=100, sticky=tk.E)
        ToolTip(nombre_dossiers_pnjs_tooltip, 
                """\tIndiquez le nombre de dossiers à créer où seront lues des fiches pnjs sources.
                Ce paramètre n'est utile que si vous souhaitez créer des fiches pnj source. 
                Cependant, disposer d'un dossier et ne rien y mettre n'a aucun impact, et laisse des possibilités 
                ouvertes. 
                """)
        
        # OK and Annuler buttons
        ok_button = tk.Button(self, text="Suivant >", command=self.on_ok_click)
        ok_button.grid(column=0, row=1200, pady=10)
        # annuler_button = tk.Button(self, text="Annuler", command=self.on_annuler_click)
        # annuler_button.grid(column=1, row=120, pady=10)

    def toggle_avance(self):
        if self.avance:
            self.panel_avance.grid_forget()
            # self.container_avance.grid_forget()
            self.bouton_avance['text'] = "Afficher les paramètres avancés"
            self.avance = False
            self.update()
        else:
            self.panel_avance.grid(column=0, columnspan=5, row=45, sticky=tk.EW, padx=(10, 10), pady=(10, 10))
            # self.container_avance.grid(column=0, columnspan=4, row=45, sticky=tk.EW, padx=(10, 10), pady=(10, 10))
            self.bouton_avance['text'] = "Masquer les paramètres avancés"
            self.avance = True

    def toggle_creation_fichiers_entry(self):
        if self.creation_fichiers_var.get() == "0":
            self.creation_fichiers_entry.config(state='disabled')
        else:
            self.creation_fichiers_entry.config(state='normal')

    def toggle_date_gn_entry(self):
        if self.date_gn_checkbox_var.get():
            # self.date_gn_entry.delete(0, 'end')
            self.date_gn_entry.config(state='normal')
        else:
            self.date_gn_entry.config(state='disabled')

    def on_ok_click(self):
        # on refuse une date illisible avant de créer quoi que ce soit sur le Drive
        if self.date_gn_checkbox_var.get() and g_io.date_gn_illisible(self.date_gn_entry.get()):
            messagebox.showerror("Erreur", "La date du GN est illisible : le jour, le mois et l'année sont "
                                           "obligatoires (ex : 12 mai 2030).\n"
                                           "Corrigez-la, ou décochez la case si le GN n'a pas de date.")
            return
        creer_fichier = self.creation_fichiers_var.get() == '1'
        nom_parent = self.creation_fichiers_entry.get()

        if creer_fichier:
            nom_parent, nom_valide = g_io.extraire_id_google_si_possible(nom_parent)
            if not nom_valide:
                messagebox.showerror("Erreur", "Le nom du dossier spécifié pour créer les fichiers n'est pas valide")
                return

            # vérifier qu'il y a un fichier de sauvegarde >> popup sinon
            # print(f"nom fichier sauvegarde = {self.nom_fichier_sauvegarde_entry.get()} / "
            #       f"{self.nom_fichier_sauvegarde_entry['text']}")
            if len(self.nom_fichier_sauvegarde_entry.get()) == 0:
                messagebox.showerror("Erreur", "Vous avez demandé à ce que tout soit créé automatiquement "
                                               "mais aucun nom de fichier de sauvegarde n'a été fourni")
                return

            # si création d'un fichier, vérifier que le dossier parent existe,
            # sinon pop up d'erreur et on quitte

            ok, erreur = g_io.verifier_acces_fichier(self.api_drive, nom_parent)
            if not ok:
                messagebox.showerror("Erreur", f"Impossible de créer les fichiers \n {erreur}")
                return

        dict_essentiels = {}
        dict_optionnels = {}

        nb_intrigues = int(self.nombre_dossiers_intrigues_spinbox.get())
        # print(f"nib i = {nb_intrigues}")
        for i in range(nb_intrigues):
            if creer_fichier:
                current_dossier = g_io.creer_dossier_drive(self.api_drive, nom_parent,
                                                           f"Intrigues {i + 1 if nb_intrigues > 1 else ''}")
                dict_essentiels[f"id_dossier_intrigues_{i + 1}"] = current_dossier
                g_io.copier_fichier_vers_dossier(self.api_drive, addresse_fiche_intrigue, current_dossier)
            else:
                dict_essentiels[f"id_dossier_intrigues_{i + 1}"] = ""

        if creer_fichier:
            dict_essentiels['dossier_output_squelettes_pjs'] = g_io.creer_dossier_drive(self.api_drive, nom_parent,
                                                                                        "Output")
        else:
            dict_essentiels['dossier_output_squelettes_pjs'] = ""
        dict_essentiels['mode_association'] = self.mode_association_var.get()
        dict_essentiels['nom_fichier_sauvegarde'] = self.nom_fichier_sauvegarde_entry.get()

        nb_evenements = int(self.nombre_dossiers_evenements_spinbox.get())
        for i in range(nb_evenements):
            current_dossier = ""
            if creer_fichier:
                current_dossier = g_io.creer_dossier_drive(self.api_drive, nom_parent,
                                                           f"Evènements"
                                                           f"{i + 1 if nb_evenements > 1 else ' (si nécessaire)'}")
                g_io.copier_fichier_vers_dossier(self.api_drive, addresse_fiche_evenement, current_dossier)
            dict_optionnels[f"id_dossier_evenements_{i + 1}"] = current_dossier

        nb_objets = int(self.nombre_dossiers_objet_spinbox.get())
        for i in range(nb_objets):
            current_dossier = ""
            if creer_fichier:
                current_dossier = g_io.creer_dossier_drive(self.api_drive, nom_parent,
                                                           f"Objets "
                                                           f"{i + 1 if nb_objets > 1 else ' (si nécessaire)'}")
                g_io.copier_fichier_vers_dossier(self.api_drive, addresse_fiche_objet, current_dossier)
            dict_optionnels[f"id_dossier_objets_{i + 1}"] = current_dossier

        nb_pjs = int(self.nombre_dossiers_pjs_spinbox.get())
        for i in range(nb_pjs):
            current_dossier = ""
            if creer_fichier:
                current_dossier = g_io.creer_dossier_drive(self.api_drive, nom_parent,
                                                           f"Fiches PJs "
                                                           f"{i + 1 if nb_pjs > 1 else ' (si nécessaire)'}")
                g_io.copier_fichier_vers_dossier(self.api_drive, addresse_fiche_perso, current_dossier)
            dict_optionnels[f"id_dossier_pjs_{i + 1}"] = current_dossier

        nb_pnjs = int(self.nombre_dossiers_pnjs_spinbox.get())
        for i in range(nb_pnjs):
            current_dossier = ""
            if creer_fichier:
                current_dossier = g_io.creer_dossier_drive(self.api_drive, nom_parent,
                                                           f"Fiches PNJs "
                                                           f"{i + 1 if nb_pnjs > 1 else ' (si nécessaire)'}")
                g_io.copier_fichier_vers_dossier(self.api_drive, addresse_fiche_perso, current_dossier)
            dict_optionnels[f"id_dossier_pnjs_{i + 1}"] = current_dossier

        if self.utilisation_fichier_factions_var.get():
            id_factions = ""
            if creer_fichier:
                id_factions = g_io.copier_fichier_vers_dossier(self.api_drive, addresse_fichier_factions, nom_parent)
            dict_optionnels["id_factions"] = id_factions

        if self.utilisation_fichier_pjs_pnjs_var.get():
            id_pjpnj = ""
            if creer_fichier:
                id_pjpnj = g_io.copier_fichier_vers_dossier(self.api_drive, addresse_fichier_pj_pnj, nom_parent)
            dict_optionnels["id_pjs_et_pnjs"] = id_pjpnj

        if self.date_gn_checkbox_var.get():
            dict_optionnels["date_gn"] = self.date_gn_entry.get()

        #création du fichier Archives
        dossier_archives = g_io.creer_dossier_drive(self.api_drive, nom_parent,
                                                   f"Archives")
        dict_optionnels["id_dossier_archive"] = dossier_archives

        print(dict_essentiels)
        print(dict_optionnels)
        # créer un configparser et mettre les dictionnaires dedans
        config = configparser.ConfigParser()
        config.add_section('Essentiels')
        for param in dict_essentiels:
            config.set("Essentiels", param, dict_essentiels[param])
        config.add_section('Optionnels')
        for param in dict_optionnels:
            config.set("Optionnels", param, dict_optionnels[param])

        # if creer_fichier:
        #     if file_path := filedialog.asksaveasfilename(
        #             defaultextension=".ini",
        #             filetypes=[("INI files", "*.ini"), ("All files", "*.*")],
        #             title="Choisissez un fichier pour enregistrer la configuration",
        #     ):
        #         nom_fichier_ini = file_path
        #         with open(nom_fichier_ini, "w") as config_file:
        #             config.write(config_file)
        #     messagebox.showinfo("Enregistrement réussi", "Le fichier de paramètre a bien été créé et enregistré \n"
        #                                                  "Les répertoires ont été créés \n"
        #                                                  "Le fichiers exemple ont été générés"
        #                         )
        if creer_fichier:
            while True:
                # Affiche la boîte de dialogue pour choisir où enregistrer le fichier
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".ini",
                    filetypes=[("INI files", "*.ini"), ("All files", "*.*")],
                    title="Choisissez un fichier pour enregistrer la configuration",
                )

                # Vérifie si un chemin de fichier a été sélectionné
                if file_path:
                    nom_fichier_ini = file_path
                    # Ouvre le fichier en mode écriture et écrit la configuration
                    with open(nom_fichier_ini, "w") as config_file:
                        config.write(config_file)

                    # Affiche une boîte de dialogue pour indiquer que l'enregistrement a réussi
                    messagebox.showinfo("Enregistrement réussi",
                                        "Le fichier de paramètre a bien été créé et enregistré \n"
                                        "Les répertoires ont été créés \n"
                                        "Le fichiers exemple ont été générés\n"
                                        "Ces dossier peuvent désormais être renommés ou déplacés sans impact. \n "
                                        "Si vous voulez en supprimer ou en ajouter, n'oubliez pas de mettre à jour \n "
                                        "le fichier de configuration ")
                    break
                else:
                    # Si l'utilisateur annule, affiche une boîte de dialogue pour demander confirmation
                    confirm = messagebox.askokcancel(
                        "Annulation",
                        "Si vous ne sauvez pas votre fichier, le fichier de configuration devra être créé manuellement."
                        "\n"
                        "Voulez-vous vraiment annuler l'enregistrement du fichier ?"
                    )

                    # Si l'utilisateur confirme l'annulation, sortir de la boucle
                    if confirm:
                        break
            self.grid_forget()
            nxt = IHM_2_generation.Application(self.winfo_toplevel(),
                                               api_drive=self.api_drive,
                                               api_doc=self.api_doc,
                                               api_sheets=self.api_sheets,
                                               )
            nxt.grid(row=0, column=0)

        else:
            # ungrid me et mettre à la place un step two, chargé à partir du configparser créé
            self.grid_forget()
            nxt = IHM_4_editer_config.FenetreEditionConfig(self.winfo_toplevel(), api_drive=self.api_drive,
                                                           config_parser=config)
            nxt.grid(row=0, column=0)

    def on_annuler_click(self):
        # self.destroy()
        self.grid_forget()


if __name__ == "__main__":
    dr, do, sh = lecteurGoogle.creer_lecteurs_google_apis()
    root = tk.Tk()
    wiz = WizzardGN(root, dr)
    wiz.grid(column=0, row=0)
    wiz.mainloop()
