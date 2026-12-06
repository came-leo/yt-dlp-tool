import subprocess
import sys
import unittest
from unittest.mock import Mock, patch

import main


class TestTelechargementAPI(unittest.TestCase):
	def test_utilise_le_module_python_yt_dlp(self):
		telechargeur = Mock()
		telechargeur.__enter__ = Mock(return_value=telechargeur)
		telechargeur.__exit__ = Mock(return_value=False)
		telechargeur.download.return_value = 0

		with patch("main.yt_dlp.YoutubeDL", return_value=telechargeur) as youtube_dl:
			code_retour = main.telecharger_avec_api(
				"https://example.com/video",
				"video",
				None,
				"unique",
				None,
				"downloads",
			)

		options = youtube_dl.call_args.args[0]
		self.assertTrue(options["noplaylist"])
		self.assertFalse(options["quiet"])
		self.assertFalse(options["no_warnings"])
		self.assertTrue(options["progress_with_newline"])
		telechargeur.download.assert_called_once_with(
			["https://example.com/video"]
		)
		self.assertEqual(code_retour, 0)


class TestMiseAJour(unittest.TestCase):
	@patch("main.subprocess.run")
	def test_ne_lance_pas_pip_dans_un_executable(self, run):
		with patch.object(main.sys, "frozen", True, create=True):
			resultat = main.mettre_a_jour(attendre=False)

		run.assert_not_called()
		self.assertIsNone(resultat)

	@patch("main.subprocess.run")
	def test_utilise_pip_avec_l_interpreteur_courant(self, run):
		run.return_value = subprocess.CompletedProcess(
			args=[],
			returncode=0,
			stdout="Requirement already satisfied\n",
			stderr=""
		)

		with patch.object(main.sys, "frozen", False, create=True):
			resultat = main.mettre_a_jour(attendre=False)

		run.assert_called_once_with(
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
		self.assertEqual(resultat.returncode, 0)


if __name__ == "__main__":
	unittest.main()
