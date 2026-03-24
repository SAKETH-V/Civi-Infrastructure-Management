import tensorflow as tf
from PIL import Image
import numpy as np

# Load a pre-trained model (MobileNetV2 is efficient for beginners)
model = tf.keras.applications.MobileNetV2(weights='imagenet')


def classify_image(image_file):
    # 1. Process Image
    img = Image.open(image_file).convert('RGB')
    img = img.resize((224, 224))
    img_array = tf.keras.preprocessing.image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = tf.keras.applications.mobilenet_v2.preprocess_input(img_array)

    # 2. Predict
    predictions = model.predict(img_array)
    decoded = tf.keras.applications.mobilenet_v2.decode_predictions(predictions, top=1)[0]

    # 3. Custom Logic for Civic Echo
    # In a real app, you'd train this specifically for potholes.
    # For now, we simulate the logic based on the AI's top detection.
    label = decoded[0][1].replace('_', ' ').title()

    # Automated Priority Mapping (From your abstract)
    priority = "Medium"
    if "pothole" in label.lower() or "break" in label.lower():
        priority = "High"
    elif "trash" in label.lower() or "waste" in label.lower():
        priority = "Low"

    return label, priority