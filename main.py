# import cv2
# import os
# import json
# import time
# import math
# import queue
# import threading
# from collections import Counter, deque
# from datetime import datetime

# import numpy as np
# import face_recognition
# import pyttsx3
# import winsound


# # =========================================================
# # CONFIGURATION GLOBALE
# # =========================================================
# DOSSIER_VISAGES = "known_faces"
# FICHIER_PROFILS = "profiles.json"

# SON_DEMARRAGE = os.path.join("assets", "sounds", "boot_scan.wav")
# SON_SCAN = os.path.join("assets", "sounds", "scan_loop.wav")
# SON_VALIDATION = os.path.join("assets", "sounds", "success_identity.wav")
# SON_ALERTE = os.path.join("assets", "sounds", "alert_unknown.wav")
# SON_BIP = os.path.join("assets", "sounds", "warning_beep.wav")

# INDEX_CAMERA = 0
# LARGEUR_CAMERA = 1280
# HAUTEUR_CAMERA = 720

# FRAME_SCALE = 0.25
# TRAITEMENT_TOUS_LES_N_FRAMES = 3

# # Valeur typique = 0.6 selon la doc; plus bas = plus strict.
# TOLERANCE = 0.70

# TAILLE_FENETRE_STABLE = 10
# MIN_MATCH_STABLES = 5
# MEMO_RECONNAISSANCE_SECONDES = 2.8
# DELAI_ANNONCE = 7.0
# DELAI_ALERTE_INCONNU = 6.0

# NOM_FENETRE = "TRAVAUX DE RECHERCHE DATASCIENCE ECES 2025-2026"

# COULEUR_FOND = (10, 14, 18)
# COULEUR_PANNEAU = (18, 28, 36)
# COULEUR_GRILLE = (32, 48, 56)

# COULEUR_CYAN = (255, 255, 0)
# COULEUR_TEAL = (255, 210, 0)
# COULEUR_DOUCE = (190, 230, 230)
# COULEUR_BLANC = (240, 245, 245)

# COULEUR_VERT = (60, 220, 90)
# COULEUR_ROUGE = (60, 60, 255)
# COULEUR_ORANGE = (0, 190, 255)
# COULEUR_BLEU = (255, 140, 0)

# TITRE = "VISION PAR ORDINATEUR"
# SOUS_TITRE = "Reconnaissance faciale | Identification intelligente | Exposé Machine Learning"


# # =========================================================
# # OUTILS GENERAUX
# # =========================================================
# def assurer_dossiers():
#     os.makedirs(DOSSIER_VISAGES, exist_ok=True)
#     os.makedirs(os.path.join("assets", "sounds"), exist_ok=True)


# def limiter(valeur, mini, maxi):
#     return max(mini, min(maxi, valeur))


# def jouer_son(chemin, asynchrone=True):
#     if not os.path.exists(chemin):
#         return
#     try:
#         flags = winsound.SND_FILENAME
#         if asynchrone:
#             flags |= winsound.SND_ASYNC
#         winsound.PlaySound(chemin, flags)
#     except Exception:
#         pass


# def arreter_son():
#     try:
#         winsound.PlaySound(None, 0)
#     except Exception:
#         pass


# def ecrire_texte(image, texte, position, couleur=COULEUR_BLANC, taille=0.65, epaisseur=1):
#     cv2.putText(image, texte, position, cv2.FONT_HERSHEY_SIMPLEX, taille, couleur, epaisseur, cv2.LINE_AA)


# def ecrire_texte_ombre(image, texte, position, couleur=COULEUR_BLANC, taille=0.65, epaisseur=2):
#     cv2.putText(image, texte, position, cv2.FONT_HERSHEY_SIMPLEX, taille, (0, 0, 0), epaisseur + 2, cv2.LINE_AA)
#     cv2.putText(image, texte, position, cv2.FONT_HERSHEY_SIMPLEX, taille, couleur, epaisseur, cv2.LINE_AA)


# def rectangle_transparent(image, x1, y1, x2, y2, couleur, alpha=0.18):
#     x1, y1 = max(0, x1), max(0, y1)
#     x2, y2 = min(image.shape[1], x2), min(image.shape[0], y2)
#     if x2 <= x1 or y2 <= y1:
#         return
#     roi = image[y1:y2, x1:x2].copy()
#     couche = np.full_like(roi, couleur, dtype=np.uint8)
#     fusion = cv2.addWeighted(couche, alpha, roi, 1 - alpha, 0)
#     image[y1:y2, x1:x2] = fusion


# def dessiner_ligne_lumineuse(image, p1, p2, couleur, epaisseur=1):
#     cv2.line(image, p1, p2, couleur, epaisseur, cv2.LINE_AA)


# def dessiner_cadre_hud(image, x1, y1, x2, y2, couleur, epaisseur=2, coin=28):
#     dessiner_ligne_lumineuse(image, (x1, y1), (x1 + coin, y1), couleur, epaisseur)
#     dessiner_ligne_lumineuse(image, (x1, y1), (x1, y1 + coin), couleur, epaisseur)

#     dessiner_ligne_lumineuse(image, (x2, y1), (x2 - coin, y1), couleur, epaisseur)
#     dessiner_ligne_lumineuse(image, (x2, y1), (x2, y1 + coin), couleur, epaisseur)

#     dessiner_ligne_lumineuse(image, (x1, y2), (x1 + coin, y2), couleur, epaisseur)
#     dessiner_ligne_lumineuse(image, (x1, y2), (x1, y2 - coin), couleur, epaisseur)

#     dessiner_ligne_lumineuse(image, (x2, y2), (x2 - coin, y2), couleur, epaisseur)
#     dessiner_ligne_lumineuse(image, (x2, y2), (x2, y2 - coin), couleur, epaisseur)


# def dessiner_ligne_scan(image, x1, y1, x2, y2, tick):
#     h = max(1, y2 - y1)
#     y = y1 + int((math.sin(tick / 6.0) * 0.5 + 0.5) * h)
#     cv2.line(image, (x1 + 6, y), (x2 - 6, y), COULEUR_ORANGE, 2, cv2.LINE_AA)
#     rectangle_transparent(image, x1 + 4, max(y - 4, y1), x2 - 4, min(y + 4, y2), COULEUR_ORANGE, 0.12)


# def dessiner_barre_progression(image, x, y, w, h, progression, couleur):
#     cv2.rectangle(image, (x, y), (x + w, y + h), (90, 90, 90), 1)
#     remplissage = int(w * limiter(progression, 0.0, 1.0))
#     if remplissage > 0:
#         cv2.rectangle(image, (x, y), (x + remplissage, y + h), couleur, -1)


# def confiance_depuis_distance(distance, tolerance=TOLERANCE):
#     if distance is None:
#         return 0
#     distance = limiter(distance, 0.0, 1.0)
#     brut = 1.0 - distance
#     ajuste = brut / max(0.0001, (1.0 - tolerance))
#     return int(limiter(ajuste * 100, 0, 99))


