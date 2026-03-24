"""
Civic Echo — CNN Image Classifier (Phase 3)
Architecture: MobileNetV2 (pretrained on ImageNet) + custom classification head
Classes: Pothole | Streetlight | Trash / Illegal Dump
"""

import os
import io
import numpy as np
import warnings

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
warnings.filterwarnings("ignore")

CLASS_NAMES = ["Pothole", "Streetlight", "Trash / Illegal Dump"]
IMG_SIZE = (224, 224)
NUM_CLASSES = len(CLASS_NAMES)

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_model")
MODEL_PATH = os.path.join(MODEL_DIR, "civic_echo_model.keras")

_model = None
_tf_available = None


def _check_tf() -> bool:
    global _tf_available
    if _tf_available is not None:
        return _tf_available
    try:
        import tensorflow as tf
        _tf_available = True
    except Exception:
        _tf_available = False
    return _tf_available


def build_model():
    import tensorflow as tf
    from tensorflow.keras import layers, models
    from tensorflow.keras.applications import MobileNetV2
    from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

    base_model = MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights="imagenet",
    )
    base_model.trainable = False

    inputs = tf.keras.Input(shape=(224, 224, 3))
    x = preprocess_input(inputs)
    x = base_model(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(NUM_CLASSES, activation="softmax")(x)

    model = models.Model(inputs, outputs)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def load_or_init_model():
    global _model
    if _model is not None:
        return _model

    import tensorflow as tf

    if os.path.exists(MODEL_PATH):
        _model = tf.keras.models.load_model(MODEL_PATH)
    else:
        os.makedirs(MODEL_DIR, exist_ok=True)
        _model = build_model()
        _model.save(MODEL_PATH)

    return _model


def preprocess_image(image_bytes: bytes) -> np.ndarray:
    from PIL import Image
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize(IMG_SIZE)
    arr = np.array(img, dtype=np.float32)
    arr = np.expand_dims(arr, axis=0)
    return arr


def predict_image(image_bytes: bytes) -> dict:
    if not _check_tf():
        return {
            "predicted_class": None,
            "confidence": 0.0,
            "all_scores": {},
            "is_trained": False,
            "error": "TensorFlow is not available in this environment.",
        }

    try:
        model = load_or_init_model()
        arr = preprocess_image(image_bytes)

        from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
        arr_processed = preprocess_input(arr.copy())

        preds = model.predict(arr_processed, verbose=0)[0]

        top_idx = int(np.argmax(preds))
        top_class = CLASS_NAMES[top_idx]
        confidence = float(preds[top_idx]) * 100

        all_scores = {
            CLASS_NAMES[i]: round(float(preds[i]) * 100, 2)
            for i in range(NUM_CLASSES)
        }

        return {
            "predicted_class": top_class,
            "confidence": round(confidence, 2),
            "all_scores": all_scores,
            "is_trained": os.path.exists(MODEL_PATH),
            "error": None,
        }

    except Exception as e:
        return {
            "predicted_class": None,
            "confidence": 0.0,
            "all_scores": {},
            "is_trained": False,
            "error": str(e),
        }
