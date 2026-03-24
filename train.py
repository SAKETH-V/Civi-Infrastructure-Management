"""
Civic Echo — Model Training Script (Phase 3)
=============================================
Run this script once you have a labelled dataset of images.

Dataset directory structure expected:
    civic_echo/dataset/
    ├── train/
    │   ├── Pothole/          ← images of potholes
    │   ├── Streetlight/      ← images of broken/faulty streetlights
    │   └── Trash_Illegal_Dump/ ← images of trash/illegal dumping
    └── val/
        ├── Pothole/
        ├── Streetlight/
        └── Trash_Illegal_Dump/

Usage:
    python3 civic_echo/train.py

The trained model is saved to: civic_echo/saved_model/civic_echo_model.keras
"""

import os
import warnings

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
warnings.filterwarnings("ignore")

import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from model import build_model, MODEL_PATH, MODEL_DIR, IMG_SIZE, CLASS_NAMES

DATASET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataset")
TRAIN_DIR = os.path.join(DATASET_DIR, "train")
VAL_DIR = os.path.join(DATASET_DIR, "val")
BATCH_SIZE = 32
EPOCHS_FROZEN = 10
EPOCHS_FINE_TUNE = 5


def train():
    if not os.path.isdir(TRAIN_DIR):
        print(f"[ERROR] Training directory not found: {TRAIN_DIR}")
        print("Please create the dataset directory structure described in the docstring.")
        return

    train_datagen = ImageDataGenerator(
        rescale=1.0 / 255,
        rotation_range=20,
        width_shift_range=0.15,
        height_shift_range=0.15,
        shear_range=0.1,
        zoom_range=0.2,
        horizontal_flip=True,
        fill_mode="nearest",
    )

    val_datagen = ImageDataGenerator(rescale=1.0 / 255)

    train_gen = train_datagen.flow_from_directory(
        TRAIN_DIR,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        classes=CLASS_NAMES,
    )

    val_gen = val_datagen.flow_from_directory(
        VAL_DIR,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        classes=CLASS_NAMES,
    )

    print("\n[1/3] Building model with frozen MobileNetV2 base...")
    model = build_model()
    model.summary()

    checkpoint = tf.keras.callbacks.ModelCheckpoint(
        MODEL_PATH,
        monitor="val_accuracy",
        save_best_only=True,
        verbose=1,
    )
    early_stop = tf.keras.callbacks.EarlyStopping(
        monitor="val_accuracy",
        patience=3,
        restore_best_weights=True,
        verbose=1,
    )
    reduce_lr = tf.keras.callbacks.ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.5,
        patience=2,
        verbose=1,
    )

    print(f"\n[2/3] Training top layers for {EPOCHS_FROZEN} epochs...")
    model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=EPOCHS_FROZEN,
        callbacks=[checkpoint, early_stop, reduce_lr],
    )

    print(f"\n[3/3] Fine-tuning last 30 layers for {EPOCHS_FINE_TUNE} more epochs...")
    base_model = model.layers[3]
    base_model.trainable = True
    for layer in base_model.layers[:-30]:
        layer.trainable = False

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=EPOCHS_FINE_TUNE,
        callbacks=[checkpoint, early_stop, reduce_lr],
    )

    print(f"\n[DONE] Model saved to: {MODEL_PATH}")
    val_loss, val_acc = model.evaluate(val_gen, verbose=0)
    print(f"Final validation accuracy: {val_acc * 100:.2f}%")


if __name__ == "__main__":
    train()
