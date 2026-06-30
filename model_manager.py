# model_manager.py
import os
import numpy as np
import tensorflow as tf
import time  # Latency calculation ke liye add kiya gaya hai
from tensorflow.keras import layers, models, callbacks
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from typing import Tuple, Optional
from PIL import Image
import streamlit as st

from utils import logger, CLASS_NAMES, MODEL_PATH, CONFIDENCE_THRESHOLD

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
TRAIN_DIR = os.path.join(BASE_DIR, "Waste_Dataset_Split", "train")
TEST_DIR  = os.path.join(BASE_DIR, "Waste_Dataset_Split", "test")

# ──────────────────────────────────────────────────────────────────────────────
# Dataset Verification on Startup
# ──────────────────────────────────────────────────────────────────────────────
def verify_dataset_and_log() -> dict:
    """Verify dataset status and return statistics."""
    model_exists = os.path.exists(MODEL_PATH)

    # Count real images from split dataset
    total_images = 0
    images_per_class = {}
    for cls in CLASS_NAMES:
        train_path = os.path.join(TRAIN_DIR, cls)
        test_path  = os.path.join(TEST_DIR,  cls)
        count = 0
        if os.path.exists(train_path):
            count += len([f for f in os.listdir(train_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        if os.path.exists(test_path):
            count += len([f for f in os.listdir(test_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        images_per_class[cls] = count
        total_images += count

    dataset_stats = {
        "model_exists": model_exists,
        "total_images": total_images,
        "images_per_class": images_per_class,
        "last_verified": __import__('datetime').datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    logger.info("=" * 50)
    logger.info("DATASET VERIFICATION ON STARTUP")
    logger.info(f"Model file '{MODEL_PATH}' exists: {model_exists}")
    logger.info(f"Total dataset images: {dataset_stats['total_images']}")
    for cls, count in dataset_stats['images_per_class'].items():
        logger.info(f"  - {cls}: {count} images")
    logger.info(f"Last verified: {dataset_stats['last_verified']}")
    logger.info("=" * 50)

    return dataset_stats


# ──────────────────────────────────────────────────────────────────────────────
# Train Model with Real Images
# ──────────────────────────────────────────────────────────────────────────────
def train_and_save_model(epochs: int = 10, progress_callback=None):
    """Retrain the model using real images from Waste_Dataset_Split."""
    logger.info(f"Starting retraining with real data for {epochs} epochs...")

    # Data generators
    train_datagen = ImageDataGenerator(
        rescale=1.0 / 255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True,
        fill_mode='nearest'
    )
    test_datagen = ImageDataGenerator(rescale=1.0 / 255)

    train_generator = train_datagen.flow_from_directory(
        TRAIN_DIR,
        target_size=(224, 224),
        batch_size=32,
        class_mode='categorical',
        shuffle=True
    )
    val_generator = test_datagen.flow_from_directory(
        TEST_DIR,
        target_size=(224, 224),
        batch_size=32,
        class_mode='categorical',
        shuffle=False
    )

    logger.info(f"Training samples: {train_generator.samples}")
    logger.info(f"Validation samples: {val_generator.samples}")

    # Build model using MobileNetV2 base
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights='imagenet'
    )
    base_model.trainable = False

    model = models.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.Dense(256, activation='relu'),
        layers.Dropout(0.3),
        layers.Dense(128, activation='relu'),
        layers.Dropout(0.2),
        layers.Dense(len(CLASS_NAMES), activation='softmax')
    ])

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )

    class ProgressCallback(callbacks.Callback):
        def on_epoch_end(self, epoch, logs=None):
            if progress_callback:
                acc     = logs.get('accuracy', 0) * 100
                val_acc = logs.get('val_accuracy', 0) * 100
                progress_callback(epoch + 1, epochs, acc, val_acc)
            logger.info(
                f"Epoch {epoch+1}/{epochs} - "
                f"accuracy: {logs.get('accuracy',0)*100:.2f}% - "
                f"val_accuracy: {logs.get('val_accuracy',0)*100:.2f}%"
            )

    callback_list = [
        ProgressCallback(),
        callbacks.EarlyStopping(monitor='val_accuracy', patience=5, restore_best_weights=True),
        callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=3, min_lr=1e-6),
        callbacks.ModelCheckpoint(filepath=MODEL_PATH, monitor='val_accuracy', save_best_only=True),
    ]

    history = model.fit(
        train_generator,
        epochs=epochs,
        validation_data=val_generator,
        callbacks=callback_list,
        verbose=0
    )

    model.save(MODEL_PATH)
    logger.info(f"Model saved to {MODEL_PATH}")

    final_acc     = history.history['accuracy'][-1] * 100
    final_val_acc = history.history['val_accuracy'][-1] * 100

    return model, final_acc, final_val_acc


# ──────────────────────────────────────────────────────────────────────────────
# Load Model
# ──────────────────────────────────────────────────────────────────────────────
def load_model():
    """Load existing model or return None if not found."""
    if os.path.exists(MODEL_PATH):
        try:
            model = tf.keras.models.load_model(MODEL_PATH)
            logger.info(f"Model loaded successfully from {MODEL_PATH}")
            return model
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            return None
    else:
        logger.warning(f"Model file {MODEL_PATH} not found. Please retrain the model.")
        return None


# ──────────────────────────────────────────────────────────────────────────────
# Predict
# ──────────────────────────────────────────────────────────────────────────────
def predict(img: Image.Image, model) -> Tuple[Optional[str], Optional[float], float]:
    """Predict waste category from image and track processing latency."""
    if model is None:
        logger.warning("Prediction attempted but model not loaded")
        return None, None, 0.0

    start_time = time.time()  # Start timing execution latency

    arr  = np.array(img.convert("RGB").resize((224, 224)), dtype=np.float32) / 255.0
    arr  = np.expand_dims(arr, 0)
    preds = model.predict(arr, verbose=0)[0]
    idx  = int(np.argmax(preds))
    conf = float(preds[idx]) * 100
    category = CLASS_NAMES[idx]

    if conf < CONFIDENCE_THRESHOLD:
        category = "other"
        logger.info(f"Low confidence ({conf:.1f}%) prediction, falling back to 'other'")
    else:
        logger.info(f"Predicted: {category} with {conf:.1f}% confidence")

    latency = time.time() - start_time  # Calculate total seconds elapsed
    return category, round(conf, 1), round(latency, 3)