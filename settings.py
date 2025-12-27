# settings.py

# ML Model path (absolute)
DETECTION_MODEL = "C:/Users/jatin/Desktop/projects/waste-detection/weights/best.pt"

# Webcam index
WEBCAM_PATH = 0

# Waste categories
RECYCLABLE = [
    'cardboard_box', 'can', 'plastic_bottle_cap',
    'plastic_bottle', 'reuseable_paper'
]

NON_RECYCLABLE = [
    'plastic_bag', 'scrap_paper', 'stick',
    'plastic_cup', 'snack_bag', 'plastic_box',
    'straw', 'plastic_cup_lid', 'scrap_plastic',
    'cardboard_bowl', 'plastic_cultery'
]

HAZARDOUS = [
    'battery', 'chemical_spray_can',
    'chemical_plastic_bottle', 'chemical_plastic_gallon',
    'light_bulb', 'paint_bucket'
]
