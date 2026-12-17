"""Centralized nutrition database and serving calculation helpers for FoodLens AI."""

from typing import Any, Dict, List, Optional


PORTION_MULTIPLIERS = {
    "small": {"label": "Small (0.75x)", "multiplier": 0.75},
    "medium": {"label": "Medium (1.0x - Default)", "multiplier": 1.0},
    "large": {"label": "Large (1.5x)", "multiplier": 1.5},
}


# All nutrition values are approximate values per 100g based on standard
# food composition tables (IFCT / USDA averages).
FOOD_DATABASE: Dict[str, Dict[str, Any]] = {
    "dosa": {
        "name": "Dosa (Plain / Masala)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 120,
        "per_100g": {"calories": 168, "protein": 3.9, "carbs": 29.0, "fat": 3.7, "fiber": 1.8, "sugar": 0.8},
        "vitamins": "Vitamin B1, Folate",
        "minerals": "Iron, Magnesium",
        "clip_prompt": "a photo of Indian dosa crispy fermented crepe on a plate",
        "aliases": ["dosa", "masala_dosa", "plain_dosa"],
        "benefits": [
            "Fermented rice and lentil batter supports gut digestion.",
            "Provides quick energy from complex carbohydrates.",
            "Pairing with sambar adds extra plant protein and fiber.",
        ],
        "healthy_alternative": "Choose plain or ragi dosa with minimal oil/ghee and extra sambar.",
    },
    "idli": {
        "name": "Idli",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 120,
        "per_100g": {"calories": 128, "protein": 4.2, "carbs": 26.0, "fat": 0.6, "fiber": 1.5, "sugar": 0.5},
        "vitamins": "Vitamin B1, Vitamin B2",
        "minerals": "Iron, Phosphorus",
        "clip_prompt": "a photo of white steamed South Indian idli rice cakes",
        "aliases": ["idli", "idly"],
        "benefits": [
            "Steamed with very little fat, making it light and easy to digest.",
            "Fermentation improves B-vitamin and mineral bioavailability.",
            "Good source of plant-based energy when paired with sambar.",
        ],
        "healthy_alternative": "Try oats idli or ragi idli with vegetable sambar for higher fiber.",
    },
    "steamed_rice": {
        "name": "Steamed Rice",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 150,
        "per_100g": {"calories": 130, "protein": 2.7, "carbs": 28.2, "fat": 0.3, "fiber": 0.4, "sugar": 0.1},
        "vitamins": "Vitamin B3 (Niacin), B6",
        "minerals": "Manganese, Selenium",
        "clip_prompt": "a bowl or plate of plain white steamed cooked rice",
        "aliases": ["rice", "steamed_rice", "white_rice"],
        "benefits": [
            "Easily digestible source of carbohydrates for quick energy.",
            "Low in fat and naturally gluten-free.",
            "Best balanced with dal, curd, or vegetable curry for protein.",
        ],
        "healthy_alternative": "Switch part of white rice to brown rice, millets, or pair with high-fiber dal.",
    },
    "chapati": {
        "name": "Chapati (Whole Wheat Roti)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 80,
        "per_100g": {"calories": 240, "protein": 8.0, "carbs": 46.0, "fat": 2.5, "fiber": 6.5, "sugar": 1.2},
        "vitamins": "Vitamin B1, B3, Folate",
        "minerals": "Iron, Zinc, Magnesium",
        "clip_prompt": "a photo of Indian whole wheat chapati or roti flatbread",
        "aliases": ["chapati", "roti", "misi_roti", "makki_di_roti_sarson_da_saag"],
        "benefits": [
            "Whole wheat provides dietary fiber for steady digestion.",
            "Contains plant protein, iron, and B vitamins.",
            "Provides sustained energy with a lower glycemic impact than refined flour.",
        ],
        "healthy_alternative": "Keep oil/ghee light or try multigrain/jowar roti with green sabzi.",
    },
    "ragi_mudde": {
        "name": "Ragi Mudde (Finger Millet Ball)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 180,
        "per_100g": {"calories": 115, "protein": 2.5, "carbs": 24.5, "fat": 0.5, "fiber": 3.6, "sugar": 0.4},
        "vitamins": "Vitamin B1, B3",
        "minerals": "Calcium, Iron, Potassium",
        "clip_prompt": "a photo of Karnataka ragi mudde dark brown finger millet ball",
        "aliases": ["ragi_mudde", "ragi_ball"],
        "benefits": [
            "Rich in calcium and dietary fiber from finger millet (ragi).",
            "Helps keep you full longer with slow-releasing carbohydrates.",
            "Low in fat and pairs well with sambar or saaru.",
        ],
        "healthy_alternative": "Pair ragi mudde with bassaru, sprouted lentil curry, or vegetable sambar.",
    },
    "biryani": {
        "name": "Biryani",
        "category": "Non-Vegetarian",
        "cuisine": "Indian",
        "default_grams": 250,
        "per_100g": {"calories": 165, "protein": 6.5, "carbs": 22.0, "fat": 5.5, "fiber": 1.4, "sugar": 1.1},
        "vitamins": "Vitamin B6, B12",
        "minerals": "Iron, Potassium, Zinc",
        "clip_prompt": "a photo of Indian spiced rice biryani with herbs on a plate",
        "aliases": ["biryani"],
        "benefits": [
            "Combines carbohydrates from rice with protein when prepared with chicken, egg, or paneer.",
            "Spices such as turmeric, ginger, and cumin add antioxidants.",
            "Serving with cucumber raita improves hydration and adds probiotics.",
        ],
        "healthy_alternative": "Moderate portion size, add extra raita or salad, and choose less oily preparation.",
    },
    "maggi": {
        "name": "Maggi (Instant Noodles)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 150,
        "per_100g": {"calories": 145, "protein": 3.4, "carbs": 21.5, "fat": 5.0, "fiber": 1.2, "sugar": 1.5},
        "vitamins": "Vitamin B1 (fortified)",
        "minerals": "Sodium, Iron",
        "clip_prompt": "a bowl of yellow Maggi instant noodles",
        "aliases": ["maggi", "noodle", "ramen", "spaghetti_bolognese", "spaghetti_carbonara"],
        "benefits": [
            "Provides quick carbohydrates for short-term energy.",
            "Adding peas, carrots, spinach, or an egg improves fiber and protein.",
            "Best consumed occasionally due to higher sodium content.",
        ],
        "healthy_alternative": "Add boiled vegetables and an egg/paneer, or choose whole-wheat/millet noodles.",
    },
    "sambar": {
        "name": "Sambar",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 150,
        "per_100g": {"calories": 65, "protein": 3.0, "carbs": 10.5, "fat": 1.3, "fiber": 2.6, "sugar": 1.8},
        "vitamins": "Vitamin A, Vitamin C, Folate",
        "minerals": "Iron, Potassium, Magnesium",
        "clip_prompt": "a bowl of South Indian sambar lentil vegetable stew",
        "aliases": ["sambar"],
        "benefits": [
            "Toor dal provides plant-based protein for tissue repair.",
            "Vegetables like drumstick, carrot, and pumpkin supply vitamins and fiber.",
            "Low in calories and complements rice, idli, or dosa well.",
        ],
        "healthy_alternative": "Add extra mixed vegetables and limit excess oil tempering.",
    },
    "poori": {
        "name": "Poori",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 90,
        "per_100g": {"calories": 325, "protein": 7.5, "carbs": 44.0, "fat": 13.0, "fiber": 4.0, "sugar": 1.0},
        "vitamins": "Vitamin B1, B3",
        "minerals": "Iron, Phosphorus",
        "clip_prompt": "a photo of puffed golden fried Indian poori bread",
        "aliases": ["poori", "puri", "bhatura"],
        "benefits": [
            "Provides quick energy from whole wheat and cooking oil.",
            "Blotting excess oil and pairing with chana or vegetable curry improves balance.",
        ],
        "healthy_alternative": "Choose phulka/chapati for everyday meals and keep poori for occasional treats.",
    },
    "paratha": {
        "name": "Paratha (Plain / Stuffed)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 110,
        "per_100g": {"calories": 275, "protein": 6.8, "carbs": 39.0, "fat": 10.2, "fiber": 4.8, "sugar": 1.4},
        "vitamins": "Vitamin B1, Vitamin E",
        "minerals": "Iron, Potassium",
        "clip_prompt": "a photo of flaky golden Indian paratha flatbread on a plate",
        "aliases": ["paratha", "aloo_paratha", "lachha_paratha"],
        "benefits": [
            "Whole wheat flour supplies dietary fiber and sustained energy.",
            "Stuffed vegetable or paneer parathas add micronutrients and protein.",
        ],
        "healthy_alternative": "Cook with minimal ghee/oil and serve with plain curd instead of butter.",
    },
    "upma": {
        "name": "Upma (Rava / Semolina)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 160,
        "per_100g": {"calories": 132, "protein": 3.5, "carbs": 21.5, "fat": 3.6, "fiber": 1.8, "sugar": 1.0},
        "vitamins": "Vitamin B1, B3",
        "minerals": "Iron, Magnesium",
        "clip_prompt": "a bowl of South Indian semolina rava upma with vegetables",
        "aliases": ["upma", "rava_upma"],
        "benefits": [
            "Light, warm breakfast option that provides steady energy.",
            "Adding carrots, peas, and beans increases fiber and vitamins.",
        ],
        "healthy_alternative": "Try oats upma or vegetable rava upma with roasted peanuts for extra protein.",
    },
    "pongal": {
        "name": "Ven Pongal (Khara Pongal)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 180,
        "per_100g": {"calories": 148, "protein": 4.3, "carbs": 22.0, "fat": 4.6, "fiber": 1.6, "sugar": 0.6},
        "vitamins": "Vitamin B1, Folate",
        "minerals": "Iron, Zinc, Magnesium",
        "clip_prompt": "a bowl of South Indian pongal rice and moong dal dish with pepper",
        "aliases": ["pongal", "ven_pongal", "khichdi"],
        "benefits": [
            "Rice and moong dal combine to offer easily digestible protein and energy.",
            "Black pepper, cumin, and ginger aid digestion.",
        ],
        "healthy_alternative": "Use less ghee and pair with sambar or vegetable chutney.",
    },
    "vada": {
        "name": "Medu Vada",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 80,
        "per_100g": {"calories": 265, "protein": 8.0, "carbs": 28.0, "fat": 13.5, "fiber": 3.2, "sugar": 0.8},
        "vitamins": "Folate, Vitamin B1",
        "minerals": "Iron, Potassium, Magnesium",
        "clip_prompt": "a photo of ring-shaped crispy South Indian medu vada",
        "aliases": ["vada", "medu_vada", "dahi_vada"],
        "benefits": [
            "Made from urad dal, providing plant protein and dietary fiber.",
            "Pair with sambar for added vegetables and micronutrients.",
        ],
        "healthy_alternative": "Enjoy 1 vada alongside 2 steamed idlis rather than eating multiple fried vadas.",
    },
    "chicken_curry": {
        "name": "Chicken Curry",
        "category": "Non-Vegetarian",
        "cuisine": "Indian",
        "default_grams": 200,
        "per_100g": {"calories": 145, "protein": 13.5, "carbs": 4.5, "fat": 8.0, "fiber": 0.9, "sugar": 1.5},
        "vitamins": "Vitamin B6, Vitamin B12, Niacin",
        "minerals": "Iron, Zinc, Phosphorus",
        "clip_prompt": "a bowl of Indian chicken curry with spiced gravy",
        "aliases": ["chicken_curry", "chicken_razala", "chicken_tikka_masala"],
        "benefits": [
            "High-quality lean protein supports muscle maintenance and satiety.",
            "Contains iron, zinc, and vitamin B12.",
            "Spices like garlic, ginger, and turmeric offer beneficial phytonutrients.",
        ],
        "healthy_alternative": "Use skinless chicken breast and tomato-onion gravy instead of heavy cream.",
    },
    "butter_chicken": {
        "name": "Butter Chicken",
        "category": "Non-Vegetarian",
        "cuisine": "Indian",
        "default_grams": 200,
        "per_100g": {"calories": 178, "protein": 12.0, "carbs": 6.0, "fat": 11.8, "fiber": 0.8, "sugar": 2.8},
        "vitamins": "Vitamin A, B12, B6",
        "minerals": "Iron, Phosphorus, Potassium",
        "clip_prompt": "a bowl of creamy orange Indian butter chicken curry",
        "aliases": ["butter_chicken"],
        "benefits": [
            "Rich source of animal protein and vitamin B12.",
            "Tomato-based gravy provides lycopene.",
            "Best paired with whole wheat chapati and a fresh salad to balance richness.",
        ],
        "healthy_alternative": "Try tandoori chicken or home-style chicken curry with less butter and cream.",
    },
    "dal": {
        "name": "Dal (Lentil Curry)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 150,
        "per_100g": {"calories": 105, "protein": 5.5, "carbs": 14.5, "fat": 2.8, "fiber": 3.8, "sugar": 1.0},
        "vitamins": "Folate, Vitamin B1, B6",
        "minerals": "Iron, Potassium, Magnesium",
        "clip_prompt": "a bowl of yellow Indian dal tadka or lentil curry",
        "aliases": ["dal_tadka", "dal_makhani", "dal", "kadhi_pakoda"],
        "benefits": [
            "Good source of plant protein and soluble dietary fiber.",
            "Helps stabilize blood sugar and keeps you full.",
            "Combining dal with rice or chapati creates a complete amino acid profile.",
        ],
        "healthy_alternative": "Prefer yellow dal tadka with minimal ghee over heavy cream-based dal makhani.",
    },
    "paneer_curry": {
        "name": "Paneer Curry (Palak / Masala)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 180,
        "per_100g": {"calories": 185, "protein": 8.5, "carbs": 6.5, "fat": 14.0, "fiber": 1.5, "sugar": 2.1},
        "vitamins": "Vitamin A, B12, Riboflavin",
        "minerals": "Calcium, Phosphorus, Iron",
        "clip_prompt": "a bowl of Indian paneer curry cubes in spinach or tomato gravy",
        "aliases": ["palak_paneer", "paneer_butter_masala", "kadai_paneer", "navrattan_korma"],
        "benefits": [
            "Provides vegetarian protein and bone-supporting calcium.",
            "Palak paneer also supplies iron, folate, and vitamin A.",
            "Pairs well with 1-2 chapatis and cucumber salad.",
        ],
        "healthy_alternative": "Choose palak paneer or grilled paneer tikka instead of creamy gravies.",
    },
    "poha": {
        "name": "Poha (Flattened Rice)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 150,
        "per_100g": {"calories": 130, "protein": 2.6, "carbs": 24.0, "fat": 2.6, "fiber": 1.7, "sugar": 1.2},
        "vitamins": "Vitamin B1, Vitamin C (with lemon)",
        "minerals": "Iron, Potassium",
        "clip_prompt": "a plate of Indian yellow poha flattened rice with peanuts and curry leaves",
        "aliases": ["poha"],
        "benefits": [
            "Light, easy-to-digest breakfast carbohydrate source.",
            "Adding peas, onions, and lemon juice boosts iron absorption and fiber.",
            "Peanuts contribute healthy unsaturated fats and protein.",
        ],
        "healthy_alternative": "Load poha with extra vegetables and sprouts, and limit fried sev toppings.",
    },
    "samosa": {
        "name": "Samosa",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 100,
        "per_100g": {"calories": 262, "protein": 4.5, "carbs": 31.0, "fat": 13.5, "fiber": 2.8, "sugar": 1.6},
        "vitamins": "Vitamin B6, Vitamin C",
        "minerals": "Potassium, Iron",
        "clip_prompt": "a photo of crispy golden triangular Indian samosa",
        "aliases": ["samosa", "kachori"],
        "benefits": [
            "Provides quick energy from potatoes and wheat pastry.",
            "Mint-coriander chutney adds fresh herbs and flavor.",
            "Deep-fried snack—best enjoyed in moderation.",
        ],
        "healthy_alternative": "Try baked samosa, roasted chana, or vegetable poha for a lighter snack.",
    },
    "naan": {
        "name": "Naan",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 90,
        "per_100g": {"calories": 290, "protein": 8.5, "carbs": 50.0, "fat": 6.0, "fiber": 2.2, "sugar": 3.0},
        "vitamins": "Vitamin B1, Niacin",
        "minerals": "Iron, Calcium",
        "clip_prompt": "a photo of baked Indian naan flatbread",
        "aliases": ["naan", "daal_puri"],
        "benefits": [
            "Provides fast energy from carbohydrates and moderate protein.",
            "Pairs with protein-rich curries or dal for a filling meal.",
        ],
        "healthy_alternative": "Swap butter naan for whole-wheat tandoori roti or chapati for more fiber and fewer calories.",
    },
    "aloo_gobi": {
        "name": "Aloo Gobi (Potato Cauliflower Sabzi)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 160,
        "per_100g": {"calories": 105, "protein": 2.4, "carbs": 14.0, "fat": 4.4, "fiber": 3.0, "sugar": 2.2},
        "vitamins": "Vitamin C, Vitamin K, B6",
        "minerals": "Potassium, Magnesium",
        "clip_prompt": "a bowl of Indian aloo gobi cauliflower and potato stir fry curry",
        "aliases": ["aloo_gobi", "aloo_matar", "dum_aloo", "bhindi_masala"],
        "benefits": [
            "Cauliflower provides vitamin C, vitamin K, and dietary fiber.",
            "Potatoes supply potassium and energy.",
            "Pairs nicely with chapati and dal.",
        ],
        "healthy_alternative": "Increase cauliflower ratio and cook with less oil.",
    },
    "chana_masala": {
        "name": "Chana Masala (Chickpea Curry)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 180,
        "per_100g": {"calories": 135, "protein": 6.2, "carbs": 19.0, "fat": 3.8, "fiber": 5.2, "sugar": 2.5},
        "vitamins": "Folate, Vitamin B6, C",
        "minerals": "Iron, Magnesium, Potassium",
        "clip_prompt": "a bowl of Indian chana masala chickpea curry",
        "aliases": ["chana_masala"],
        "benefits": [
            "Chickpeas are rich in plant protein and dietary fiber.",
            "Helps support steady energy and fullness.",
            "Contains iron, folate, and magnesium.",
        ],
        "healthy_alternative": "Pair with brown rice or 2 chapatis instead of fried bhatura.",
    },
    "gulab_jamun": {
        "name": "Gulab Jamun",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 80,
        "per_100g": {"calories": 325, "protein": 4.0, "carbs": 52.0, "fat": 11.5, "fiber": 0.4, "sugar": 38.0},
        "vitamins": "Vitamin A, B2",
        "minerals": "Calcium, Phosphorus",
        "clip_prompt": "a bowl of brown Indian gulab jamun sweet balls in syrup",
        "aliases": ["gulab_jamun", "rasgulla", "ras_malai", "jalebi", "gajar_ka_halwa"],
        "benefits": [
            "Provides quick sugar energy as an occasional dessert.",
            "Milk solids supply small amounts of calcium and protein.",
            "High in added sugar—best kept to a small portion.",
        ],
        "healthy_alternative": "Choose fresh fruit like banana or apple, or limit to 1 piece as a treat.",
    },
    "banana": {
        "name": "Banana",
        "category": "Vegetarian",
        "cuisine": "Common",
        "default_grams": 118,
        "per_100g": {"calories": 89, "protein": 1.1, "carbs": 22.8, "fat": 0.3, "fiber": 2.6, "sugar": 12.2},
        "vitamins": "Vitamin B6, Vitamin C",
        "minerals": "Potassium, Magnesium",
        "clip_prompt": "a photo of ripe yellow banana fruit",
        "aliases": ["banana"],
        "benefits": [
            "Rich in potassium for normal muscle and heart function.",
            "Provides quick natural energy before or after activity.",
            "Contains dietary fiber and vitamin B6.",
        ],
        "healthy_alternative": "Pair with a handful of nuts or plain yogurt for added protein.",
    },
    "apple": {
        "name": "Apple",
        "category": "Vegetarian",
        "cuisine": "Common",
        "default_grams": 180,
        "per_100g": {"calories": 52, "protein": 0.3, "carbs": 13.8, "fat": 0.2, "fiber": 2.4, "sugar": 10.4},
        "vitamins": "Vitamin C, Vitamin K",
        "minerals": "Potassium",
        "clip_prompt": "a photo of fresh red or green apple fruit",
        "aliases": ["apple", "apple_pie"],
        "benefits": [
            "Low in calories and rich in soluble pectin fiber for gut health.",
            "Contains vitamin C and natural antioxidants in the peel.",
            "Great hydrating snack between meals.",
        ],
        "healthy_alternative": "Eat whole with the skin rather than packaged apple juice for full fiber.",
    },
    "boiled_egg": {
        "name": "Boiled Egg",
        "category": "Non-Vegetarian",
        "cuisine": "Common",
        "default_grams": 100,
        "per_100g": {"calories": 155, "protein": 12.6, "carbs": 1.1, "fat": 10.6, "fiber": 0.0, "sugar": 1.1},
        "vitamins": "Vitamin B12, Vitamin D, A",
        "minerals": "Selenium, Iron, Phosphorus",
        "clip_prompt": "a photo of sliced or whole boiled chicken eggs",
        "aliases": ["boiled_egg", "deviled_eggs", "eggs_benedict"],
        "benefits": [
            "Complete high-quality protein supporting muscle growth and repair.",
            "Rich in choline, vitamin B12, and vitamin D.",
            "Helps keep hunger under control with very low carbohydrates.",
        ],
        "healthy_alternative": "Combine with whole-wheat toast and vegetables for a balanced breakfast.",
    },
    "omelette": {
        "name": "Omelette",
        "category": "Non-Vegetarian",
        "cuisine": "Common",
        "default_grams": 120,
        "per_100g": {"calories": 154, "protein": 10.6, "carbs": 1.6, "fat": 11.7, "fiber": 0.3, "sugar": 0.8},
        "vitamins": "Vitamin B12, Vitamin A, D",
        "minerals": "Iron, Selenium, Zinc",
        "clip_prompt": "a photo of cooked egg omelette on a plate",
        "aliases": ["omelette", "huevos_rancheros"],
        "benefits": [
            "High-protein meal option with essential amino acids.",
            "Adding spinach, onions, and tomatoes increases vitamins and fiber.",
        ],
        "healthy_alternative": "Cook in minimal oil and load with diced vegetables.",
    },
    "bread": {
        "name": "Bread (Slices / Toast)",
        "category": "Vegetarian",
        "cuisine": "Common",
        "default_grams": 60,
        "per_100g": {"calories": 265, "protein": 9.0, "carbs": 49.0, "fat": 3.2, "fiber": 2.7, "sugar": 5.0},
        "vitamins": "Vitamin B1, Niacin, Folate",
        "minerals": "Iron, Manganese",
        "clip_prompt": "a photo of sliced sandwich bread or toast",
        "aliases": ["bread", "garlic_bread", "french_toast", "grilled_cheese_sandwich", "club_sandwich"],
        "benefits": [
            "Convenient carbohydrate source for quick energy.",
            "Whole-wheat or multigrain bread adds fiber and B vitamins.",
            "Pairs well with eggs, peanut butter, or vegetable stuffing.",
        ],
        "healthy_alternative": "Choose 100% whole wheat or multigrain bread instead of white bread.",
    },
    "fried_rice": {
        "name": "Fried Rice",
        "category": "Vegetarian",
        "cuisine": "Common",
        "default_grams": 220,
        "per_100g": {"calories": 163, "protein": 4.2, "carbs": 24.5, "fat": 5.2, "fiber": 1.4, "sugar": 1.2},
        "vitamins": "Vitamin A, B6",
        "minerals": "Potassium, Iron",
        "clip_prompt": "a plate or bowl of vegetable or egg fried rice",
        "aliases": ["fried_rice", "paella", "bibimbap", "risotto"],
        "benefits": [
            "Provides carbohydrates and mixed vegetables in one dish.",
            "Adding egg, tofu, or chicken improves protein content.",
        ],
        "healthy_alternative": "Use more mixed vegetables, less oil/soy sauce, or choose steamed rice + dal.",
    },
    "pizza": {
        "name": "Pizza",
        "category": "Vegetarian",
        "cuisine": "Common",
        "default_grams": 180,
        "per_100g": {"calories": 266, "protein": 11.0, "carbs": 33.0, "fat": 10.0, "fiber": 2.3, "sugar": 3.6},
        "vitamins": "Vitamin A, B12",
        "minerals": "Calcium, Sodium",
        "clip_prompt": "a photo of cheese or vegetable pizza slices",
        "aliases": ["pizza"],
        "benefits": [
            "Provides energy, protein, and calcium from cheese.",
            "Vegetable toppings add fiber and lycopene from tomato sauce.",
            "Calorie-dense—best paired with a fresh side salad.",
        ],
        "healthy_alternative": "Opt for thin-crust veggie pizza and limit to 1-2 slices with a salad.",
    },
    "burger": {
        "name": "Burger",
        "category": "Non-Vegetarian",
        "cuisine": "Common",
        "default_grams": 180,
        "per_100g": {"calories": 255, "protein": 12.0, "carbs": 26.0, "fat": 11.5, "fiber": 1.5, "sugar": 4.2},
        "vitamins": "Vitamin B12, Niacin",
        "minerals": "Iron, Zinc, Sodium",
        "clip_prompt": "a photo of a burger sandwich with bun patty and lettuce",
        "aliases": ["hamburger", "burger"],
        "benefits": [
            "Contains carbohydrates from the bun and protein from the patty.",
            "Lettuce and tomato add a small amount of vitamins.",
        ],
        "healthy_alternative": "Choose a grilled patty without heavy mayo or extra cheese, and skip fries.",
    },
    "salad": {
        "name": "Fresh Vegetable Salad",
        "category": "Vegetarian",
        "cuisine": "Common",
        "default_grams": 150,
        "per_100g": {"calories": 45, "protein": 1.8, "carbs": 7.5, "fat": 0.9, "fiber": 2.8, "sugar": 3.5},
        "vitamins": "Vitamin A, Vitamin C, Vitamin K",
        "minerals": "Potassium, Folate",
        "clip_prompt": "a bowl of fresh green vegetable salad with cucumber and tomatoes",
        "aliases": ["caesar_salad", "greek_salad", "caprese_salad", "beet_salad", "seaweed_salad"],
        "benefits": [
            "Low in calories and rich in fiber, hydration, and micronutrients.",
            "Helps add volume and satiety to any meal.",
        ],
        "healthy_alternative": "Use lemon juice or light olive oil dressing instead of creamy dressings.",
    },
}


