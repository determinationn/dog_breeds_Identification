# -*- coding: utf-8 -*-
import tensorflow as tf
import numpy as np
from PIL import Image, UnidentifiedImageError
from pathlib import Path
import models
import settings
import os

# Load the model
model = models.my_densenet()
model.load_weights(settings.MODEL_PATH)

# Class names
class_names = ['台灣土狗', '柴犬', '臘腸狗', '比熊犬', '柯基', '秋田犬', '大麥町犬', '吉娃娃', '馬爾濟斯', '西施犬', 
               '羅得西亞背脊犬', '阿富汗獵犬', '米格魯', '惠比特犬', '挪威獵麋犬', '威瑪犬', '約克夏㹴', '波士頓㹴', 
               '迷你雪納瑞', '西高地白㹴', '黃金獵犬', '拉布拉多犬', '英國古代牧羊犬', '喜樂蒂牧羊犬', '邊境牧羊犬', 
               '羅威那', '德國牧羊犬', '杜賓犬', '迷你品犬', '藏獒', '法國鬥牛犬', '聖伯納犬', '阿拉斯加雪橇犬', 
               '哈士奇', '薩摩耶犬', '巴哥犬', '博美犬', '鬆獅犬', '貴賓狗']

# Image preprocessing
def preprocess_image(image):
    if image.mode != 'RGB':
        image = image.convert('RGB')
    image = image.resize((224, 224))
    image = np.array(image) / 255.0
    image = np.expand_dims(image, axis=0)
    return image

# Image prediction
def predict_image(image):
    img = preprocess_image(image)
    predictions = model.predict(img)

    # Check if predictions[0] is a 1D array
    if isinstance(predictions, np.ndarray) and predictions.ndim > 1:
        predictions = predictions[0]  # Take the first dimension if multidimensional
    
    # Ensure predictions contain enough classes
    if len(predictions) < len(class_names):
        raise ValueError("The model's output classes do not match the expected number of classes.")

    top_index = np.argmax(predictions)
    top_confidence = float(predictions[top_index])  # Ensure top_confidence is a float

    return top_index, top_confidence

# Process images and write results to a single text file
def process_images(image_folder, output_file):
    total_images = 0  # Initialize counter for total images processed
    with open(output_file, 'a', encoding='utf-8') as f:
        for image_path in Path(image_folder).glob('*.png'):
            try:
                image = Image.open(image_path)
                top_index, top_confidence = predict_image(image)
                predicted_class = class_names[top_index]
                
                animal_id = image_path.stem

                f.write(f"Image: {image_path.name}\n")
                f.write(f"Predicted Class: {predicted_class}\n")
                f.write(f"Confidence: {top_confidence:.4f}\n")
                f.write("\n")

                print(f'Image {image_path.name} processed, result written to {output_file}')
                total_images += 1  # Increment the counter for each processed image
            
            except UnidentifiedImageError:
                f.write(f"Image: {image_path.name}\n")
                f.write("Unidentifiable image format, recognition failed\n")
                f.write("\n")
                print(f"Unidentifiable image format: {image_path.name}")
            except Exception as e:
                f.write(f"Image: {image_path.name}\n")
                f.write(f"Recognition failed: {e}\n")
                f.write("\n")
                print(f'Failed to process image {image_path.name}: {e}')

        # Write the total count to the output file and print it
        f.write(f"\nTotal images processed: {total_images}\n")
    print(f"\nTotal images processed: {total_images}")

# Main function
def main():
    # Set the source folder for images and the output file path
    script_dir = os.path.dirname(__file__)
    image_folder = os.path.join(script_dir, '../../backend/animal_images')
    output_file = os.path.join(script_dir, '../../backend/results/all_results.txt')

    # Process images and output results
    process_images(image_folder, output_file)

if __name__ == '__main__':
    main()
