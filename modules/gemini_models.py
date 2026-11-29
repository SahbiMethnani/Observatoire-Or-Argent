from typing import Any

import requests


MODELS_URL = "https://generativelanguage.googleapis.com/v1beta/models"
IMAGE_MODEL_PREFIXES = ("models/gemini-", "models/gemma-4-")
NON_IMAGE_MODEL_MARKERS = ("-audio", "transcribe", "-tts", "-live")


def lister_modeles(api_key: str) -> list[dict[str, Any]]:
    response = requests.get(
        MODELS_URL,
        headers={"x-goog-api-key": api_key},
        params={"pageSize": 1000},
        timeout=30
    )
    response.raise_for_status()

    data = response.json()
    if not isinstance(data, dict) or not isinstance(data.get("models", []), list):
        raise ValueError("Réponse inattendue lors de la récupération des modèles Gemini.")

    return [
        model for model in data.get("models", [])
        if isinstance(model, dict)
    ]


def modele_accepte_images(model: dict[str, Any]) -> bool:
    name = model.get("name")
    if not isinstance(name, str) or not name.startswith(IMAGE_MODEL_PREFIXES):
        return False

    if any(marker in name.lower() for marker in NON_IMAGE_MODEL_MARKERS):
        return False

    modalities = model.get("supportedInputModalities")
    if modalities is not None:
        return (
            isinstance(modalities, list)
            and any(
                isinstance(modality, str) and modality.upper() == "IMAGE"
                for modality in modalities
            )
        )

    return True