def get_food_by_key(food_key: str) -> Optional[Dict[str, Any]]:
    """Return a food dictionary by key, or None if not found."""
    if not food_key:
        return None
    return FOOD_DATABASE.get(food_key)


def get_sorted_foods() -> List[Dict[str, Any]]:
    """Return all foods sorted alphabetically."""
    items = []
    for key, info in FOOD_DATABASE.items():
        items.append({"key": key, **info})
    return sorted(items, key=lambda x: x["name"].lower())


def calculate_nutrition(
    food_key: str,
    portion: str = "medium",
    custom_grams: Optional[float] = None,
) -> Dict[str, Any]:
    """Compute approximate calories, macros, fiber, sugar, and micronutrients for a serving."""
    food = FOOD_DATABASE.get(food_key)
    if not food:
        return {
            "food_key": "",
            "food_name": "Unknown Food",
            "category": "Unknown",
            "cuisine": "Other",
            "portion": portion,
            "default_grams": 0,
            "serving_grams": 0,
            "calories": 0,
            "protein": 0.0,
            "carbs": 0.0,
            "fat": 0.0,
            "fiber": 0.0,
            "sugar": 0.0,
            "vitamins": "Not available",
            "minerals": "Not available",
            "benefits": ["Nutrition details are not available for this food yet."],
            "healthy_alternative": "Select a food from the catalog to see healthy suggestions.",
        }

    if custom_grams is not None and custom_grams > 0:
        serving_grams = round(float(custom_grams), 1)
        portion_used = "custom"
    else:
        normalized_portion = portion if portion in PORTION_MULTIPLIERS else "medium"
        multiplier = PORTION_MULTIPLIERS[normalized_portion]["multiplier"]
        serving_grams = round(food["default_grams"] * multiplier, 1)
        portion_used = normalized_portion

    factor = serving_grams / 100.0
    per_100g = food["per_100g"]

    return {
        "food_key": food_key,
        "food_name": food["name"],
        "category": food["category"],
        "cuisine": food["cuisine"],
        "portion": portion_used,
        "default_grams": food["default_grams"],
        "serving_grams": int(serving_grams) if serving_grams.is_integer() else serving_grams,
        "calories": round(per_100g["calories"] * factor),
        "protein": round(per_100g["protein"] * factor, 1),
        "carbs": round(per_100g["carbs"] * factor, 1),
        "fat": round(per_100g["fat"] * factor, 1),
        "fiber": round(per_100g["fiber"] * factor, 1),
        "sugar": round(per_100g["sugar"] * factor, 1),
        "vitamins": food["vitamins"],
        "minerals": food["minerals"],
        "benefits": food["benefits"],
        "healthy_alternative": food["healthy_alternative"],
    }


