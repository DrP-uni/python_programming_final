import cv2
import numpy as np
import os

def extract_cards_no_borders(image_path, output_folder):
    img = cv2.imread(image_path)
    if img is None:
        print(f"Error: Could not read {image_path}")
        return

    # 1. Detect the 'Content Area' (ignoring outer white margins)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Threshold to find anything that isn't white (background ~255)
    _, thresh = cv2.threshold(gray, 250, 255, cv2.THRESH_BINARY_INV)
    
    # Get coordinates of all non-zero (non-white) pixels
    coords = cv2.findNonZero(thresh)
    x, y, w, h = cv2.boundingRect(coords)
    
    # 2. Crop the image to just the block of cards
    tight_block = img[y:y+h, x:x+w]
    
    # 3. Slice this 'tight' block into 3x3
    rows, cols = 3, 3
    cell_h = h // rows
    cell_w = w // cols
    
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    base_name = os.path.basename(image_path).split('.')[0]
    
    count = 0
    for r in range(rows):
        for c in range(cols):
            y1, y2 = r * cell_h, (r + 1) * cell_h
            x1, x2 = c * cell_w, (c + 1) * cell_w
            
            card = tight_block[y1:y2, x1:x2]
            
            # Check for empty slots (common in file -6 and -10)
            if np.mean(card) < 250:
                out_path = os.path.join(output_folder, f"{base_name}_card_{count}.png")
                cv2.imwrite(out_path, card)
                count += 1

# Apply to one of your settlement card files
# Process the specific settlement card files
files = [
    "test/249117-p4swxo-411-200701005019-3.png", "test/249117-p4swxo-411-200701005019-4.png",
    "test/249117-p4swxo-411-200701005019-5.png", "test/249117-p4swxo-411-200701005019-6.png",
    "test/249117-p4swxo-411-200701005019-7.png", "test/249117-p4swxo-411-200701005019-8.png",
    "test/249117-p4swxo-411-200701005019-9.png", "test/249117-p4swxo-411-200701005019-10.png",
    "test/249117-p4swxo-411-200701005019-11.png", "test/249117-p4swxo-411-200701005019-12.png"
]

for f in files:
    extract_cards_no_borders(f, "test")
