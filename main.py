import json
import os
import sys
from urllib.parse import urlparse, parse_qs
import subprocess
import yt_dlp
from downloader import (
	creer_options_api,
	selection_playlist_valide
)


# Chemins du projet

if getattr(sys, "frozen", False):
	DOSSIER_PROJET = os.path.dirname(sys.executable)
	DOSSIER_APPDATA = os.environ.get("APPDATA", os.path.expanduser("~"))
	DOSSIER_PARAMETRES = os.path.join(DOSSIER_APPDATA, "easydownload")
	ANCIEN_DOSSIER_PARAMETRES = os.path.join(
		DOSSIER_APPDATA,
		"yt-dlp-tool"
	)
	if (
		not os.path.exists(DOSSIER_PARAMETRES)
		and os.path.isdir(ANCIEN_DOSSIER_PARAMETRES)
	):
		try:
			os.rename(ANCIEN_DOSSIER_PARAMETRES, DOSSIER_PARAMETRES)
		except OSError:
			DOSSIER_PARAMETRES = ANCIEN_DOSSIER_PARAMETRES
else:
	DOSSIER_PROJET = os.path.dirname(os.path.abspath(__file__))
	DOSSIER_PARAMETRES = DOSSIER_PROJET

if getattr(sys, "frozen", False) and os.name == "nt":
	DOSSIER_DEFAUT = os.path.join(
		os.path.expanduser("~"),
		"Downloads"
	)
elif os.name == "nt":
	DOSSIER_DEFAUT = os.path.join(
		DOSSIER_PROJET,
		"download"
	)
else:
	DOSSIER_DEFAUT = os.path.join(
		os.path.expanduser("~"),
		"storage",
		"downloads"
	)

FICHIER_PARAMETRES = os.path.join(
	DOSSIER_PARAMETRES,
	"settings.json"
)

def charger_parametres():
	try:
		with open(
			FICHIER_PARAMETRES,
			"r",
			encoding="utf-8"
		) as fichier:
			parametres = json.load(fichier)
		return parametres if isinstance(parametres, dict) else {}
	except (OSError, json.JSONDecodeError):
		return {}


def enregistrer_parametres(parametres):
	os.makedirs(DOSSIER_PARAMETRES, exist_ok=True)
	with open(
		FICHIER_PARAMETRES,
		"w",
		encoding="utf-8"
	) as fichier:
		json.dump(parametres, fichier, indent=4)


def charger_dossier():
	dossier = charger_parametres().get("dossier_telechargement")
	if isinstance(dossier, str) and dossier.strip():
		dossier = os.path.abspath(os.path.expanduser(dossier))
		os.makedirs(dossier, exist_ok=True)
		return dossier

	os.makedirs(DOSSIER_DEFAUT, exist_ok=True)
	return DOSSIER_DEFAUT


def enregistrer_dossier(dossier):
	dossier = os.path.abspath(
		os.path.expanduser(dossier)
	)

	os.makedirs(dossier, exist_ok=True)
	parametres = charger_parametres()
	parametres["dossier_telechargement"] = dossier
	enregistrer_parametres(parametres)

	return dossier


def charger_theme():
	theme = charger_parametres().get("theme", "light")
	return theme if theme in ("light", "dark") else "light"


def enregistrer_theme(theme):
	if theme not in ("light", "dark"):
		raise ValueError("Thème invalide.")

	parametres = charger_parametres()
	parametres["theme"] = theme
	enregistrer_parametres(parametres)


QUALITES_VIDEO = ("480p", "720p", "1080p", "2K", "4K")


def charger_qualite_defaut():
	qualite = charger_parametres().get("qualite_defaut", "720p")
	return qualite if qualite in QUALITES_VIDEO else "720p"


def enregistrer_qualite_defaut(qualite):
	if qualite not in QUALITES_VIDEO:
		raise ValueError("Qualité vidéo invalide.")

	parametres = charger_parametres()
	parametres["qualite_defaut"] = qualite
	enregistrer_parametres(parametres)
	return qualite

def mise_a_jour_pip_disponible():
	return not getattr(sys, "frozen", False)


def mettre_a_jour(attendre=True):
	if not mise_a_jour_pip_disponible():
		return None

	if attendre:
		print("\n == MISE A JOUR DE YT-DLP ==\n")

	try:
		resultat = subprocess.run(
			[
				sys.executable,
				"-m",
				"pip",
				"install",
				"--upgrade",
				"yt-dlp"
			],
			capture_output=True,
			text=True,
			encoding="utf-8",
			errors="replace",
			check=False
		)
	except OSError as erreur:
		if not attendre:
			raise
		print("Erreur :", erreur)
		input("\nAppuyez sur Entrée pour continuer...")
		return None

	if attendre:
		if resultat.stdout:
			print(resultat.stdout, end="")
		if resultat.stderr:
			print(resultat.stderr, end="")
		if resultat.returncode == 0:
			print("\nRedémarrez l'application pour utiliser cette version.")
		input("\nAppuyez sur Entrée pour continuer...")

	return resultat