def map_classifier_label_to_food_key(raw_label: str) -> Optional[str]:
    """Map a pretrained classifier label (Food-101 / Indian-80) to a key in FOOD_DATABASE."""
    normalized = raw_label.strip().lower().replace(" ", "_")

    if normalized in FOOD_DATABASE:
        return normalized

    for key, info in FOOD_DATABASE.items():
        if normalized in info.get("aliases", []):
            return key

    if "biryani" in normalized:
        return "biryani"
    if "dosa" in normalized:
        return "dosa"
    if "idli" in normalized:
        return "idli"
    if "poori" in normalized or "puri" in normalized:
        return "poori"
    if "paratha" in normalized:
        return "paratha"
    if "upma" in normalized:
        return "upma"
    if "pongal" in normalized:
        return "pongal"
    if "vada" in normalized:
        return "vada"
    if "chapati" in normalized or "roti" in normalized:
        return "chapati"
    if "paneer" in normalized:
        return "paneer_curry"
    if "dal" in normalized or "daal" in normalized:
        return "dal"
    if "chicken" in normalized and "butter" in normalized:
        return "butter_chicken"
    if "chicken" in normalized and (
        "curry" in normalized or "masala" in normalized or "tikka" in normalized
    ):
        return "chicken_curry"
    if "noodle" in normalized or "ramen" in normalized or "spaghetti" in normalized:
        return "maggi"
    if "fried_rice" in normalized:
        return "fried_rice"
    if "rice" in normalized:
        return "steamed_rice"
    if "banana" in normalized:
        return "banana"
    if "apple" in normalized:
        return "apple"
    if "omelette" in normalized:
        return "omelette"
    if "egg" in normalized:
        return "boiled_egg"
    if "bread" in normalized or "sandwich" in normalized or "toast" in normalized:
        return "bread"
    if "salad" in normalized:
        return "salad"
    if "burger" in normalized:
        return "burger"
    if "pizza" in normalized:
        return "pizza"

    return None