# # =========================================================
# # INTERFACE
# # =========================================================
# def dessiner_grille(image, pas=40):
#     h, w = image.shape[:2]
#     overlay = image.copy()
#     for x in range(0, w, pas):
#         cv2.line(overlay, (x, 0), (x, h), COULEUR_GRILLE, 1)
#     for y in range(0, h, pas):
#         cv2.line(overlay, (0, y), (w, y), COULEUR_GRILLE, 1)
#     cv2.addWeighted(overlay, 0.08, image, 0.92, 0, image)


# def dessiner_entete(image):
#     h, w = image.shape[:2]
#     rectangle_transparent(image, 0, 0, w, 86, COULEUR_FOND, 0.58)
#     cv2.line(image, (0, 86), (w, 86), COULEUR_TEAL, 1)

#     ecrire_texte_ombre(image, TITRE, (24, 34), COULEUR_BLANC, 0.92, 2)
#     ecrire_texte(image, SOUS_TITRE, (24, 64), COULEUR_DOUCE, 0.56, 1)

#     maintenant = datetime.now().strftime("%d/%m/%Y  %H:%M:%S")
#     largeur = cv2.getTextSize(maintenant, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)[0][0]
#     ecrire_texte(image, maintenant, (w - largeur - 24, 38), COULEUR_DOUCE, 0.55, 1)
#     ecrire_texte(image, "NOEUD CAMERA SECURISE", (w - 250, 64), COULEUR_TEAL, 0.50, 1)


# def dessiner_pied(image, journal):
#     h, w = image.shape[:2]
#     rectangle_transparent(image, 0, h - 72, w, h, COULEUR_FOND, 0.58)
#     cv2.line(image, (0, h - 72), (w, h - 72), COULEUR_TEAL, 1)
#     ecrire_texte(image, "JOURNAL TEMPS REEL", (22, h - 44), COULEUR_TEAL, 0.56, 1)
#     derniere = journal[-1] if journal else "Système prêt."
#     ecrire_texte(image, derniere[:110], (22, h - 18), COULEUR_BLANC, 0.56, 1)


# def dessiner_radar_central(image):
#     h, w = image.shape[:2]
#     cx, cy = w // 2, h // 2
#     cv2.circle(image, (cx, cy), 110, COULEUR_GRILLE, 1)
#     cv2.circle(image, (cx, cy), 200, COULEUR_GRILLE, 1)
#     cv2.line(image, (cx - 36, cy), (cx + 36, cy), COULEUR_GRILLE, 1)
#     cv2.line(image, (cx, cy - 36), (cx, cy + 36), COULEUR_GRILLE, 1)


# def dessiner_panneau_statistiques(image, fps, nb_visages, confiance, uptime, etat, nb_connus):
#     x1, y1, x2, y2 = 40, 104, 320, 390
#     rectangle_transparent(image, x1, y1, x2, y2, COULEUR_PANNEAU, 0.58)
#     cv2.rectangle(image, (x1, y1), (x2, y2), COULEUR_TEAL, 1)

#     ecrire_texte_ombre(image, "ETAT DU SYSTEME", (x1 + 16, y1 + 28), COULEUR_BLANC, 0.75, 2)

#     couleur_etat = COULEUR_ORANGE
#     if etat == "IDENTITE CONFIRMEE":
#         couleur_etat = COULEUR_VERT
#     elif etat == "VISAGE INCONNU":
#         couleur_etat = COULEUR_ROUGE

#     ecrire_texte_ombre(image, etat, (x1 + 16, y1 + 62), couleur_etat, 0.78, 2)

#     lignes = [
#         f"Images / seconde     : {fps:.1f}",
#         f"Visages detectes     : {nb_visages}",
#         f"Identites connues    : {nb_connus}",
#         f"Niveau confiance     : {confiance}%",
#         f"Seuil de tolerance   : {TOLERANCE}",
#         f"Temps d'execution    : {int(uptime)} sec",
#         f"Mode d'analyse       : 1/{TRAITEMENT_TOUS_LES_N_FRAMES}"
#     ]

#     y = y1 + 98
#     for ligne in lignes:
#         ecrire_texte(image, ligne, (x1 + 16, y), COULEUR_BLANC, 0.56, 1)
#         y += 28


# def dessiner_panneau_identite(image, etat, profil, confiance):
#     h, w = image.shape[:2]
#     largeur = 390
#     x1 = w - largeur - 18
#     y1 = 104
#     x2 = w - 18
#     y2 = h - 94

#     rectangle_transparent(image, x1, y1, x2, y2, COULEUR_PANNEAU, 0.60)
#     cv2.rectangle(image, (x1, y1), (x2, y2), COULEUR_TEAL, 1)

#     ecrire_texte(image, "PANNEAU D'IDENTITE", (x1 + 20, y1 + 30), COULEUR_BLANC, 0.78, 2)

#     couleur_etat = COULEUR_ORANGE
#     if etat == "IDENTITE CONFIRMEE":
#         couleur_etat = COULEUR_VERT
#     elif etat == "VISAGE INCONNU":
#         couleur_etat = COULEUR_ROUGE

#     ecrire_texte(image, f"ETAT : {etat}", (x1 + 20, y1 + 66), couleur_etat, 0.74, 2)

#     donnees = [
#         ("Nom", profil.get("nom", "-")),
#         ("Prénom", profil.get("prenom", "-")),
#         ("Matricule", profil.get("matricule", "-")),
#         ("Sexe", profil.get("sexe", "-")),
#         ("Profession", profil.get("profession", "-"))
#     ]

#     y = y1 + 122
#     for cle, valeur in donnees:
#         ecrire_texte(image, cle, (x1 + 20, y), COULEUR_TEAL, 0.58, 1)
#         ecrire_texte(image, f": {valeur}", (x1 + 140, y), COULEUR_BLANC, 0.60, 1)
#         y += 36

#     ecrire_texte(image, "Score de reconnaissance", (x1 + 20, y + 12), COULEUR_TEAL, 0.55, 1)
#     dessiner_barre_progression(image, x1 + 20, y + 30, largeur - 60, 18, confiance / 100.0, couleur_etat)
#     ecrire_texte(image, f"{confiance}%", (x2 - 92, y + 46), COULEUR_BLANC, 0.62, 1)

#     ecrire_texte(image, "Canaux système", (x1 + 20, y + 92), COULEUR_TEAL, 0.55, 1)
#     etats = [
#         ("Camera", True),
#         ("Base faciale", True),
#         ("Annonce vocale", True),
#         ("Alerte securité", True)
#     ]
#     yy = y + 122
#     for nom, ok in etats:
#         couleur = COULEUR_VERT if ok else COULEUR_ROUGE
#         cv2.circle(image, (x1 + 28, yy - 5), 5, couleur, -1)
#         ecrire_texte(image, nom, (x1 + 42, yy), COULEUR_BLANC, 0.54, 1)
#         yy += 28


