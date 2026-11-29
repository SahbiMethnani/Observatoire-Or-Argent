
from pathlib import Path
import tomllib

import requests

from modules.gemini_models import lister_modeles, modele_accepte_images


BASE_DIR = Path(__file__).resolve().parent


def main():
    with (BASE_DIR / "config.toml").open("rb") as config_file:
        config = tomllib.load(config_file)

    api_key = config["gemini"]["api_key"]

    try:
        models = lister_modeles(api_key)
    except requests.exceptions.RequestException as error:
        print("Erreur API :", error)
        return 1

    print("\n===== MODELES GEMINI DISPONIBLES =====\n")

    for model in models:
        print("Nom :", model.get("name"))
        print("Description :", model.get("description"))
        print("Input tokens :", model.get("inputTokenLimit"))
        print("Output tokens :", model.get("outputTokenLimit"))
        print("Actions :", model.get("supportedGenerationMethods"))
        print("-" * 60)

    print("\n===== MODELES COMPATIBLES AVEC generateContent ET LES IMAGES =====\n")
    for model in models:
        methods = model.get("supportedGenerationMethods", [])
        if (
            isinstance(methods, list)
            and "generateContent" in methods
            and modele_accepte_images(model)
        ):
            print(model.get("name"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())