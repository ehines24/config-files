#!/bin/python
import io
import sys
from PIL import Image, ImageEnhance
import ollama

def extract_text_from_image(image_path, model_name="qwen2.5vl:7b", enhance_contrast=True):
    MILLON = 1000000 
    try:
        # 1. Open and resize the image by 25%
        with Image.open(image_path) as img:
            width, height = img.size
            resize = (width * height >= (3 * MILLON)) # Resize if more than 3 megapixels
            new_size = (int(width * 0.25), int(height * 0.25))
            if resize:
                resized_img = img.resize(new_size, Image.Resampling.LANCZOS)
            else:
                resized_img = img 

            # Optional: Boost contrast slightly to mimic ImageMagick's normalize
            if enhance_contrast:
                enhancer = ImageEnhance.Contrast(resized_img)
                optimized_img = enhancer.enhance(1.2)
            else:
                optimized_img = resized_img
            
            # Save to a byte buffer so we don't have to write a new file to disk
            img_byte_arr = io.BytesIO()
            optimized_img.save(img_byte_arr, format='JPEG')
            image_bytes = img_byte_arr.getvalue()

        if resize:
            print(f"Processing {image_path} (Resized to {new_size[0]}x{new_size[1]})...")
        else:
            print(f"Processing {image_path} (Image is small. Keeping original size.)...")

        # 2. Send the image bytes directly to Ollama
        response = ollama.chat(
            model=model_name,
            messages=[
                {
                    'role': 'user',
                    'content': 'Extract text, no intros or other conversational filler, ensure bullets are valid markdown',
                    'images': [image_bytes]
                }
            ],
            stream=True # Streams the text as it is generated
        )

        # 3. Print the output as it arrives
        for chunk in response:
            print(chunk['message']['content'], end='', flush=True)
        print("\n")

    except FileNotFoundError:
        print(f"Error: The file '{image_path}' could not be found.")
    except Exception as e:
        print(f"An error occurred: {e}. Please note that ollama must be installed an running and that {model_name} must have been pulled.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ocr_script.py <path_to_image> <optional_custom_model>")
    if len(sys.argv) > 2:
        print(f"Using custom model {sys.argv[2]}")
        extract_text_from_image(sys.argv[1], model_name=sys.argv[2], enhance_contrast=False)
    else:
        extract_text_from_image(sys.argv[1], enhance_contrast=False)