# # =========================================================
# # PROFILS
# # =========================================================
# def charger_profils():
#     try:
#         with open(FICHIER_PROFILS, "r", encoding="utf-8") as f:
#             data = json.load(f)
#         return {k.strip().lower(): v for k, v in data.items()}
#     except Exception:
#         return {}


# def obtenir_profil(nom, profils):
#     return profils.get(nom.strip().lower(), {
#         "nom": "INCONNU",
#         "prenom": "-",
#         "matricule": "-",
#         "sexe": "-",
#         "profession": "-"
#     })


# # =========================================================
# # VOIX / TTS
# # =========================================================
# file_tts = queue.Queue()


# def creer_moteur_tts():
#     moteur = pyttsx3.init()
#     moteur.setProperty("rate", 145)
#     moteur.setProperty("volume", 1.0)

#     try:
#         voix = moteur.getProperty("voices")
#         for voix_item in voix:
#             voix_id = str(getattr(voix_item, "id", "")).lower()
#             voix_nom = str(getattr(voix_item, "name", "")).lower()
#             if "french" in voix_nom or "fr" in voix_id or "français" in voix_nom:
#                 moteur.setProperty("voice", voix_item.id)
#                 break
#     except Exception:
#         pass

#     return moteur

# stop_voix = threading.Event()


# def couper_voix():
#     while not file_tts.empty():
#         try:
#             file_tts.get_nowait()
#         except queue.Empty:
#             break
#     stop_voix.set()


# def travailleur_tts():
#     import pythoncom
#     import win32com.client

#     pythoncom.CoInitialize()
#     voix = win32com.client.Dispatch("SAPI.SpVoice")
#     voix.Rate = 4

#     voix_fr = voix.GetVoices("Language=40C")
#     if voix_fr.Count > 0:
#         voix.Voice = voix_fr.Item(0)

#     while True:
#         item = file_tts.get()
#         if item is None:
#             break
#         try:
#             stop_voix.clear()
#             phrase = f'<pitch middle="-4">{item["texte"]}</pitch>'
#             voix.Speak(phrase, 1 | 8)  # sans bloquer, avec réglage de tonalité
#             while not voix.WaitUntilDone(50):
#                 if stop_voix.is_set():
#                     voix.Speak("", 3)  # coupe la phrase en cours
#                     break
#         except Exception as e:
#             print(f"[ERREUR] Voix : {e}")

# def parler(texte, interruption=False):
#     if texte:
#         file_tts.put({"texte": texte, "interruption": interruption})


# # =========================================================
# # BASE DES VISAGES
# # =========================================================
# def charger_visages_connus():
#     encodages = []
#     noms = []

#     for fichier in os.listdir(DOSSIER_VISAGES):
#         if fichier.lower().endswith((".jpg", ".jpeg", ".png")):
#             chemin = os.path.join(DOSSIER_VISAGES, fichier)
#             try:
#                 image = face_recognition.load_image_file(chemin)
#                 encs = face_recognition.face_encodings(image)
#                 if encs:
#                     encodages.append(encs[0])
#                     noms.append(os.path.splitext(fichier)[0].strip().lower())
#                 else:
#                     print(f"[INFO] Aucun visage detecté dans {fichier}")
#             except Exception as e:
#                 print(f"[ERREUR] Chargement {fichier}: {e}")

#     return encodages, noms


# # =========================================================
# # CONSTRUCTION DES ANNONCES
# # =========================================================
# def construire_annonce_demarrage():
#     return (
#         "Système premium de reconnaissance faciale initialisé. "
#         "Caméra active. Analyse biométrique en cours."
#     )


# def construire_annonce_identite(profil):
#     nom = str(profil.get("nom", "")).strip()
#     prenom = str(profil.get("prenom", "")).strip()
#     matricule = str(profil.get("matricule", "")).strip()
#     sexe = str(profil.get("sexe", "")).strip()
#     profession = str(profil.get("profession", "")).strip()

#     segments = ["Identification confirmée."]
#     nom_complet = f"{nom} {prenom}".strip()

#     if nom_complet:
#         segments.append(f"Nom et prénom : {nom_complet}.")
#     if matricule and matricule != "-":
#         segments.append(f"Matricule : {matricule}.")
#     if sexe and sexe != "-":
#         segments.append(f"Sexe : {sexe}.")
#     if profession and profession != "-":
#         segments.append(f"Profession : {profession}.")
#     segments.append("Accès autorisé.")

#     return " ".join(segments)


# def construire_annonce_inconnu():
#     return "Alerte securité. Visage inconnu détecté. Accès non autorisé."


# # =========================================================
# # APPLICATION PRINCIPALE
# # =========================================================
# def main():
#     assurer_dossiers()
#     profils = charger_profils()
#     encodages_connus, noms_connus = charger_visages_connus()

#     print(f"[INFO] Nombre de visages connus : {len(noms_connus)}")

#     threading.Thread(target=travailleur_tts, daemon=True).start()

#     camera = cv2.VideoCapture(INDEX_CAMERA)
#     camera.set(cv2.CAP_PROP_FRAME_WIDTH, LARGEUR_CAMERA)
#     camera.set(cv2.CAP_PROP_FRAME_HEIGHT, HAUTEUR_CAMERA)

#     if not camera.isOpened():
#         print("Impossible d'ouvrir la camera.")
#         return

#     cv2.namedWindow(NOM_FENETRE, cv2.WINDOW_NORMAL)
#     cv2.resizeWindow(NOM_FENETRE, LARGEUR_CAMERA, HAUTEUR_CAMERA)

#     temps_depart = time.time()
#     precedent = time.time()
#     fps = 0.0

#     compteur_frames = 0
#     tick = 0

#     emplacements_visages = []
#     noms_detectes = []
#     distances_detectees = []

#     historique_reconnaissance = deque(maxlen=TAILLE_FENETRE_STABLE)

#     etat_affiche = "ANALYSE EN COURS"
#     profil_affiche = {
#         "nom": "-",
#         "prenom": "-",
#         "matricule": "-",
#         "sexe": "-",
#         "profession": "-"
#     }
#     confiance_affichee = 0

#     journal = deque(maxlen=10)
#     journal.append("Système premium initialisé avec succès.")

#     dernier_temps_annonce = 0.0
#     dernier_temps_alerte = 0.0
#     derniere_personne_annoncee = None
#     memoire_jusqua = 0.0
#     nb_alertes = 0
#     inconnu_depuis = None
#     deja_annonces = set()
#     dernier_visage_vu = 0.0

#     jouer_son(SON_DEMARRAGE)
#     parler(construire_annonce_demarrage(), interruption=True)

