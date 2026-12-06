import os
import unittest

from downloader import creer_options_api, selection_playlist_valide


class TestSelectionPlaylist(unittest.TestCase):
	def test_accepte_numeros_et_plages(self):
		self.assertTrue(selection_playlist_valide("1, 2, 3-5"))

	def test_refuse_selection_invalide(self):
		for selection in ("", "abc", "0", "5-2", "1,,2"):
			with self.subTest(selection=selection):
				self.assertFalse(selection_playlist_valide(selection))


class TestOptionsAPI(unittest.TestCase):
	def test_construit_les_options_video(self):
		options = creer_options_api(
			"qualite",
			1080,
			"unique",
			None,
			"downloads",
		)

		self.assertTrue(options["noplaylist"])
		self.assertEqual(
			options["outtmpl"],
			os.path.join(
				"downloads",
				"%(title).80s_%(height)sp.%(ext)s"
			),
		)
		self.assertEqual(
			options["format"],
			"bestvideo[height<=?1080]+bestaudio/"
			"best[height<=?1080]/best"
		)

	def test_construit_les_options_audio(self):
		options = creer_options_api(
			"mp3",
			None,
			"unique",
			None,
			"downloads",
		)

		self.assertEqual(options["format"], "bestaudio/best")
		self.assertEqual(
			options["postprocessors"],
			[{
				"key": "FFmpegExtractAudio",
				"preferredcodec": "mp3",
			}],
		)

	def test_ajoute_la_selection_personnalisee(self):
		options = creer_options_api(
			"video",
			None,
			"custom",
			"1, 2, 3-5",
			"downloads",
		)

		self.assertEqual(options["playlist_items"], "1, 2, 3-5")
		self.assertNotIn("noplaylist", options)

	def test_ajoute_les_hooks_gui_seulement_si_fournis(self):
		progress_hook = lambda _progression: None
		post_hook = lambda _fichier: None

		options = creer_options_api(
			"video",
			None,
			"unique",
			None,
			"downloads",
			progress_hook,
			post_hook,
		)

		self.assertEqual(options["progress_hooks"], [progress_hook])
		self.assertEqual(options["post_hooks"], [post_hook])
		self.assertNotIn(
			"progress_hooks",
			creer_options_api("video", None, "unique", None, "downloads")
		)


if __name__ == "__main__":
	unittest.main()
