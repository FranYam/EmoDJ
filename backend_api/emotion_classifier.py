"""Chargeur du classificateur BiLSTM et prédiction des émotions."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import torch
import torch.nn as nn


class EmotionBiLSTM(nn.Module):
    """Architecture identique à celle utilisée dans le notebook."""

    def __init__(
        self,
        vocab_size: int,
        embedding_dim: int,
        hidden_dim: int,
        num_classes: int,
        pad_index: int,
        dropout_rate: float = 0.3,
    ) -> None:
        super().__init__()
        self.embedding = nn.Embedding(
            num_embeddings=vocab_size,
            embedding_dim=embedding_dim,
            padding_idx=pad_index,
        )
        self.lstm = nn.LSTM(
            input_size=embedding_dim,
            hidden_size=hidden_dim,
            num_layers=1,
            batch_first=True,
            bidirectional=True,
        )
        self.dropout = nn.Dropout(dropout_rate)
        self.fc = nn.Linear(hidden_dim * 2, num_classes)

    def forward(self, input_ids: torch.Tensor) -> torch.Tensor:
        embedded = self.embedding(input_ids)
        _, (hidden, _) = self.lstm(embedded)
        final_representation = torch.cat((hidden[-2], hidden[-1]), dim=1)
        logits = self.fc(self.dropout(final_representation))
        return logits


class EmotionClassifier:
    """Gère le prétraitement, l'inférence et les probabilités émises."""

    def __init__(self, model_directory: Path) -> None:
        if not model_directory.is_dir():
            raise FileNotFoundError(
                f"Dossier du modèle introuvable : {model_directory}"
            )

        self.device = torch.device("cpu")
        self.model_directory = model_directory
        self._load_artifacts()
        self.model = self._build_model()
        self.model.eval()

    def _read_json(self, filename: str) -> dict[str, Any]:
        with (self.model_directory / filename).open(
            "r",
            encoding="utf-8",
        ) as file:
            return json.load(file)

    def _load_artifacts(self) -> None:
        vocab_artifact = self._read_json("vocab.json")
        mapping_artifact = self._read_json("emotion_mapping.json")
        parameters_artifact = self._read_json("preprocessing_parameters.json")

        self.word_to_index = vocab_artifact["vocab"]
        self.pad_token = parameters_artifact["pad_token"]
        self.unk_token = parameters_artifact["unk_token"]
        self.max_sequence_length = int(parameters_artifact["max_sequence_length"])
        self.pad_index = int(self.word_to_index[self.pad_token])
        self.unk_index = int(self.word_to_index[self.unk_token])

        emotion_names = mapping_artifact["emotion_names"]
        self.index_to_emotion = {
            int(index): emotion
            for index, emotion in emotion_names.items()
        }

        checkpoint = torch.load(
            self.model_directory / "emotion_bilstm_model.pt",
            map_location=self.device,
            weights_only=True,
        )
        self.checkpoint_parameters = checkpoint["model_parameters"]
        self.model_state_dict = checkpoint["model_state_dict"]

    def _build_model(self) -> EmotionBiLSTM:
        parameters = self.checkpoint_parameters
        model = EmotionBiLSTM(
            vocab_size=int(parameters["vocab_size"]),
            embedding_dim=int(parameters["embedding_dim"]),
            hidden_dim=int(parameters["hidden_dim"]),
            num_classes=int(parameters["num_classes"]),
            pad_index=int(parameters["pad_index"]),
            dropout_rate=float(parameters["dropout_rate"]),
        ).to(self.device)
        model.load_state_dict(self.model_state_dict)
        return model

    def clean_text(self, text: str) -> str:
        text = str(text).lower()
        text = re.sub(r"http\S+|www\.\S+", " ", text)
        text = re.sub(r"[^a-zA-ZÀ-ÿ\s']", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def predict(self, text: str) -> dict[str, Any]:
        cleaned_text = self.clean_text(text)
        if not cleaned_text:
            return {
                "emotion": None,
                "confidence": 0.0,
                "probabilities": {},
                "cleaned_text": "",
            }

        sequence = [
            self.word_to_index.get(word, self.unk_index)
            for word in cleaned_text.split()
        ]
        if len(sequence) >= self.max_sequence_length:
            sequence = sequence[:self.max_sequence_length]
        else:
            sequence.extend(
                [self.pad_index]
                * (self.max_sequence_length - len(sequence))
            )

        input_ids = torch.tensor([sequence], dtype=torch.long, device=self.device)
        with torch.no_grad():
            logits = self.model(input_ids)
            probabilities = torch.softmax(logits, dim=1)[0]

        probabilities_by_emotion = {
            self.index_to_emotion[index]: float(probability.item())
            for index, probability in enumerate(probabilities)
        }
        predicted_index = int(torch.argmax(probabilities).item())
        predicted_emotion = self.index_to_emotion[predicted_index]
        confidence = float(probabilities[predicted_index].item())

        ordered_probabilities = dict(
            sorted(
                probabilities_by_emotion.items(),
                key=lambda item: item[1],
                reverse=True,
            )
        )
        return {
            "emotion": predicted_emotion,
            "confidence": confidence,
            "probabilities": ordered_probabilities,
            "cleaned_text": cleaned_text,
        }


@lru_cache(maxsize=1)
def get_emotion_classifier() -> EmotionClassifier:
    """Charge une seule fois le modèle dans le processus FastAPI."""
    repository_root = Path(__file__).resolve().parent.parent
    return EmotionClassifier(repository_root / "emotion_model_output")