#     while True:
#         ret, frame = camera.read()
#         if not ret:
#             break

#         maintenant = time.time()
#         delta = maintenant - precedent
#         precedent = maintenant
#         if delta > 0:
#             fps = 0.9 * fps + 0.1 * (1.0 / delta) if fps > 0 else (1.0 / delta)

#         uptime = maintenant - temps_depart

#         frame = cv2.flip(frame, 1)
#         compteur_frames += 1
#         tick += 1

#         if compteur_frames % TRAITEMENT_TOUS_LES_N_FRAMES == 0:
#             mini = cv2.resize(frame, (0, 0), fx=FRAME_SCALE, fy=FRAME_SCALE)
#             rgb_mini = cv2.cvtColor(mini, cv2.COLOR_BGR2RGB)

#             emplacements_visages = face_recognition.face_locations(rgb_mini, model="hog")
#             encodages_visages = face_recognition.face_encodings(rgb_mini, emplacements_visages)

#             noms_temp = []
#             distances_temp = []

#             for encodage_visage in encodages_visages:
#                 nom = "unknown"
#                 meilleure_distance = None

#                 if encodages_connus:
#                     distances = face_recognition.face_distance(encodages_connus, encodage_visage)
#                     index_meilleur = int(np.argmin(distances))
#                     meilleure_distance = float(distances[index_meilleur])
#                     candidat = noms_connus[index_meilleur]

#                     autres = [d for d, n in zip(distances, noms_connus) if n != candidat]
#                     ecart = min(autres) - meilleure_distance if autres else 1.0

#                     if meilleure_distance <= TOLERANCE and ecart >= 0.05:
#                         nom = candidat

#                 noms_temp.append(nom)
#                 distances_temp.append(meilleure_distance)

#             noms_detectes = noms_temp
#             distances_detectees = distances_temp

#             if noms_detectes:
#                 dernier_visage_vu = maintenant
#                 historique_reconnaissance.extend(noms_detectes)
#                 compte = Counter(historique_reconnaissance)
#                 nom_stable, nb_stable = compte.most_common(1)[0]

#                 if nom_stable != "unknown" and nb_stable >= MIN_MATCH_STABLES:
#                     profil_affiche = obtenir_profil(nom_stable, profils)
#                     etat_affiche = "IDENTITE CONFIRMEE"
                    
#                     inconnu_depuis = None
#                     if nb_alertes > 0:
#                         couper_voix()
#                         arreter_son()
#                     nb_alertes = 0

#                     idx = noms_detectes.index(nom_stable) if nom_stable in noms_detectes else 0
#                     dist = distances_detectees[idx] if idx < len(distances_detectees) else None
#                     confiance_affichee = confiance_depuis_distance(dist)
#                     memoire_jusqua = maintenant + MEMO_RECONNAISSANCE_SECONDES

#                     if nom_stable not in deja_annonces:
#                         deja_annonces.add(nom_stable)
#                         arreter_son()
#                         jouer_son(SON_VALIDATION)
#                         parler(construire_annonce_identite(profil_affiche), interruption=True)
#                         journal.append(
#                             f"[VALIDATION] {profil_affiche.get('nom', '').title()} "
#                             f"{profil_affiche.get('prenom', '')} reconnu."
#                         )
#                         derniere_personne_annoncee = nom_stable
#                         dernier_temps_annonce = maintenant

#                 else:
#                     if maintenant > memoire_jusqua:
#                         etat_affiche = "VISAGE INCONNU"
#                         confiance_affichee = 0
#                         profil_affiche = {
#                             "nom": "INCONNU",
#                             "prenom": "-",
#                             "matricule": "-",
#                             "sexe": "-",
#                             "profession": "-"
#                         }

#                         if any(n != "unknown" for n in noms_detectes):
#                             inconnu_depuis = None
#                         elif inconnu_depuis is None:
#                             inconnu_depuis = maintenant

#                         if (inconnu_depuis is not None
#                                 and maintenant - inconnu_depuis >= 3.0
#                                 and nb_alertes < 3
#                                 and maintenant - dernier_temps_alerte > DELAI_ALERTE_INCONNU):
#                             nb_alertes += 1
#                             arreter_son()
#                             jouer_son(SON_ALERTE)
#                             parler(construire_annonce_inconnu(), interruption=True)
#                             journal.append("[ALERTE] Visage inconnu détecté.")
#                             dernier_temps_alerte = maintenant
#                             derniere_personne_annoncee = "unknown"
#             else:
#                 if maintenant > memoire_jusqua:
#                     etat_affiche = "ANALYSE EN COURS"
#                     confiance_affichee = 0
#                     profil_affiche = {
#                         "nom": "-",
#                         "prenom": "-",
#                         "matricule": "-",
#                         "sexe": "-",
#                         "profession": "-"
#                     }

#         if (deja_annonces or nb_alertes) and time.time() - dernier_visage_vu > 2.0:
#             deja_annonces.clear()
#             historique_reconnaissance.clear()
#             nb_alertes = 0
#             inconnu_depuis = None
            
#         # ===== Interface =====
#         dessiner_grille(frame)
#         dessiner_entete(frame)
#         dessiner_pied(frame, journal)
#         dessiner_radar_central(frame)
#         dessiner_panneau_statistiques(
#             frame,
#             fps=fps,
#             nb_visages=len(emplacements_visages),
#             confiance=confiance_affichee,
#             uptime=uptime,
#             etat=etat_affiche,
#             nb_connus=len(noms_connus)
#         )
#         dessiner_panneau_identite(frame, etat_affiche, profil_affiche, confiance_affichee)

#         for (top, right, bottom, left), nom, distance in zip(emplacements_visages, noms_detectes, distances_detectees):
#             top = int(top / FRAME_SCALE)
#             right = int(right / FRAME_SCALE)
#             bottom = int(bottom / FRAME_SCALE)
#             left = int(left / FRAME_SCALE)

#             if nom != "unknown":
#                 couleur = COULEUR_VERT
#                 etat_local = "CONFIRME"
#                 conf = confiance_depuis_distance(distance)
#             else:
#                 couleur = COULEUR_ROUGE
#                 etat_local = "INCONNU"
#                 conf = 0

#             rectangle_transparent(frame, left, top, right, bottom, couleur, 0.08)
#             dessiner_cadre_hud(frame, left, top, right, bottom, couleur, 2, 26)
#             dessiner_ligne_scan(frame, left, top, right, bottom, tick)

#             h_boite = 58
#             rectangle_transparent(frame, left, max(0, top - h_boite), right, top, COULEUR_FOND, 0.60)
#             cv2.rectangle(frame, (left, max(0, top - h_boite)), (right, top), couleur, 1)

