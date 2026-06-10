import base64
import json
import os
from PIL import Image

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

# Konfiguracja
data_dir = "D:\\szymon\\MAGISTERKA\\MAGISTERKA\\3d_print_diagnoser\\dataset"
output_file = "dataset_treningowy6.jsonl"

with open(output_file, 'w') as f:
    for category in os.listdir(data_dir):
        cat_path = os.path.join(data_dir, category)
        if os.path.isdir(cat_path):
            for img_name in os.listdir(cat_path):
                img_path = os.path.join(cat_path, img_name)
                with Image.open(img_path) as img:
                    img = img.convert("RGB")
                    img_resized = img.resize((512, 512), Image.Resampling.LANCZOS)
                img_resized.save(img_path, "JPEG", quality=85, optimize=True)
                base64_image = encode_image(img_path)
                entry = {
                    "messages": [
                        {"role": "user", "content": [
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                        ]},
                        {"role": "assistant", "content": category}
                    ]
                }
                f.write(json.dumps(entry) + '\n')

                                        # {"role": "system", "content": '''Your sole task is to analyze images of 3D printing failures and categorize the primary defect into exactly one of the following five categories:
# 1. Cracking 2. Layer_shifting 3. Off_platform 4. Stringing 5. Warping. Output only the category name. If multiple defects are present, choose the most prominent one'''},