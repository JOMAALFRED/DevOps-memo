import json
import sys
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

# Ajouter le dossier src au chemin d'import Python.
SOURCE_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SOURCE_DIR))

import server


class DemoWebTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Démarrer le serveur sur un port libre pour les tests.
        cls.http_server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            server.DemoHandler
        )
        cls.port = cls.http_server.server_address[1]

        cls.thread = threading.Thread(
            target=cls.http_server.serve_forever,
            daemon=True
        )
        cls.thread.start()

        cls.base_url = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls):
        # Arrêter proprement le serveur de test.
        cls.http_server.shutdown()
        cls.http_server.server_close()
        cls.thread.join(timeout=5)

    def test_health_endpoint(self):
        with urlopen(f"{self.base_url}/health", timeout=5) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers.get_content_type(), "application/json")

            data = json.loads(response.read().decode("utf-8"))

        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["service"], "devops-memo-demo")

    def test_version_endpoint(self):
        with urlopen(f"{self.base_url}/version", timeout=5) as response:
            self.assertEqual(response.status, 200)
            data = json.loads(response.read().decode("utf-8"))

        self.assertEqual(data["application"], "devops-memo-demo")
        self.assertEqual(data["version"], server.APP_VERSION)
        self.assertEqual(data["color"], server.APP_COLOR)

    def test_homepage(self):
        with urlopen(f"{self.base_url}/", timeout=5) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers.get_content_type(), "text/html")

            html = response.read().decode("utf-8")

        self.assertIn("DevOps Memo Demo", html)
        self.assertIn(f"Version {server.APP_VERSION}", html)
        self.assertIn(server.APP_COLOR.upper(), html)

    def test_unknown_route_returns_404(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(f"{self.base_url}/route-inconnue", timeout=5)

        self.assertEqual(error.exception.code, 404)

        body = json.loads(error.exception.read().decode("utf-8"))
        self.assertEqual(body["error"], "Not Found")


if __name__ == "__main__":
    unittest.main()