#             nom_affiche = nom.upper() if nom != "unknown" else "INCONNU"
#             ecrire_texte_ombre(frame, nom_affiche, (left + 8, max(24, top - 34)), COULEUR_BLANC, 0.63, 2)
#             ecrire_texte(frame, f"{etat_local} | CONFIANCE: {conf}%", (left + 8, max(44, top - 12)), couleur, 0.50, 1)

#             if distance is not None:
#                 ecrire_texte(frame, f"DISTANCE: {distance:.3f}", (left + 8, bottom + 22), COULEUR_DOUCE, 0.46, 1)

#         cv2.imshow(NOM_FENETRE, frame)
#         touche = cv2.waitKey(1) & 0xFF

#         if touche == ord("q") or touche == 27:
#             break

#     try:
#         file_tts.put(None)
#     except Exception:
#         pass

#     arreter_son()
#     camera.release()
#     cv2.destroyAllWindows()


# if __name__ == "__main__":
#     main()

import cv2
import os
import json
import time
import math
import queue
import threading
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime

import numpy as np
import face_recognition
import pyttsx3
import winsound


# =========================================================
# CONFIGURATION GLOBALE
# =========================================================
DOSSIER_VISAGES = "known_faces"
FICHIER_PROFILS = "profiles.json"

SON_DEMARRAGE = os.path.join("assets", "sounds", "boot_scan.wav")
SON_SCAN = os.path.join("assets", "sounds", "scan_loop.wav")
SON_VALIDATION = os.path.join("assets", "sounds", "success_identity.wav")
SON_ALERTE = os.path.join("assets", "sounds", "alert_unknown.wav")
SON_BIP = os.path.join("assets", "sounds", "warning_beep.wav")

INDEX_CAMERA = 0
LARGEUR_CAMERA = 1280
HAUTEUR_CAMERA = 720

FRAME_SCALE = 0.25

# Valeur typique = 0.6 selon la doc; plus bas = plus strict.
TOLERANCE = 0.6

TAILLE_FENETRE_STABLE = 10
MIN_MATCH_STABLES = 5
MEMO_RECONNAISSANCE_SECONDES = 2.8
DELAI_ANNONCE = 7.0
DELAI_ALERTE_INCONNU = 6.0

NOM_FENETRE = "TRAVAUX DE RECHERCHE DATASCIENCE ECES 2025-2026"

COULEUR_FOND = (10, 14, 18)
COULEUR_PANNEAU = (18, 28, 36)
COULEUR_GRILLE = (32, 48, 56)

COULEUR_CYAN = (255, 255, 0)
COULEUR_TEAL = (255, 210, 0)
COULEUR_DOUCE = (190, 230, 230)
COULEUR_BLANC = (240, 245, 245)

COULEUR_VERT = (60, 220, 90)
COULEUR_ROUGE = (60, 60, 255)
COULEUR_ORANGE = (0, 190, 255)
COULEUR_BLEU = (255, 140, 0)

TITRE = "VISION PAR ORDINATEUR"
SOUS_TITRE = "Reconnaissance faciale | Identification intelligente | Exposé Machine Learning"


# =========================================================
# OUTILS GENERAUX
# =========================================================
def assurer_dossiers():
    os.makedirs(DOSSIER_VISAGES, exist_ok=True)
    os.makedirs(os.path.join("assets", "sounds"), exist_ok=True)


def limiter(valeur, mini, maxi):
    return max(mini, min(maxi, valeur))


def jouer_son(chemin, asynchrone=True):
    if not os.path.exists(chemin):
        return
    try:
        flags = winsound.SND_FILENAME
        if asynchrone:
            flags |= winsound.SND_ASYNC
        winsound.PlaySound(chemin, flags)
    except Exception:
        pass


def arreter_son():
    try:
        winsound.PlaySound(None, 0)
    except Exception:
        pass


def ecrire_texte(image, texte, position, couleur=COULEUR_BLANC, taille=0.65, epaisseur=1):
    cv2.putText(image, texte, position, cv2.FONT_HERSHEY_SIMPLEX, taille, couleur, epaisseur, cv2.LINE_AA)


def ecrire_texte_ombre(image, texte, position, couleur=COULEUR_BLANC, taille=0.65, epaisseur=2):
    cv2.putText(image, texte, position, cv2.FONT_HERSHEY_SIMPLEX, taille, (0, 0, 0), epaisseur + 2, cv2.LINE_AA)
    cv2.putText(image, texte, position, cv2.FONT_HERSHEY_SIMPLEX, taille, couleur, epaisseur, cv2.LINE_AA)


def rectangle_transparent(image, x1, y1, x2, y2, couleur, alpha=0.18):
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(image.shape[1], x2), min(image.shape[0], y2)
    if x2 <= x1 or y2 <= y1:
        return
    roi = image[y1:y2, x1:x2].copy()
    couche = np.full_like(roi, couleur, dtype=np.uint8)
    fusion = cv2.addWeighted(couche, alpha, roi, 1 - alpha, 0)
    image[y1:y2, x1:x2] = fusion


def dessiner_ligne_lumineuse(image, p1, p2, couleur, epaisseur=1):
    cv2.line(image, p1, p2, couleur, epaisseur, cv2.LINE_AA)


def dessiner_cadre_hud(image, x1, y1, x2, y2, couleur, epaisseur=2, coin=28):
    dessiner_ligne_lumineuse(image, (x1, y1), (x1 + coin, y1), couleur, epaisseur)
    dessiner_ligne_lumineuse(image, (x1, y1), (x1, y1 + coin), couleur, epaisseur)

    dessiner_ligne_lumineuse(image, (x2, y1), (x2 - coin, y1), couleur, epaisseur)
    dessiner_ligne_lumineuse(image, (x2, y1), (x2, y1 + coin), couleur, epaisseur)

    dessiner_ligne_lumineuse(image, (x1, y2), (x1 + coin, y2), couleur, epaisseur)
    dessiner_ligne_lumineuse(image, (x1, y2), (x1, y2 - coin), couleur, epaisseur)

    dessiner_ligne_lumineuse(image, (x2, y2), (x2 - coin, y2), couleur, epaisseur)
    dessiner_ligne_lumineuse(image, (x2, y2), (x2, y2 - coin), couleur, epaisseur)


def dessiner_ligne_scan(image, x1, y1, x2, y2, tick):
    h = max(1, y2 - y1)
    y = y1 + int((math.sin(tick / 6.0) * 0.5 + 0.5) * h)
    cv2.line(image, (x1 + 6, y), (x2 - 6, y), COULEUR_ORANGE, 2, cv2.LINE_AA)
    rectangle_transparent(image, x1 + 4, max(y - 4, y1), x2 - 4, min(y + 4, y2), COULEUR_ORANGE, 0.12)


def dessiner_barre_progression(image, x, y, w, h, progression, couleur):
    cv2.rectangle(image, (x, y), (x + w, y + h), (90, 90, 90), 1)
    remplissage = int(w * limiter(progression, 0.0, 1.0))
    if remplissage > 0:
        cv2.rectangle(image, (x, y), (x + remplissage, y + h), couleur, -1)


