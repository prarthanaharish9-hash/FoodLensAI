"""AI food image recognition helper using Hugging Face Transformers."""

from typing import Any, Dict, List, Optional
from PIL import Image, ImageOps
from transformers import (
    AutoImageProcessor,
    AutoModelForImageClassification,
    AutoModelForZeroShotImageClassification,
    AutoProcessor,
    pipeline,
)

from food_data import FOOD_DATABASE, map_classifier_label_to_food_key

CONFIDENCE_UNCERTAIN_THRESHOLD = 35.0
FRESHNESS_UNCERTAIN_THRESHOLD = 45.0
UNKNOWN_DISTRACTOR_PROMPT = "a blurry image or non-food object that is not a dish or fruit"

FRESHNESS_PROMPTS = {
    "Fresh": "a clear photo of fresh, ripe, clean, unspoiled fruit or vegetable with vibrant natural color and smooth skin",
    "Possibly Spoiled": "a photo of spoiled, rotten, moldy, bruised, shriveled, or decaying fruit or vegetable with dark spots",
    "Uncertain": "a blurry, unclear, dark, or non-produce image or cooked dish that is not raw fruit or vegetable",
}


class FoodPredictor:
    """Loads Hugging Face vision models lazily and predicts top food candidates."""

    def __init__(self) -> None:
        self._clip_pipeline = None
        self._clip_attempted = False
        self._indian_pipeline = None
        self._general_pipeline = None

    def _get_clip_pipeline(self):
        if not self._clip_attempted:
            self._clip_attempted = True
            model_id = "openai/clip-vit-base-patch32"
            try:
                # Fast path if already cached locally
                clip_model = AutoModelForZeroShotImageClassification.from_pretrained(
                    model_id, local_files_only=True
                )
                clip_proc = AutoProcessor.from_pretrained(
                    model_id, local_files_only=True
                )
                self._clip_pipeline = pipeline(
                    "zero-shot-image-classification",
                    model=clip_model,
                    tokenizer=clip_proc.tokenizer,
                    image_processor=clip_proc.image_processor,
                )
            except Exception:
                try:
                    # Download once if online
                    self._clip_pipeline = pipeline(
                        "zero-shot-image-classification",
                        model=model_id,
                    )
                except Exception as exc:
                    print(
                        "CLIP zero-shot model unavailable, falling back to cached food classifiers:",
                        exc,
                    )
                    self._clip_pipeline = None
        return self._clip_pipeline

    @staticmethod
    def _load_local_classifier(model_id: str):
        model = AutoModelForImageClassification.from_pretrained(
            model_id, local_files_only=True
        )
        processor = AutoImageProcessor.from_pretrained(
            model_id, local_files_only=True
        )
        return pipeline(
            "image-classification",
            model=model,
            image_processor=processor,
        )

    def _get_fallback_pipelines(self):
        if self._indian_pipeline is None:
            try:
                self._indian_pipeline = self._load_local_classifier(
                    "dima806/indian_food_image_detection"
                )
            except Exception as exc:
                print("Indian food fallback model unavailable:", exc)
                self._indian_pipeline = False

        if self._general_pipeline is None:
            try:
                self._general_pipeline = self._load_local_classifier(
                    "nateraw/food"
                )
            except Exception as exc:
                print("General food fallback model unavailable:", exc)
                self._general_pipeline = False

        return self._indian_pipeline or None, self._general_pipeline or None

    @staticmethod
    def preprocess_image(image_path: str) -> Image.Image:
        """Open, validate, fix EXIF orientation, and convert image to RGB."""
        with Image.open(image_path) as img:
            fixed = ImageOps.exif_transpose(img)
            return fixed.convert("RGB")

    def predict(self, image_path: str, top_k: int = 3) -> Dict[str, Any]:
        """Predict top food matches for an uploaded image without fabricating scores."""
        pil_image = self.preprocess_image(image_path)

        clip_pipe = self._get_clip_pipeline()
        if clip_pipe is not None:
            return self._predict_with_clip(clip_pipe, pil_image, top_k=top_k)

        return self._predict_with_fallback(pil_image, top_k=top_k)

    def predict_multi_food(
        self, image_path: str, min_confidence: float = 25.0, max_items: int = 4
    ) -> Dict[str, Any]:
        """Scan full plate and spatial crops to suggest multiple distinct dishes when present."""
        pil_image = self.preprocess_image(image_path)
        full_result = self._predict_pil(pil_image, top_k=3)

        width, height = pil_image.size
        crops = [
            pil_image.crop((0, 0, width // 2, height)),
            pil_image.crop((width // 2, 0, width, height)),
            pil_image.crop((0, 0, width, height // 2)),
            pil_image.crop((0, height // 2, width, height)),
        ]

        best_by_key: Dict[str, Dict[str, Any]] = {}
        for pred in full_result.get("top_predictions", []):
            key = pred.get("food_key")
            if key and (pred["confidence"] >= min_confidence or not best_by_key):
                best_by_key[key] = dict(pred)

        for crop in crops:
            if crop.width < 40 or crop.height < 40:
                continue
            crop_res = self._predict_pil(crop, top_k=2)
            for pred in crop_res.get("top_predictions", []):
                key = pred.get("food_key")
                conf = pred.get("confidence", 0.0)
                if not key or conf < min_confidence:
                    continue
                if key not in best_by_key or conf > best_by_key[key]["confidence"]:
                    best_by_key[key] = dict(pred)

        detected_items = sorted(
            best_by_key.values(), key=lambda x: x["confidence"], reverse=True
        )[:max_items]

        full_result["multi_items"] = detected_items
        return full_result

    def _predict_pil(self, pil_image: Image.Image, top_k: int = 3) -> Dict[str, Any]:
        clip_pipe = self._get_clip_pipeline()
        if clip_pipe is not None:
            return self._predict_with_clip(clip_pipe, pil_image, top_k=top_k)
        return self._predict_with_fallback(pil_image, top_k=top_k)

    def predict_freshness(self, image_path: str) -> Dict[str, Any]:
        """Classify produce visual appearance as Fresh, Possibly Spoiled, or Uncertain."""
        disclaimer = (
            "Experimental visual estimate only: image-based freshness detection "
            "cannot reliably establish food safety. Always inspect smell, texture, "
            "and firmness before eating."
        )
        pil_image = self.preprocess_image(image_path)
        clip_pipe = self._get_clip_pipeline()
        if clip_pipe is None:
            return {
                "status": "Uncertain",
                "confidence": 0.0,
                "scores": {},
                "model_used": "Freshness model unavailable offline",
                "disclaimer": disclaimer,
            }

        prompt_to_status = {prompt: status for status, prompt in FRESHNESS_PROMPTS.items()}
        results = clip_pipe(pil_image, candidate_labels=list(prompt_to_status.keys()))

        scores: Dict[str, float] = {}
        for item in results:
            label_status = prompt_to_status[item["label"]]
            scores[label_status] = round(float(item["score"]) * 100.0, 1)

        best = results[0] if results else None
        best_status = prompt_to_status[best["label"]] if best else "Uncertain"
        best_conf = round(float(best["score"]) * 100.0, 1) if best else 0.0

        if best_conf < FRESHNESS_UNCERTAIN_THRESHOLD:
            best_status = "Uncertain"

        return {
            "status": best_status,
            "confidence": best_conf,
            "scores": scores,
            "model_used": "CLIP Zero-Shot (openai/clip-vit-base-patch32)",
            "disclaimer": disclaimer,
        }

    def _predict_with_clip(
        self, clip_pipe, pil_image: Image.Image, top_k: int = 3
    ) -> Dict[str, Any]:
        prompt_to_key = {
            info["clip_prompt"]: key for key, info in FOOD_DATABASE.items()
        }
        candidate_labels = list(prompt_to_key.keys()) + [UNKNOWN_DISTRACTOR_PROMPT]

        results = clip_pipe(pil_image, candidate_labels=candidate_labels)

        top_result_is_unknown = bool(
            results and results[0]["label"] == UNKNOWN_DISTRACTOR_PROMPT
        )

        top_predictions: List[Dict[str, Any]] = []
        for item in results:
            if item["label"] == UNKNOWN_DISTRACTOR_PROMPT:
                continue
            food_key = prompt_to_key[item["label"]]
            food_info = FOOD_DATABASE[food_key]
            confidence = round(float(item["score"]) * 100.0, 1)
            top_predictions.append(
                {
                    "food_key": food_key,
                    "name": food_info["name"],
                    "confidence": confidence,
                    "raw_label": item["label"],
                }
            )
            if len(top_predictions) >= top_k:
                break

        best = top_predictions[0] if top_predictions else None
        best_conf = best["confidence"] if best else 0.0
        is_uncertain = (
            top_result_is_unknown
            or best is None
            or best_conf < CONFIDENCE_UNCERTAIN_THRESHOLD
        )

        return {
            "top_predictions": top_predictions,
            "best_food_key": best["food_key"] if best else "",
            "best_name": best["name"] if best else "Unknown Food",
            "best_confidence": best_conf,
            "is_uncertain": is_uncertain,
            "model_used": "CLIP Zero-Shot (openai/clip-vit-base-patch32)",
        }

    def _predict_with_fallback(
        self, pil_image: Image.Image, top_k: int = 3
    ) -> Dict[str, Any]:
        indian_pipe, general_pipe = self._get_fallback_pipelines()

        indian_preds = indian_pipe(pil_image, top_k=5) if indian_pipe else []
        general_preds = general_pipe(pil_image, top_k=5) if general_pipe else []

        indian_top_score = indian_preds[0]["score"] if indian_preds else 0.0
        general_top_score = general_preds[0]["score"] if general_preds else 0.0

        if indian_top_score >= general_top_score and indian_preds:
            chosen_preds = indian_preds
            model_used = "Indian Food Classifier (dima806/indian_food_image_detection)"
        elif general_preds:
            chosen_preds = general_preds
            model_used = "Food-101 Classifier (nateraw/food)"
        else:
            return {
                "top_predictions": [],
                "best_food_key": "",
                "best_name": "Unknown Food",
                "best_confidence": 0.0,
                "is_uncertain": True,
                "model_used": "No AI model available",
            }

        top_predictions: List[Dict[str, Any]] = []
        seen_keys = set()

        for item in chosen_preds:
            raw_label = item["label"]
            confidence = round(float(item["score"]) * 100.0, 1)
            mapped_key = map_classifier_label_to_food_key(raw_label)

            if mapped_key and mapped_key in seen_keys:
                continue
            if mapped_key:
                seen_keys.add(mapped_key)
                display_name = FOOD_DATABASE[mapped_key]["name"]
            else:
                display_name = raw_label.replace("_", " ").title()

            top_predictions.append(
                {
                    "food_key": mapped_key or "",
                    "name": display_name,
                    "confidence": confidence,
                    "raw_label": raw_label,
                }
            )
            if len(top_predictions) >= top_k:
                break

        best = top_predictions[0] if top_predictions else None
        best_conf = best["confidence"] if best else 0.0

        return {
            "top_predictions": top_predictions,
            "best_food_key": best["food_key"] if best else "",
            "best_name": best["name"] if best else "Unknown Food",
            "best_confidence": best_conf,
            "is_uncertain": best_conf < CONFIDENCE_UNCERTAIN_THRESHOLD or not (best and best["food_key"]),
            "model_used": model_used,
        }


predictor = FoodPredictor()