def demander_url(dossier, url_partagee=None):
	# Demande l'URL ou permet de changer de dossier

	while True: 

		# Nettoie le terminal
		os.system("cls" if os.name == "nt" else "clear")

		print("EasyDownload")
		print()
		print(f"Téléchargement : {dossier}")
		print()
		print("c. Changer de destination")
		if mise_a_jour_pip_disponible():
			print("u. Mise à jour yt-dlp")
		print("q. Quitter le programme")
		print()

		if url_partagee is not None:
			url = url_partagee.strip()
			url_partagee = None
		else:
			url = input("URL : ").strip()

		if url.lower() == "q":
			return None, dossier

		if url.lower() == "u":
			mettre_a_jour()
			continue

		if url.lower() == "c":
			nouveau_dossier = input(
				"Nouveau dossier : "
			).strip()

			if nouveau_dossier:
				try:
					dossier = enregistrer_dossier(
						nouveau_dossier
					)
					print("Dossier enregistré :", dossier)

				except OSError as erreur:
					print("Erreur :", erreur)
			else:
				print("Dossier inchangé.")

			continue

		if url:
			return url, dossier

		print("Veuillez entrer une URL.")


def demander_format():
	# Demande le format de téléchargement

	print()
	print("== FORMAT ==")
	print()
	print("1. MP3")
	print("2. Vidéo (720p)")
	print("3. Qualité spécifique")
	print()

	while True:
		choix = input("Format : ").strip()

		if choix == "1":
			return "mp3"

		if choix == "2":
			return "video"

		if choix == "3":
			return "qualite"

		print("Choix invalide.")


def demander_qualite():
	# Demande la qualité vidéo

	qualites = {
		"1": 480,
		"2": 720,
		"3": 1080,
		"4": 1440,
		"5": 2160
	}

	print()
	print("== QUALITÉ ==")
	print()
	print("1. 480p")
	print("2. 720p")
	print("3. 1080p")
	print("4. 1440p (2K)")
	print("5. 2160p (4K)")
	print()

	while True:
		choix = input("Qualité : ").strip()

		if choix in qualites:
			return qualites[choix]

		print("Choix invalide.")


def contient_playlist(url):
	# Vérifie si l'URL contient un paramètre de playlist

	parametres = parse_qs(urlparse(url).query)
	return "list" in parametres


def demander_playlist():
	# Demande comment traiter la playlist

	print()
	print("== PLAYLIST ==")
	print()
	print("1. Un seul élément")
	print("2. Toute la playlist")
	print("3. Sélection personnalisée")
	print()

	while True:
		choix = input("Choix : ").strip()

		if choix == "1":
			return "unique", None

		if choix == "2":
			return "complete", None

		if choix == "3":
			selection = input(
				"Éléments (ex. 1,2,3-5) : "
			).strip()

			if selection_playlist_valide(selection):
				return "custom", selection

		print("Choix invalide.")


def telecharger_avec_api(
	url,
	format_choisi,
	qualite,
	playlist,
	selection,
	dossier
):
	options = creer_options_api(
		format_choisi,
		qualite,
		playlist,
		selection,
		dossier
	)
	options["quiet"] = False
	options["no_warnings"] = False
	options["progress_with_newline"] = True

	with yt_dlp.YoutubeDL(options) as telechargeur:
		return telechargeur.download([url])


if __name__ == "__main__":
	try:
		dossier = charger_dossier()
		url_partagee = sys.argv[1] if len(sys.argv) > 1 else None

		while True:
			url, dossier = demander_url(dossier, url_partagee)
			url_partagee = None

			if url is None:
				print("Au revoir.")
				break

			format_choisi = demander_format()
			qualite = None

			if format_choisi == "qualite":
				qualite = demander_qualite()

			playlist = "unique"
			selection = None

			if contient_playlist(url):
				playlist, selection = demander_playlist()

			print()
			print("DÉMARRAGE DU TÉLÉCHARGEMENT")

			code_retour = telecharger_avec_api(
				url,
				format_choisi,
				qualite,
				playlist,
				selection,
				dossier
			)

			print()
			if code_retour == 0:
				print("Téléchargement terminé.")
			else:
				print(
					f"Échec du téléchargement "
					f"(code {code_retour})."
				)

			input("\nAppuie sur Entrée pour continuer...")

	except KeyboardInterrupt:
		print("\nArrêt du programme")