def confiance_depuis_distance(distance, tolerance=TOLERANCE):
    if distance is None:
        return 0
    distance = limiter(distance, 0.0, 1.0)
    brut = 1.0 - distance
    ajuste = brut / max(0.0001, (1.0 - tolerance))
    return int(limiter(ajuste * 100, 0, 99))


# =========================================================
# INTERFACE
# =========================================================
def dessiner_grille(image, pas=40):
    h, w = image.shape[:2]
    overlay = image.copy()
    for x in range(0, w, pas):
        cv2.line(overlay, (x, 0), (x, h), COULEUR_GRILLE, 1)
    for y in range(0, h, pas):
        cv2.line(overlay, (0, y), (w, y), COULEUR_GRILLE, 1)
    cv2.addWeighted(overlay, 0.08, image, 0.92, 0, image)


def dessiner_entete(image):
    h, w = image.shape[:2]
    rectangle_transparent(image, 0, 0, w, 86, COULEUR_FOND, 0.58)
    cv2.line(image, (0, 86), (w, 86), COULEUR_TEAL, 1)

    ecrire_texte_ombre(image, TITRE, (24, 34), COULEUR_BLANC, 0.92, 2)
    ecrire_texte(image, SOUS_TITRE, (24, 64), COULEUR_DOUCE, 0.56, 1)

    maintenant = datetime.now().strftime("%d/%m/%Y  %H:%M:%S")
    largeur = cv2.getTextSize(maintenant, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)[0][0]
    ecrire_texte(image, maintenant, (w - largeur - 24, 38), COULEUR_DOUCE, 0.55, 1)
    ecrire_texte(image, "NOEUD CAMERA SECURISE", (w - 250, 64), COULEUR_TEAL, 0.50, 1)


def dessiner_pied(image, journal):
    h, w = image.shape[:2]
    rectangle_transparent(image, 0, h - 72, w, h, COULEUR_FOND, 0.58)
    cv2.line(image, (0, h - 72), (w, h - 72), COULEUR_TEAL, 1)
    ecrire_texte(image, "JOURNAL TEMPS REEL", (22, h - 44), COULEUR_TEAL, 0.56, 1)
    derniere = journal[-1] if journal else "Système prêt."
    ecrire_texte(image, derniere[:110], (22, h - 18), COULEUR_BLANC, 0.56, 1)


def dessiner_radar_central(image):
    h, w = image.shape[:2]
    cx, cy = w // 2, h // 2
    cv2.circle(image, (cx, cy), 110, COULEUR_GRILLE, 1)
    cv2.circle(image, (cx, cy), 200, COULEUR_GRILLE, 1)
    cv2.line(image, (cx - 36, cy), (cx + 36, cy), COULEUR_GRILLE, 1)
    cv2.line(image, (cx, cy - 36), (cx, cy + 36), COULEUR_GRILLE, 1)


def dessiner_panneau_statistiques(image, fps, nb_visages, confiance, uptime, etat, nb_connus):
    x1, y1, x2, y2 = 40, 104, 320, 390
    rectangle_transparent(image, x1, y1, x2, y2, COULEUR_PANNEAU, 0.58)
    cv2.rectangle(image, (x1, y1), (x2, y2), COULEUR_TEAL, 1)

    ecrire_texte_ombre(image, "ETAT DU SYSTEME", (x1 + 16, y1 + 28), COULEUR_BLANC, 0.75, 2)

    couleur_etat = COULEUR_ORANGE
    if etat == "IDENTITE CONFIRMEE":
        couleur_etat = COULEUR_VERT
    elif etat == "VISAGE INCONNU":
        couleur_etat = COULEUR_ROUGE

    ecrire_texte_ombre(image, etat, (x1 + 16, y1 + 62), couleur_etat, 0.78, 2)

    lignes = [
        f"Images / seconde     : {fps:.1f}",
        f"Visages detectes     : {nb_visages}",
        f"Identites connues    : {nb_connus}",
        f"Niveau confiance     : {confiance}%",
        f"Seuil de tolerance   : {TOLERANCE}",
        f"Temps d'execution    : {int(uptime)} sec",
        "Mode d'analyse       : parallele"
    ]

    y = y1 + 98
    for ligne in lignes:
        ecrire_texte(image, ligne, (x1 + 16, y), COULEUR_BLANC, 0.56, 1)
        y += 28


def dessiner_panneau_identite(image, etat, profil, confiance):
    h, w = image.shape[:2]
    largeur = 390
    x1 = w - largeur - 18
    y1 = 104
    x2 = w - 18
    y2 = h - 94

    rectangle_transparent(image, x1, y1, x2, y2, COULEUR_PANNEAU, 0.60)
    cv2.rectangle(image, (x1, y1), (x2, y2), COULEUR_TEAL, 1)

    ecrire_texte(image, "PANNEAU D'IDENTITE", (x1 + 20, y1 + 30), COULEUR_BLANC, 0.78, 2)

    couleur_etat = COULEUR_ORANGE
    if etat == "IDENTITE CONFIRMEE":
        couleur_etat = COULEUR_VERT
    elif etat == "VISAGE INCONNU":
        couleur_etat = COULEUR_ROUGE

    ecrire_texte(image, f"ETAT : {etat}", (x1 + 20, y1 + 66), couleur_etat, 0.74, 2)

    donnees = [
        ("Nom", profil.get("nom", "-")),
        ("Prénom", profil.get("prenom", "-")),
        ("Matricule", profil.get("matricule", "-")),
        ("Sexe", profil.get("sexe", "-")),
        ("Profession", profil.get("profession", "-"))
    ]

    y = y1 + 122
    for cle, valeur in donnees:
        ecrire_texte(image, cle, (x1 + 20, y), COULEUR_TEAL, 0.58, 1)
        ecrire_texte(image, f": {valeur}", (x1 + 140, y), COULEUR_BLANC, 0.60, 1)
        y += 36

    ecrire_texte(image, "Score de reconnaissance", (x1 + 20, y + 12), COULEUR_TEAL, 0.55, 1)
    dessiner_barre_progression(image, x1 + 20, y + 30, largeur - 60, 18, confiance / 100.0, couleur_etat)
    ecrire_texte(image, f"{confiance}%", (x2 - 92, y + 46), COULEUR_BLANC, 0.62, 1)

    ecrire_texte(image, "Canaux système", (x1 + 20, y + 92), COULEUR_TEAL, 0.55, 1)
    etats = [
        ("Camera", True),
        ("Base faciale", True),
        ("Annonce vocale", True),
        ("Alerte securité", True)
    ]
    yy = y + 122
    for nom, ok in etats:
        couleur = COULEUR_VERT if ok else COULEUR_ROUGE
        cv2.circle(image, (x1 + 28, yy - 5), 5, couleur, -1)
        ecrire_texte(image, nom, (x1 + 42, yy), COULEUR_BLANC, 0.54, 1)
        yy += 28


# =========================================================
# PROFILS
# =========================================================
def charger_profils():
    try:
        with open(FICHIER_PROFILS, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {k.strip().lower(): v for k, v in data.items()}
    except Exception:
        return {}


def obtenir_profil(nom, profils):
    return profils.get(nom.strip().lower(), {
        "nom": "INCONNU",
        "prenom": "-",
        "matricule": "-",
        "sexe": "-",
        "profession": "-"
    })


# =========================================================
# VOIX / TTS
# =========================================================
file_tts = queue.Queue()


def creer_moteur_tts():
    moteur = pyttsx3.init()
    moteur.setProperty("rate", 145)
    moteur.setProperty("volume", 1.0)

    try:
        voix = moteur.getProperty("voices")
        for voix_item in voix:
            voix_id = str(getattr(voix_item, "id", "")).lower()
            voix_nom = str(getattr(voix_item, "name", "")).lower()
            if "french" in voix_nom or "fr" in voix_id or "français" in voix_nom:
                moteur.setProperty("voice", voix_item.id)
                break
    except Exception:
        pass

    return moteur

stop_voix = threading.Event()


def couper_voix():
    while not file_tts.empty():
        try:
            file_tts.get_nowait()
        except queue.Empty:
            break
    stop_voix.set()


def travailleur_tts():
    import pythoncom
    import win32com.client

    pythoncom.CoInitialize()
    voix = win32com.client.Dispatch("SAPI.SpVoice")
    voix.Rate = 4

    voix_fr = voix.GetVoices("Language=40C")
    if voix_fr.Count > 0:
        voix.Voice = voix_fr.Item(0)

    while True:
        item = file_tts.get()
        if item is None:
            break
        try:
            stop_voix.clear()
            phrase = f'<pitch middle="-4">{item["texte"]}</pitch>'
            voix.Speak(phrase, 1 | 8)  # sans bloquer, avec réglage de tonalité
            while not voix.WaitUntilDone(50):
                if stop_voix.is_set():
                    voix.Speak("", 3)  # coupe la phrase en cours
                    break
        except Exception as e:
            print(f"[ERREUR] Voix : {e}")

def parler(texte, interruption=False):
    if texte:
        file_tts.put({"texte": texte, "interruption": interruption})


# =========================================================
# BASE DES VISAGES
# =========================================================
def charger_visages_connus():
    encodages = []
    noms = []

    for fichier in os.listdir(DOSSIER_VISAGES):
        if fichier.lower().endswith((".jpg", ".jpeg", ".png")):
            chemin = os.path.join(DOSSIER_VISAGES, fichier)
            try:
                image = face_recognition.load_image_file(chemin)
                encs = face_recognition.face_encodings(image)
                if encs:
                    encodages.append(encs[0])
                    noms.append(os.path.splitext(fichier)[0].strip().lower())
                else:
                    print(f"[INFO] Aucun visage detecté dans {fichier}")
            except Exception as e:
                print(f"[ERREUR] Chargement {fichier}: {e}")

    return encodages, noms


# =========================================================
# CONSTRUCTION DES ANNONCES
# =========================================================
def construire_annonce_demarrage():
    return (
        "Système premium de reconnaissance faciale initialisé. "
        "Caméra active. Analyse biométrique en cours."
    )


def construire_annonce_identite(profil):
    nom = str(profil.get("nom", "")).strip()
    prenom = str(profil.get("prenom", "")).strip()
    matricule = str(profil.get("matricule", "")).strip()
    sexe = str(profil.get("sexe", "")).strip()
    profession = str(profil.get("profession", "")).strip()

    segments = ["Identification confirmée."]
    nom_complet = f"{nom} {prenom}".strip()

    if nom_complet:
        segments.append(f"Nom et prénom : {nom_complet}.")
    if matricule and matricule != "-":
        segments.append(f"Matricule : {matricule}.")
    if sexe and sexe != "-":
        segments.append(f"Sexe : {sexe}.")
    if profession and profession != "-":
        segments.append(f"Profession : {profession}.")
    segments.append("Accès autorisé.")

    return " ".join(segments)


def construire_annonce_inconnu():
    return "Alerte securité. Visage inconnu détecté. Accès non autorisé."


# =========================================================
# ANALYSE DANS UN PROCESSUS SEPARE (pour une vidéo fluide)
# =========================================================
def analyser_image(rgb_mini):
    emplacements = face_recognition.face_locations(rgb_mini, model="hog")
    encodages = face_recognition.face_encodings(rgb_mini, emplacements)
    return emplacements, encodages


# =========================================================
# APPLICATION PRINCIPALE
# =========================================================
def main():
    assurer_dossiers()
    profils = charger_profils()
    encodages_connus, noms_connus = charger_visages_connus()

    print(f"[INFO] Nombre de visages connus : {len(noms_connus)}")

    threading.Thread(target=travailleur_tts, daemon=True).start()

    camera = cv2.VideoCapture(INDEX_CAMERA, cv2.CAP_DSHOW)
    camera.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, LARGEUR_CAMERA)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, HAUTEUR_CAMERA)

    if not camera.isOpened():
        print("Impossible d'ouvrir la camera.")
        return

    cv2.namedWindow(NOM_FENETRE, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(NOM_FENETRE, LARGEUR_CAMERA, HAUTEUR_CAMERA)

    temps_depart = time.time()
    precedent = time.time()
    fps = 0.0

    tick = 0

    executeur = ProcessPoolExecutor(max_workers=1)
    analyse = None

    emplacements_visages = []
    noms_detectes = []
    distances_detectees = []

    historique_reconnaissance = deque(maxlen=TAILLE_FENETRE_STABLE)

    etat_affiche = "ANALYSE EN COURS"
    profil_affiche = {
        "nom": "-",
        "prenom": "-",
        "matricule": "-",
        "sexe": "-",
        "profession": "-"
    }
    confiance_affichee = 0

    journal = deque(maxlen=10)
    journal.append("Système premium initialisé avec succès.")

    dernier_temps_annonce = 0.0
    dernier_temps_alerte = 0.0
    derniere_personne_annoncee = None
    memoire_jusqua = 0.0
    nb_alertes = 0
    inconnu_depuis = None
    deja_annonces = set()
    dernier_visage_vu = 0.0

    jouer_son(SON_DEMARRAGE)
    parler(construire_annonce_demarrage(), interruption=True)

    while True:
        ret, frame = camera.read()
        if not ret:
            break

        maintenant = time.time()
        delta = maintenant - precedent
        precedent = maintenant
        if delta > 0:
            fps = 0.9 * fps + 0.1 * (1.0 / delta) if fps > 0 else (1.0 / delta)

        uptime = maintenant - temps_depart

        frame = cv2.flip(frame, 1)
        tick += 1

        # Lancer une analyse seulement quand la précédente est terminée
        if analyse is None:
            mini = cv2.resize(frame, (0, 0), fx=FRAME_SCALE, fy=FRAME_SCALE)
            rgb_mini = cv2.cvtColor(mini, cv2.COLOR_BGR2RGB)
            analyse = executeur.submit(analyser_image, rgb_mini)

        elif analyse.done():
            emplacements_visages, encodages_visages = analyse.result()
            analyse = None

            noms_temp = []
            distances_temp = []

            for encodage_visage in encodages_visages:
                nom = "unknown"
                meilleure_distance = None

                if encodages_connus:
                    distances = face_recognition.face_distance(encodages_connus, encodage_visage)
                    index_meilleur = int(np.argmin(distances))
                    meilleure_distance = float(distances[index_meilleur])
                    candidat = noms_connus[index_meilleur]

                    autres = [d for d, n in zip(distances, noms_connus) if n != candidat]
                    ecart = min(autres) - meilleure_distance if autres else 1.0

                    if meilleure_distance <= TOLERANCE and ecart >= 0.05:
                        nom = candidat

                noms_temp.append(nom)
                distances_temp.append(meilleure_distance)

            noms_detectes = noms_temp
            distances_detectees = distances_temp

            if noms_detectes:
                dernier_visage_vu = maintenant
                historique_reconnaissance.extend(noms_detectes)
                compte = Counter(historique_reconnaissance)
                nom_stable, nb_stable = compte.most_common(1)[0]

                if nom_stable != "unknown" and nb_stable >= MIN_MATCH_STABLES:
                    profil_affiche = obtenir_profil(nom_stable, profils)
                    etat_affiche = "IDENTITE CONFIRMEE"
                    
                    inconnu_depuis = None
                    if nb_alertes > 0:
                        couper_voix()
                        arreter_son()
                    nb_alertes = 0

                    idx = noms_detectes.index(nom_stable) if nom_stable in noms_detectes else 0
                    dist = distances_detectees[idx] if idx < len(distances_detectees) else None
                    confiance_affichee = confiance_depuis_distance(dist)
                    memoire_jusqua = maintenant + MEMO_RECONNAISSANCE_SECONDES

                    if nom_stable not in deja_annonces:
                        deja_annonces.add(nom_stable)
                        arreter_son()
                        jouer_son(SON_VALIDATION)
                        parler(construire_annonce_identite(profil_affiche), interruption=True)
                        journal.append(
                            f"[VALIDATION] {profil_affiche.get('nom', '').title()} "
                            f"{profil_affiche.get('prenom', '')} reconnu."
                        )
                        derniere_personne_annoncee = nom_stable
                        dernier_temps_annonce = maintenant

                else:
                    if maintenant > memoire_jusqua:
                        etat_affiche = "VISAGE INCONNU"
                        confiance_affichee = 0
                        profil_affiche = {
                            "nom": "INCONNU",
                            "prenom": "-",
                            "matricule": "-",
                            "sexe": "-",
                            "profession": "-"
                        }

                        if any(n != "unknown" for n in noms_detectes):
                            inconnu_depuis = None
                        elif inconnu_depuis is None:
                            inconnu_depuis = maintenant

                        if (inconnu_depuis is not None
                                and maintenant - inconnu_depuis >= 3.0
                                and nb_alertes < 3
                                and maintenant - dernier_temps_alerte > DELAI_ALERTE_INCONNU):
                            nb_alertes += 1
                            arreter_son()
                            jouer_son(SON_ALERTE)
                            parler(construire_annonce_inconnu(), interruption=True)
                            journal.append("[ALERTE] Visage inconnu détecté.")
                            dernier_temps_alerte = maintenant
                            derniere_personne_annoncee = "unknown"
            else:
                if maintenant > memoire_jusqua:
                    etat_affiche = "ANALYSE EN COURS"
                    confiance_affichee = 0
                    profil_affiche = {
                        "nom": "-",
                        "prenom": "-",
                        "matricule": "-",
                        "sexe": "-",
                        "profession": "-"
                    }

        if (deja_annonces or nb_alertes) and time.time() - dernier_visage_vu > 2.0:
            deja_annonces.clear()
            historique_reconnaissance.clear()
            nb_alertes = 0
            inconnu_depuis = None
            
        # ===== Interface =====
        dessiner_grille(frame)
        dessiner_entete(frame)
        dessiner_pied(frame, journal)
        dessiner_radar_central(frame)
        dessiner_panneau_statistiques(
            frame,
            fps=fps,
            nb_visages=len(emplacements_visages),
            confiance=confiance_affichee,
            uptime=uptime,
            etat=etat_affiche,
            nb_connus=len(noms_connus)
        )
        dessiner_panneau_identite(frame, etat_affiche, profil_affiche, confiance_affichee)

        for (top, right, bottom, left), nom, distance in zip(emplacements_visages, noms_detectes, distances_detectees):
            top = int(top / FRAME_SCALE)
            right = int(right / FRAME_SCALE)
            bottom = int(bottom / FRAME_SCALE)
            left = int(left / FRAME_SCALE)

            if nom != "unknown":
                couleur = COULEUR_VERT
                etat_local = "CONFIRME"
                conf = confiance_depuis_distance(distance)
            else:
                couleur = COULEUR_ROUGE
                etat_local = "INCONNU"
                conf = 0

            rectangle_transparent(frame, left, top, right, bottom, couleur, 0.08)
            dessiner_cadre_hud(frame, left, top, right, bottom, couleur, 2, 26)
            dessiner_ligne_scan(frame, left, top, right, bottom, tick)

            h_boite = 58
            rectangle_transparent(frame, left, max(0, top - h_boite), right, top, COULEUR_FOND, 0.60)
            cv2.rectangle(frame, (left, max(0, top - h_boite)), (right, top), couleur, 1)

            nom_affiche = nom.upper() if nom != "unknown" else "INCONNU"
            ecrire_texte_ombre(frame, nom_affiche, (left + 8, max(24, top - 34)), COULEUR_BLANC, 0.63, 2)
            ecrire_texte(frame, f"{etat_local} | CONFIANCE: {conf}%", (left + 8, max(44, top - 12)), couleur, 0.50, 1)

            if distance is not None:
                ecrire_texte(frame, f"DISTANCE: {distance:.3f}", (left + 8, bottom + 22), COULEUR_DOUCE, 0.46, 1)

        cv2.imshow(NOM_FENETRE, frame)
        touche = cv2.waitKey(1) & 0xFF

        if touche == ord("q") or touche == 27:
            break

    try:
        file_tts.put(None)
    except Exception:
        pass

    arreter_son()
    executeur.shutdown(wait=False, cancel_futures=True)
    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()