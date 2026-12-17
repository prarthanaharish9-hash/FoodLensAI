"""Centralized nutrition database and serving calculation helpers for FoodLens AI."""

from typing import Any, Dict, List, Optional


PORTION_MULTIPLIERS = {
    "small": {"label": "Small (0.75x)", "multiplier": 0.75},
    "medium": {"label": "Medium (1.0x - Default)", "multiplier": 1.0},
    "large": {"label": "Large (1.5x)", "multiplier": 1.5},
}


# All nutrition values are approximate values per 100g based on standard
# food composition references (IFCT / USDA averages).
FOOD_DATABASE: Dict[str, Dict[str, Any]] = {
    # ---------------- INDIAN STAPLES & TIFFIN ----------------
    "dosa": {
        "name": "Dosa (Plain / Masala)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 120,
        "per_100g": {"calories": 168, "protein": 3.9, "carbs": 29.0, "fat": 3.7, "fiber": 1.8, "sugar": 0.8},
        "vitamins": "Vitamin B1 (Thiamine), Folate (B9), Vitamin B3",
        "minerals": "Iron, Magnesium, Phosphorus",
        "clip_prompt": "a photo of Indian dosa crispy fermented crepe on a plate",
        "aliases": ["dosa", "masala_dosa", "plain_dosa"],
        "benefits": [
            "Fermented rice and urad dal batter makes nutrients easier to absorb.",
            "Provides quick meal energy from digestible carbohydrates.",
            "Pairing with sambar boosts vegetable fiber and plant protein.",
        ],
        "health_advantages": [
            "Natural fermentation supports friendly gut bacteria and light digestion.",
            "Lower saturated fat than deep-fried breakfast snacks when cooked with minimal oil.",
        ],
        "healthy_alternatives": [
            "Ragi dosa or oats dosa for extra calcium and dietary fiber.",
            "Plain dosa with extra vegetable sambar instead of heavy butter/potato masala.",
        ],
    },
    "idli": {
        "name": "Idli",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 120,
        "per_100g": {"calories": 128, "protein": 4.2, "carbs": 26.0, "fat": 0.6, "fiber": 1.5, "sugar": 0.5},
        "vitamins": "Vitamin B1, Vitamin B2 (Riboflavin), Folate",
        "minerals": "Iron, Phosphorus, Potassium",
        "clip_prompt": "a photo of white steamed South Indian idli rice cakes",
        "aliases": ["idli", "idly"],
        "benefits": [
            "Steamed preparation keeps fat content minimal and stomach-friendly.",
            "Rice and urad dal combine to supply complementary amino acids.",
        ],
        "health_advantages": [
            "Low-calorie, oil-free cooking supports weight-conscious breakfast planning.",
            "Fermentation helps break down starches for gentle digestion.",
        ],
        "healthy_alternatives": [
            "Ragi idli, millet idli, or oats idli for higher fiber and slower blood sugar rise.",
            "Serve with vegetable sambar rather than coconut-heavy oil tadka chutneys.",
        ],
    },
    "steamed_rice": {
        "name": "Steamed Rice",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 150,
        "per_100g": {"calories": 130, "protein": 2.7, "carbs": 28.2, "fat": 0.3, "fiber": 0.4, "sugar": 0.1},
        "vitamins": "Vitamin B3 (Niacin), Vitamin B6",
        "minerals": "Manganese, Selenium, Magnesium",
        "clip_prompt": "a bowl or plate of plain white steamed cooked rice",
        "aliases": ["rice", "steamed_rice", "white_rice"],
        "benefits": [
            "Clean, gluten-free source of fast-acting energy.",
            "Very low in fat and sodium.",
        ],
        "health_advantages": [
            "Gentle on digestion during recovery or upset stomach.",
            "Forms a complete protein meal when paired with dal or curries.",
        ],
        "healthy_alternatives": [
            "Brown rice, hand-pounded rice, or ragi mudde for higher fiber and micronutrients.",
            "Mix 50% rice with extra cooked vegetables or dal to balance the glycemic load.",
        ],
    },
    "chapati": {
        "name": "Chapati (Whole Wheat Roti)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 80,
        "per_100g": {"calories": 240, "protein": 8.0, "carbs": 46.0, "fat": 2.5, "fiber": 6.5, "sugar": 1.2},
        "vitamins": "Vitamin B1, Vitamin B3, Folate",
        "minerals": "Iron, Zinc, Magnesium",
        "clip_prompt": "a photo of Indian whole wheat chapati or roti flatbread",
        "aliases": ["chapati", "roti", "phulka", "misi_roti", "makki_di_roti_sarson_da_saag"],
        "benefits": [
            "Whole-wheat flour supplies dietary fiber and complex carbohydrates.",
            "Provides more protein and iron per serving than refined white bread.",
        ],
        "health_advantages": [
            "High whole-grain fiber supports regular digestion and steady energy release.",
            "Helps maintain fullness longer when paired with dal or vegetable sabzi.",
        ],
        "healthy_alternatives": [
            "Dry-roasted phulka without ghee or multigrain/jowar/bajra roti.",
            "Pair 2 chapatis with palak, dal, and cucumber salad.",
        ],
    },
    "poori": {
        "name": "Poori",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 90,
        "per_100g": {"calories": 325, "protein": 7.5, "carbs": 44.0, "fat": 13.0, "fiber": 4.0, "sugar": 1.0},
        "vitamins": "Vitamin B1, Vitamin B3, Vitamin E (from cooking oil)",
        "minerals": "Iron, Phosphorus, Magnesium",
        "clip_prompt": "a photo of puffed golden deep fried Indian poori bread",
        "aliases": ["poori", "puri", "bhatura"],
        "benefits": [
            "Whole-wheat poori delivers energy-dense carbohydrates and some plant protein.",
            "Pairs well with potato bhaji or protein-rich chana masala.",
        ],
        "health_advantages": [
            "Quick energy density useful for active days when consumed in small portions.",
            "Whole wheat retains natural wheat bran fiber compared to refined maida bhatura.",
        ],
        "healthy_alternatives": [
            "Whole-wheat phulka/chapati or lightly pan-roasted paratha for much less oil.",
            "Blot excess oil on tissue and pair with high-protein chana or dal.",
        ],
    },
    "paratha": {
        "name": "Paratha (Plain / Stuffed)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 110,
        "per_100g": {"calories": 275, "protein": 6.8, "carbs": 39.0, "fat": 10.2, "fiber": 4.8, "sugar": 1.4},
        "vitamins": "Vitamin B1, Vitamin E, Vitamin A (if stuffed with greens)",
        "minerals": "Iron, Potassium, Magnesium",
        "clip_prompt": "a photo of flaky golden pan fried Indian paratha flatbread",
        "aliases": ["paratha", "aloo_paratha", "lachha_paratha", "gobi_paratha"],
        "benefits": [
            "Whole wheat supplies sustained carbohydrates and fiber.",
            "Stuffings like paneer, methi, or cauliflower add extra vitamins and protein.",
        ],
        "health_advantages": [
            "More filling than refined snacks and pairs naturally with probiotic curd.",
            "Methi or palak stuffed parathas boost daily iron and leafy-green intake.",
        ],
        "healthy_alternatives": [
            "Paneer or methi roti cooked with a brush of oil instead of butter.",
            "Serve with plain low-fat curd/raita instead of extra butter dollops.",
        ],
    },
    "ragi_mudde": {
        "name": "Ragi Mudde (Finger Millet Ball)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 180,
        "per_100g": {"calories": 115, "protein": 2.5, "carbs": 24.5, "fat": 0.5, "fiber": 3.6, "sugar": 0.4},
        "vitamins": "Vitamin B1, Vitamin B3, Vitamin B6",
        "minerals": "Calcium, Iron, Potassium",
        "clip_prompt": "a photo of Karnataka ragi mudde dark brown finger millet ball",
        "aliases": ["ragi_mudde", "ragi_ball"],
        "benefits": [
            "Finger millet (ragi) is one of the richest plant sources of calcium.",
            "Naturally very low in fat and oil-free.",
        ],
        "health_advantages": [
            "Slow-digesting millet fiber supports steady energy and satiety.",
            "Calcium and iron content helps support bone and blood health.",
        ],
        "healthy_alternatives": [
            "Pair ragi mudde with sprouted bean bassaru, soppu saaru, or vegetable sambar.",
            "Combine with buttermilk for a cooling, nutrient-dense traditional meal.",
        ],
    },
    "biryani": {
        "name": "Biryani",
        "category": "Non-Vegetarian",
        "cuisine": "Indian",
        "default_grams": 250,
        "per_100g": {"calories": 165, "protein": 6.5, "carbs": 22.0, "fat": 5.5, "fiber": 1.4, "sugar": 1.1},
        "vitamins": "Vitamin B6, Vitamin B12 (in meat/egg biryani), Niacin",
        "minerals": "Iron, Potassium, Zinc",
        "clip_prompt": "a photo of Indian layered spiced saffron biryani rice with meat or egg",
        "aliases": ["biryani"],
        "benefits": [
            "Combines rice energy with protein from chicken, mutton, egg, or paneer.",
            "Whole spices like turmeric, cloves, ginger, and saffron provide antioxidants.",
        ],
        "health_advantages": [
            "Balanced single-pot meal when portioned properly and served with raita.",
            "Herbs like mint and coriander support digestion.",
        ],
        "healthy_alternatives": [
            "Light vegetable pulao or grilled chicken with brown rice and cucumber raita.",
            "Keep biryani portion moderate and fill half the plate with raita and salad.",
        ],
    },
    "pulao": {
        "name": "Vegetable Pulao",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 220,
        "per_100g": {"calories": 140, "protein": 3.3, "carbs": 24.5, "fat": 3.2, "fiber": 2.0, "sugar": 1.4},
        "vitamins": "Vitamin A (from carrots/peas), Vitamin B6, Folate",
        "minerals": "Potassium, Iron, Manganese",
        "clip_prompt": "a plate of Indian vegetable pulao rice cooked with green peas and carrots",
        "aliases": ["pulao", "veg_pulao", "pilaf"],
        "benefits": [
            "Lighter and less oily than restaurant biryani while delivering mixed vegetables.",
            "Green peas and carrots contribute fiber, beta-carotene, and plant protein.",
        ],
        "health_advantages": [
            "Mild aromatic spices and steamed vegetables make it easy to digest.",
            "Lower fat content per serving than rich layered biryanis.",
        ],
        "healthy_alternatives": [
            "Quinoa or brown-rice vegetable pulao with roasted paneer cubes or soya chunks.",
            "Serve alongside boondi/cucumber raita or plain dal for extra protein.",
        ],
    },
    "sambar": {
        "name": "Sambar",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 150,
        "per_100g": {"calories": 65, "protein": 3.0, "carbs": 10.5, "fat": 1.3, "fiber": 2.6, "sugar": 1.8},
        "vitamins": "Vitamin A, Vitamin C, Folate",
        "minerals": "Iron, Potassium, Magnesium",
        "clip_prompt": "a bowl of thick South Indian yellow sambar lentil vegetable stew",
        "aliases": ["sambar"],
        "benefits": [
            "Toor dal supplies plant protein while drumstick, carrot, and okra add fiber.",
            "Very low in calories and rich in vegetable micronutrients.",
        ],
        "health_advantages": [
            "Tamarind, turmeric, and fenugreek provide natural anti-inflammatory compounds.",
            "High water and fiber content adds meal volume without excess calories.",
        ],
        "healthy_alternatives": [
            "Make extra-vegetable sambar with minimal oil tadka.",
            "Pair with idli, ragi mudde, or measured steamed rice.",
        ],
    },
    "rasam": {
        "name": "Rasam",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 150,
        "per_100g": {"calories": 32, "protein": 0.9, "carbs": 5.2, "fat": 0.8, "fiber": 0.9, "sugar": 1.4},
        "vitamins": "Vitamin C, Vitamin A (from tomatoes)",
        "minerals": "Potassium, Iron, Magnesium",
        "clip_prompt": "a bowl of thin reddish brown South Indian tomato pepper rasam soup",
        "aliases": ["rasam", "tomato_rasam", "pepper_rasam"],
        "benefits": [
            "Very light, hydrating spiced broth made with tomatoes, tamarind, garlic, and pepper.",
            "Adds flavor to meals with minimal calories.",
        ],
        "health_advantages": [
            "Black pepper, cumin, and garlic help stimulate digestive comfort.",
            "Tomatoes provide lycopene and vitamin C.",
        ],
        "healthy_alternatives": [
            "Drink warm pepper-garlic rasam as a light soup starter before meals.",
            "Pair with dal or vegetable stir-fry so your meal also includes protein.",
        ],
    },
    "upma": {
        "name": "Upma (Rava / Semolina)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 160,
        "per_100g": {"calories": 132, "protein": 3.5, "carbs": 21.5, "fat": 3.6, "fiber": 1.8, "sugar": 1.0},
        "vitamins": "Vitamin B1, Vitamin B3, Vitamin C (with vegetables)",
        "minerals": "Iron, Magnesium, Potassium",
        "clip_prompt": "a bowl of South Indian semolina rava upma with mustard seeds and vegetables",
        "aliases": ["upma", "rava_upma"],
        "benefits": [
            "Warm, quickly cooked breakfast dish supplying morning energy.",
            "Adding carrots, peas, beans, and curry leaves increases vitamins and fiber.",
        ],
        "health_advantages": [
            "Moderate calorie count compared to fried breakfast items.",
            "Vegetable-rich upma supports steady morning energy without heaviness.",
        ],
        "healthy_alternatives": [
            "Oats upma, broken-wheat (dalia) upma, or millet upma for extra fiber.",
            "Top with roasted peanuts or pair with a boiled egg for extra protein.",
        ],
    },
    "pongal": {
        "name": "Ven Pongal (Khara Pongal)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 180,
        "per_100g": {"calories": 148, "protein": 4.3, "carbs": 22.0, "fat": 4.6, "fiber": 1.6, "sugar": 0.6},
        "vitamins": "Vitamin B1, Folate, Vitamin A (if ghee used)",
        "minerals": "Iron, Zinc, Magnesium",
        "clip_prompt": "a bowl of South Indian pongal rice and moong dal dish with pepper",
        "aliases": ["pongal", "ven_pongal"],
        "benefits": [
            "Rice and split moong dal provide easily digestible carbohydrates and protein.",
            "Whole black pepper, cumin, and ginger warm and soothe digestion.",
        ],
        "health_advantages": [
            "Moong dal makes protein gentle on the stomach.",
            "Provides comforting, sustained breakfast energy.",
        ],
        "healthy_alternatives": [
            "Millet pongal or oats pongal cooked with lighter ghee.",
            "Pair with vegetable sambar (gotsu) instead of fried vada.",
        ],
    },
    "vada": {
        "name": "Medu Vada",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 80,
        "per_100g": {"calories": 265, "protein": 8.0, "carbs": 28.0, "fat": 13.5, "fiber": 3.2, "sugar": 0.8},
        "vitamins": "Folate (B9), Vitamin B1, Vitamin B6",
        "minerals": "Iron, Potassium, Magnesium",
        "clip_prompt": "a photo of ring shaped crispy fried South Indian medu vada",
        "aliases": ["vada", "medu_vada", "dahi_vada"],
        "benefits": [
            "Prepared from black gram (urad dal), supplying plant protein and iron.",
            "Contains dietary fiber and B-vitamins from lentils.",
        ],
        "health_advantages": [
            "Higher protein than flour-based fried snacks.",
            "Pairing with sambar adds hydration and vegetable micronutrients.",
        ],
        "healthy_alternatives": [
            "Air-fried/appe-pan medu vada or steamed idli with sambar.",
            "Limit to 1 piece as a side alongside steamed idli.",
        ],
    },
    "khichdi": {
        "name": "Dal Khichdi",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 200,
        "per_100g": {"calories": 120, "protein": 4.4, "carbs": 20.0, "fat": 2.4, "fiber": 2.3, "sugar": 0.7},
        "vitamins": "Folate, Vitamin B1, Vitamin B6",
        "minerals": "Iron, Potassium, Magnesium",
        "clip_prompt": "a bowl of soft yellow Indian dal khichdi rice and lentil porridge",
        "aliases": ["khichdi", "moong_dal_khichdi"],
        "benefits": [
            "Classic one-pot blend of rice and lentils giving balanced amino acids.",
            "Low in spice and very gentle on the digestive system.",
        ],
        "health_advantages": [
            "Ideal comfort food for gut recovery and light dinners.",
            "Easy to enrich with spinach, carrots, and peas.",
        ],
        "healthy_alternatives": [
            "Dalia (broken wheat) or millet vegetable khichdi for higher fiber.",
            "Serve with plain curd and roasted papad instead of fried snacks.",
        ],
    },
    "curd_rice": {
        "name": "Curd Rice (Thayir Sadam)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 180,
        "per_100g": {"calories": 115, "protein": 3.2, "carbs": 19.5, "fat": 2.5, "fiber": 0.4, "sugar": 2.2},
        "vitamins": "Vitamin B12, Vitamin B2 (Riboflavin)",
        "minerals": "Calcium, Phosphorus, Potassium",
        "clip_prompt": "a bowl of creamy white South Indian curd rice yogurt rice with curry leaves",
        "aliases": ["curd_rice", "yogurt_rice"],
        "benefits": [
            "Combines cooked rice with probiotic-rich yogurt/curd.",
            "Supplies calcium and cooling hydration in warm weather.",
        ],
        "health_advantages": [
            "Live yogurt cultures support healthy gut flora and digestion.",
            "Soothing for acidity and light midday meals.",
        ],
        "healthy_alternatives": [
            "Add grated carrot, cucumber, and pomegranate seeds for extra fiber and antioxidants.",
            "Use low-fat homemade curd and minimal oil tempering.",
        ],
    },
    "poha": {
        "name": "Poha (Flattened Rice)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 150,
        "per_100g": {"calories": 130, "protein": 2.6, "carbs": 24.0, "fat": 2.6, "fiber": 1.7, "sugar": 1.2},
        "vitamins": "Vitamin B1, Vitamin C (with fresh lemon)",
        "minerals": "Iron, Potassium",
        "clip_prompt": "a plate of Indian yellow poha flattened rice with peanuts and curry leaves",
        "aliases": ["poha"],
        "benefits": [
            "Light, low-fat flattened rice breakfast that digests smoothly.",
            "Lemon juice enhances absorption of iron from flattened rice.",
        ],
        "health_advantages": [
            "Low calorie density helps keep morning intake balanced.",
            "Peanuts and green peas add healthy fats and protein.",
        ],
        "healthy_alternatives": [
            "Red-rice poha or oats poha loaded with peas, carrots, and sprouts.",
            "Skip excess fried sev toppings.",
        ],
    },
    "naan": {
        "name": "Naan",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 90,
        "per_100g": {"calories": 290, "protein": 8.5, "carbs": 50.0, "fat": 6.0, "fiber": 2.2, "sugar": 3.0},
        "vitamins": "Vitamin B1, Niacin",
        "minerals": "Iron, Calcium",
        "clip_prompt": "a photo of tandoor baked Indian naan flatbread",
        "aliases": ["naan", "daal_puri"],
        "benefits": [
            "Soft leavened flatbread offering quick carbohydrate energy.",
            "Pairs well with protein-rich curries or dal.",
        ],
        "health_advantages": [
            "Plain tandoori naan has less saturated fat than butter/garlic naan.",
        ],
        "healthy_alternatives": [
            "Whole-wheat tandoori roti or chapati for triple the fiber and fewer calories.",
            "Share 1 naan and add a fresh salad to balance refined flour.",
        ],
    },
    # ---------------- INDIAN CURRIES & PROTEIN ----------------
    "dal": {
        "name": "Dal (Lentil Curry)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 150,
        "per_100g": {"calories": 105, "protein": 5.5, "carbs": 14.5, "fat": 2.8, "fiber": 3.8, "sugar": 1.0},
        "vitamins": "Folate (B9), Vitamin B1, Vitamin B6",
        "minerals": "Iron, Potassium, Magnesium",
        "clip_prompt": "a bowl of yellow Indian dal tadka or lentil curry",
        "aliases": ["dal_tadka", "dal_makhani", "dal", "kadhi_pakoda"],
        "benefits": [
            "Rich vegetarian source of plant protein and soluble fiber.",
            "Provides folate and iron for daily energy metabolism.",
        ],
        "health_advantages": [
            "Soluble lentil fiber helps support heart health and steady blood sugar.",
            "Creates a complete protein when paired with rice or whole-wheat chapati.",
        ],
        "healthy_alternatives": [
            "Yellow moong or toor dal tadka with light oil instead of creamy dal makhani.",
            "Add spinach (palak dal) for extra iron and vitamin A.",
        ],
    },
    "chicken_curry": {
        "name": "Chicken Curry",
        "category": "Non-Vegetarian",
        "cuisine": "Indian",
        "default_grams": 200,
        "per_100g": {"calories": 145, "protein": 13.5, "carbs": 4.5, "fat": 8.0, "fiber": 0.9, "sugar": 1.5},
        "vitamins": "Vitamin B6, Vitamin B12, Niacin (B3)",
        "minerals": "Iron, Zinc, Phosphorus",
        "clip_prompt": "a bowl of Indian chicken curry with spiced tomato onion gravy",
        "aliases": ["chicken_curry", "chicken_razala", "chicken_tikka_masala"],
        "benefits": [
            "High-protein dish supporting muscle maintenance and satiety.",
            "Garlic, ginger, onion, and turmeric provide beneficial phytonutrients.",
        ],
        "health_advantages": [
            "Rich in bioavailable vitamin B12 and zinc for immune and nerve health.",
            "Low in carbohydrates, making it easy to pair with measured rice or chapati.",
        ],
        "healthy_alternatives": [
            "Skinless chicken breast curry cooked in tomato-onion base with minimal oil.",
            "Grilled chicken tikka with mint chutney and kachumber salad.",
        ],
    },
    "butter_chicken": {
        "name": "Butter Chicken",
        "category": "Non-Vegetarian",
        "cuisine": "Indian",
        "default_grams": 200,
        "per_100g": {"calories": 178, "protein": 12.0, "carbs": 6.0, "fat": 11.8, "fiber": 0.8, "sugar": 2.8},
        "vitamins": "Vitamin A, Vitamin B12, Vitamin B6",
        "minerals": "Iron, Phosphorus, Potassium",
        "clip_prompt": "a bowl of creamy orange Indian butter chicken curry",
        "aliases": ["butter_chicken"],
        "benefits": [
            "Supplies high animal protein and tomato-derived lycopene.",
            "Very satisfying when paired with whole-wheat roti.",
        ],
        "health_advantages": [
            "Strong protein and vitamin B12 source for muscle recovery.",
        ],
        "healthy_alternatives": [
            "Home-style chicken curry without heavy cream/butter, or tandoori chicken.",
            "Pair with phulka/chapati instead of butter naan.",
        ],
    },
    "paneer_curry": {
        "name": "Paneer Curry (Palak / Masala)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 180,
        "per_100g": {"calories": 185, "protein": 8.5, "carbs": 6.5, "fat": 14.0, "fiber": 1.5, "sugar": 2.1},
        "vitamins": "Vitamin A, Vitamin B12, Riboflavin (B2)",
        "minerals": "Calcium, Phosphorus, Iron",
        "clip_prompt": "a bowl of Indian paneer cheese cubes curry in spinach or tomato gravy",
        "aliases": ["palak_paneer", "paneer_butter_masala", "kadai_paneer", "navrattan_korma", "paneer"],
        "benefits": [
            "Provides slow-digesting dairy protein and bone-building calcium.",
            "Spinach-based palak paneer adds iron, folate, and vitamin K.",
        ],
        "health_advantages": [
            "Supports vegetarian protein and calcium needs in one dish.",
            "Keeps hunger satisfied longer due to protein and healthy dairy fat.",
        ],
        "healthy_alternatives": [
            "Palak paneer or grilled paneer tikka instead of cream-heavy paneer makhani.",
            "Use tofu or low-fat paneer for lower saturated fat.",
        ],
    },
    "chana_masala": {
        "name": "Chana Masala (Chickpea Curry)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 180,
        "per_100g": {"calories": 135, "protein": 6.2, "carbs": 19.0, "fat": 3.8, "fiber": 5.2, "sugar": 2.5},
        "vitamins": "Folate (B9), Vitamin B6, Vitamin C",
        "minerals": "Iron, Magnesium, Potassium",
        "clip_prompt": "a bowl of Indian chana masala spiced chickpea curry",
        "aliases": ["chana_masala", "chole"],
        "benefits": [
            "Chickpeas provide hearty plant protein and high dietary fiber.",
            "Rich in folate and iron.",
        ],
        "health_advantages": [
            "High fiber helps regulate digestion and steady blood sugar.",
            "Promotes lasting fullness with moderate calories.",
        ],
        "healthy_alternatives": [
            "Pair chana masala with 2 whole-wheat chapatis or brown rice instead of fried bhatura.",
            "Serve with chopped onion, tomato, and lemon juice.",
        ],
    },
    "rajma": {
        "name": "Rajma (Kidney Bean Curry)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 180,
        "per_100g": {"calories": 128, "protein": 6.4, "carbs": 18.5, "fat": 3.1, "fiber": 5.6, "sugar": 1.8},
        "vitamins": "Folate, Vitamin B1, Vitamin K",
        "minerals": "Iron, Potassium, Magnesium",
        "clip_prompt": "a bowl of thick red Indian rajma kidney bean curry",
        "aliases": ["rajma", "rajma_chawal"],
        "benefits": [
            "Excellent vegetarian source of plant protein and soluble/insoluble fiber.",
            "Tomato-onion gravy adds antioxidants.",
        ],
        "health_advantages": [
            "Supports digestive regularity and sustained energy.",
            "Combined with rice, forms a complete vegetarian amino-acid profile.",
        ],
        "healthy_alternatives": [
            "Cook with light oil and pair with measured steamed rice or brown rice + salad.",
        ],
    },
    "aloo_gobi": {
        "name": "Aloo Gobi (Potato Cauliflower Sabzi)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 160,
        "per_100g": {"calories": 105, "protein": 2.4, "carbs": 14.0, "fat": 4.4, "fiber": 3.0, "sugar": 2.2},
        "vitamins": "Vitamin C, Vitamin K, Vitamin B6",
        "minerals": "Potassium, Magnesium",
        "clip_prompt": "a bowl of Indian aloo gobi cauliflower and potato stir fry sabzi",
        "aliases": ["aloo_gobi", "aloo_matar", "dum_aloo", "bhindi_masala"],
        "benefits": [
            "Cauliflower supplies vitamin C, vitamin K, and cruciferous antioxidants.",
            "Potatoes contribute potassium and energy.",
        ],
        "health_advantages": [
            "Low-to-moderate calorie vegetable side dish that adds fiber to chapati meals.",
        ],
        "healthy_alternatives": [
            "Use more cauliflower florets and less potato, cooked with light oil.",
            "Pair with dal and 2 chapatis for added protein.",
        ],
    },
    "fish_curry": {
        "name": "Fish Curry",
        "category": "Non-Vegetarian",
        "cuisine": "Indian",
        "default_grams": 200,
        "per_100g": {"calories": 135, "protein": 14.0, "carbs": 3.5, "fat": 7.0, "fiber": 0.6, "sugar": 1.2},
        "vitamins": "Vitamin D, Vitamin B12, Niacin",
        "minerals": "Iodine, Selenium, Phosphorus",
        "clip_prompt": "a bowl of Indian coastal fish curry in spicy red or yellow gravy",
        "aliases": ["fish_curry", "maach_jhol"],
        "benefits": [
            "Lean, easily digestible high-quality animal protein.",
            "Provides natural omega-3 fatty acids and vitamin D.",
        ],
        "health_advantages": [
            "Omega-3 fats support heart and brain wellness.",
            "Rich in selenium and vitamin B12 with low carbohydrates.",
        ],
        "healthy_alternatives": [
            "Grilled or steamed fish tikka, or tamarind-based fish curry with light coconut milk.",
        ],
    },
    "egg_curry": {
        "name": "Egg Curry",
        "category": "Non-Vegetarian",
        "cuisine": "Indian",
        "default_grams": 200,
        "per_100g": {"calories": 142, "protein": 9.2, "carbs": 5.5, "fat": 9.3, "fiber": 1.0, "sugar": 2.0},
        "vitamins": "Vitamin B12, Vitamin D, Vitamin A",
        "minerals": "Iron, Selenium, Phosphorus",
        "clip_prompt": "a bowl of Indian boiled egg curry in spiced tomato onion gravy",
        "aliases": ["egg_curry"],
        "benefits": [
            "Combines complete egg protein with spiced tomato-onion micronutrients.",
            "Budget-friendly, nutrient-dense protein curry.",
        ],
        "health_advantages": [
            "Supplies choline and vitamin B12 for energy and cellular health.",
        ],
        "healthy_alternatives": [
            "Cook gravy with less oil and pair with 2 whole-wheat chapatis and salad.",
        ],
    },
    # ---------------- FRUITS (13 COMMON FRUITS) ----------------
    "apple": {
        "name": "Apple",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 180,
        "per_100g": {"calories": 52, "protein": 0.3, "carbs": 13.8, "fat": 0.2, "fiber": 2.4, "sugar": 10.4},
        "vitamins": "Vitamin C, Vitamin K, Vitamin B6",
        "minerals": "Potassium, Copper",
        "clip_prompt": "a photo of fresh whole or sliced red or green apple fruit",
        "aliases": ["apple", "apple_pie"],
        "benefits": [
            "Low-calorie fruit packed with soluble pectin fiber and hydration.",
            "Polyphenol antioxidants are concentrated especially in the apple peel.",
        ],
        "health_advantages": [
            "Pectin fiber supports healthy gut bacteria and digestive regularity.",
            "Supports heart-friendly snacking without added fat or sodium.",
        ],
        "healthy_alternatives": [
            "Eat whole apple with skin instead of sweetened bottled apple juice.",
            "Pair apple slices with 1 spoon of unsweetened peanut butter for protein.",
        ],
    },
    "banana": {
        "name": "Banana",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 118,
        "per_100g": {"calories": 89, "protein": 1.1, "carbs": 22.8, "fat": 0.3, "fiber": 2.6, "sugar": 12.2},
        "vitamins": "Vitamin B6, Vitamin C, Folate",
        "minerals": "Potassium, Magnesium, Manganese",
        "clip_prompt": "a photo of fresh ripe yellow banana fruit",
        "aliases": ["banana"],
        "benefits": [
            "Excellent source of potassium and natural fast-releasing energy.",
            "Convenient pre- or post-workout whole fruit.",
        ],
        "health_advantages": [
            "Potassium supports normal muscle contraction and blood pressure balance.",
            "Dietary fiber promotes comfortable digestion.",
        ],
        "healthy_alternatives": [
            "Pair banana with soaked almonds or plain curd for slower energy release.",
            "Choose whole banana over deep-fried banana chips.",
        ],
    },
    "orange": {
        "name": "Orange",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 140,
        "per_100g": {"calories": 47, "protein": 0.9, "carbs": 11.8, "fat": 0.1, "fiber": 2.4, "sugar": 9.4},
        "vitamins": "Vitamin C (high), Folate (B9), Vitamin B1",
        "minerals": "Potassium, Calcium",
        "clip_prompt": "a photo of fresh bright orange citrus fruit whole or peeled slices",
        "aliases": ["orange", "citrus"],
        "benefits": [
            "High in vitamin C, supporting immunity and collagen formation.",
            "Refreshing, low-calorie citrus snack with natural fiber.",
        ],
        "health_advantages": [
            "Vitamin C boosts iron absorption when eaten alongside plant meals.",
            "Flavonoids and potassium support cardiovascular wellness.",
        ],
        "healthy_alternatives": [
            "Eat fresh orange segments with pulp rather than strained packaged juice.",
        ],
    },
    "mango": {
        "name": "Mango",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 165,
        "per_100g": {"calories": 60, "protein": 0.8, "carbs": 15.0, "fat": 0.4, "fiber": 1.6, "sugar": 13.7},
        "vitamins": "Vitamin C, Vitamin A (Beta-carotene), Folate",
        "minerals": "Potassium, Copper, Magnesium",
        "clip_prompt": "a photo of fresh ripe yellow mango fruit whole or diced cubes",
        "aliases": ["mango"],
        "benefits": [
            "Rich in beta-carotene (vitamin A precursor) and vitamin C.",
            "Naturally sweet tropical fruit with digestive enzymes.",
        ],
        "health_advantages": [
            "Vitamin A and C support healthy skin, vision, and immune function.",
            "Provides natural antioxidants such as mangiferin.",
        ],
        "healthy_alternatives": [
            "Enjoy fresh sliced mango in measured portions instead of sugary mango milkshake or aamras with added sugar.",
        ],
    },
    "grapes": {
        "name": "Grapes",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 150,
        "per_100g": {"calories": 69, "protein": 0.7, "carbs": 18.1, "fat": 0.2, "fiber": 0.9, "sugar": 15.5},
        "vitamins": "Vitamin K, Vitamin C, Vitamin B6",
        "minerals": "Potassium, Copper",
        "clip_prompt": "a photo of fresh bunch of green or purple grapes fruit",
        "aliases": ["grapes", "grape"],
        "benefits": [
            "Hydrating bite-sized fruit rich in natural polyphenols and resveratrol.",
            "Provides quick carbohydrate energy.",
        ],
        "health_advantages": [
            "Dark red/black grapes contain anthocyanins supporting heart wellness.",
            "Vitamin K contributes to normal bone and blood health.",
        ],
        "healthy_alternatives": [
            "Pair a small bowl of grapes with walnuts or swap occasionally for lower-sugar berries or guava.",
        ],
    },
    "watermelon": {
        "name": "Watermelon",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 200,
        "per_100g": {"calories": 30, "protein": 0.6, "carbs": 7.6, "fat": 0.2, "fiber": 0.4, "sugar": 6.2},
        "vitamins": "Vitamin C, Vitamin A, Vitamin B5",
        "minerals": "Potassium, Magnesium",
        "clip_prompt": "a photo of fresh red juicy watermelon slices with green rind",
        "aliases": ["watermelon"],
        "benefits": [
            "Over 90% water, making it one of the most hydrating, lowest-calorie fruits.",
            "Rich in lycopene, the red plant antioxidant.",
        ],
        "health_advantages": [
            "Supports hydration and electrolyte balance during hot weather.",
            "Contains L-citrulline, which helps support post-exercise comfort.",
        ],
        "healthy_alternatives": [
            "Eat fresh chilled watermelon cubes instead of sugar-sweetened summer sherbets.",
        ],
    },
    "papaya": {
        "name": "Papaya",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 150,
        "per_100g": {"calories": 43, "protein": 0.5, "carbs": 10.8, "fat": 0.3, "fiber": 1.7, "sugar": 7.8},
        "vitamins": "Vitamin C (very high), Vitamin A, Folate",
        "minerals": "Potassium, Magnesium",
        "clip_prompt": "a photo of fresh orange papaya fruit cut open with black seeds or cubes",
        "aliases": ["papaya"],
        "benefits": [
            "Low-calorie tropical fruit rich in vitamin C and carotenoids.",
            "Contains the natural enzyme papain.",
        ],
        "health_advantages": [
            "Papain enzyme and fiber gently support protein digestion and bowel regularity.",
            "Supports skin and immune health with low sugar density.",
        ],
        "healthy_alternatives": [
            "Enjoy fresh papaya cubes with a squeeze of lime for breakfast.",
        ],
    },
    "pineapple": {
        "name": "Pineapple",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 165,
        "per_100g": {"calories": 50, "protein": 0.5, "carbs": 13.1, "fat": 0.1, "fiber": 1.4, "sugar": 9.9},
        "vitamins": "Vitamin C (high), Vitamin B6, Thiamine",
        "minerals": "Manganese, Copper, Potassium",
        "clip_prompt": "a photo of fresh yellow pineapple fruit slices or chunks",
        "aliases": ["pineapple"],
        "benefits": [
            "Rich in vitamin C and manganese for energy metabolism.",
            "Contains bromelain, a natural digestive enzyme.",
        ],
        "health_advantages": [
            "Bromelain and fiber assist digestion after heavy meals.",
            "Supports collagen production and antioxidant protection.",
        ],
        "healthy_alternatives": [
            "Choose fresh pineapple rings instead of canned pineapple packed in heavy syrup.",
        ],
    },
    "guava": {
        "name": "Guava",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 110,
        "per_100g": {"calories": 68, "protein": 2.6, "carbs": 14.3, "fat": 1.0, "fiber": 5.4, "sugar": 8.9},
        "vitamins": "Vitamin C (extremely high), Vitamin A, Folate",
        "minerals": "Potassium, Magnesium, Phosphorus",
        "clip_prompt": "a photo of fresh green or pink Indian guava fruit whole or sliced",
        "aliases": ["guava"],
        "benefits": [
            "One of the highest vitamin C and dietary fiber fruits available.",
            "Contains noticeably more protein than most common fruits.",
        ],
        "health_advantages": [
            "High fiber helps promote satiety and gentle blood-sugar balance.",
            "Boosts daily vitamin C intake for immune defense.",
        ],
        "healthy_alternatives": [
            "Eat fresh guava with a pinch of black salt instead of packaged fruit drinks.",
        ],
    },
    "pomegranate": {
        "name": "Pomegranate",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 150,
        "per_100g": {"calories": 83, "protein": 1.7, "carbs": 18.7, "fat": 1.2, "fiber": 4.0, "sugar": 13.7},
        "vitamins": "Vitamin C, Vitamin K, Folate",
        "minerals": "Potassium, Copper, Iron",
        "clip_prompt": "a photo of fresh red pomegranate fruit with ruby seeds arils",
        "aliases": ["pomegranate"],
        "benefits": [
            "Crunchy ruby arils provide high fiber and punicalagin antioxidants.",
            "Adds vibrant color, folate, and potassium to salads or curd rice.",
        ],
        "health_advantages": [
            "Potent polyphenols support vascular health and reduce oxidative stress.",
            "Whole seeds deliver much more fiber than strained juice.",
        ],
        "healthy_alternatives": [
            "Eat whole pomegranate arils on salad or oats rather than bottled sweetened juice.",
        ],
    },
    "strawberry": {
        "name": "Strawberry",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 150,
        "per_100g": {"calories": 32, "protein": 0.7, "carbs": 7.7, "fat": 0.3, "fiber": 2.0, "sugar": 4.9},
        "vitamins": "Vitamin C (high), Folate (B9)",
        "minerals": "Manganese, Potassium",
        "clip_prompt": "a photo of fresh bright red strawberries berries",
        "aliases": ["strawberry", "strawberries"],
        "benefits": [
            "Naturally low in calories and sugar while packed with vitamin C.",
            "Rich in anthocyanin antioxidants.",
        ],
        "health_advantages": [
            "Low glycemic berry choice for sweet cravings.",
            "Supports skin collagen and cardiovascular wellness.",
        ],
        "healthy_alternatives": [
            "Serve fresh strawberries with plain Greek yogurt/curd instead of strawberry ice cream.",
        ],
    },
    "kiwi": {
        "name": "Kiwi",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 140,
        "per_100g": {"calories": 61, "protein": 1.1, "carbs": 14.7, "fat": 0.5, "fiber": 3.0, "sugar": 9.0},
        "vitamins": "Vitamin C (very high), Vitamin K, Vitamin E",
        "minerals": "Potassium, Copper",
        "clip_prompt": "a photo of sliced green kiwi fruit with tiny black seeds",
        "aliases": ["kiwi", "kiwifruit"],
        "benefits": [
            "Provides abundant vitamin C, vitamin K, and soluble/insoluble fiber.",
            "Contains the natural enzyme actinidin.",
        ],
        "health_advantages": [
            "Actinidin and fiber help support smooth digestion.",
            "Dense micronutrient profile in a small calorie budget.",
        ],
        "healthy_alternatives": [
            "Enjoy fresh sliced kiwi in a fruit bowl with guava or papaya.",
        ],
    },
    "pear": {
        "name": "Pear",
        "category": "Vegetarian",
        "cuisine": "Fruit",
        "default_grams": 175,
        "per_100g": {"calories": 57, "protein": 0.4, "carbs": 15.2, "fat": 0.1, "fiber": 3.1, "sugar": 9.8},
        "vitamins": "Vitamin C, Vitamin K",
        "minerals": "Potassium, Copper",
        "clip_prompt": "a photo of fresh whole green or yellow pear fruit",
        "aliases": ["pear"],
        "benefits": [
            "Rich in gut-friendly dietary fiber, especially in the skin.",
            "Gentle, hydrating fruit low in fat and sodium.",
        ],
        "health_advantages": [
            "High soluble fiber supports digestive motility and satiety.",
        ],
        "healthy_alternatives": [
            "Eat whole fresh pear unpeeled rather than canned pears in syrup.",
        ],
    },
    # ---------------- VEGETABLES, BREAKFAST & PROTEIN ----------------
    "boiled_egg": {
        "name": "Boiled Egg",
        "category": "Non-Vegetarian",
        "cuisine": "Common",
        "default_grams": 100,
        "per_100g": {"calories": 155, "protein": 12.6, "carbs": 1.1, "fat": 10.6, "fiber": 0.0, "sugar": 1.1},
        "vitamins": "Vitamin B12, Vitamin D, Vitamin A, Riboflavin",
        "minerals": "Selenium, Iron, Phosphorus",
        "clip_prompt": "a photo of peeled or sliced boiled chicken eggs",
        "aliases": ["boiled_egg", "deviled_eggs", "eggs_benedict"],
        "benefits": [
            "Complete high-biological-value protein with all essential amino acids.",
            "Rich in choline, vitamin B12, and vitamin D without added cooking oil.",
        ],
        "health_advantages": [
            "Supports muscle repair, satiety, and brain nutrient needs.",
            "Virtually carbohydrate-free for balanced protein supplementation.",
        ],
        "healthy_alternatives": [
            "Pair 2 boiled eggs with whole-wheat toast and cucumber/tomato slices.",
        ],
    },
    "omelette": {
        "name": "Omelette",
        "category": "Non-Vegetarian",
        "cuisine": "Common",
        "default_grams": 120,
        "per_100g": {"calories": 154, "protein": 10.6, "carbs": 1.6, "fat": 11.7, "fiber": 0.3, "sugar": 0.8},
        "vitamins": "Vitamin B12, Vitamin A, Vitamin D",
        "minerals": "Iron, Selenium, Zinc",
        "clip_prompt": "a photo of cooked yellow egg omelette on a plate",
        "aliases": ["omelette", "huevos_rancheros"],
        "benefits": [
            "High-protein breakfast or quick meal with essential amino acids.",
            "Adding onions, tomatoes, and spinach boosts fiber and vitamin C.",
        ],
        "health_advantages": [
            "Promotes lasting fullness and helps prevent mid-morning snacking.",
        ],
        "healthy_alternatives": [
            "Vegetable omelette cooked with minimal oil or an egg-white veggie scramble.",
        ],
    },
    "bread": {
        "name": "Bread (Slices / Toast)",
        "category": "Vegetarian",
        "cuisine": "Common",
        "default_grams": 60,
        "per_100g": {"calories": 265, "protein": 9.0, "carbs": 49.0, "fat": 3.2, "fiber": 2.7, "sugar": 5.0},
        "vitamins": "Vitamin B1, Niacin, Folate",
        "minerals": "Iron, Manganese",
        "clip_prompt": "a photo of sliced sandwich bread or toasted bread",
        "aliases": ["bread", "garlic_bread", "french_toast"],
        "benefits": [
            "Convenient carbohydrate source for quick breakfast energy.",
            "Whole-wheat or multigrain loaves provide extra fiber and B vitamins.",
        ],
        "health_advantages": [
            "100% whole-grain bread supports steadier energy compared to refined white bread.",
        ],
        "healthy_alternatives": [
            "100% whole-wheat or multigrain toast topped with boiled egg, avocado, or hung curd.",
        ],
    },
    "oats": {
        "name": "Oats Porridge / Masala Oats",
        "category": "Vegetarian",
        "cuisine": "Common",
        "default_grams": 180,
        "per_100g": {"calories": 75, "protein": 2.6, "carbs": 12.8, "fat": 1.5, "fiber": 1.8, "sugar": 0.6},
        "vitamins": "Vitamin B1, Vitamin B5, Folate",
        "minerals": "Manganese, Magnesium, Iron, Zinc",
        "clip_prompt": "a bowl of cooked oatmeal porridge or masala oats",
        "aliases": ["oats", "oatmeal"],
        "benefits": [
            "Contains beta-glucan soluble fiber for heart and gut health.",
            "Low calorie density with steady morning energy.",
        ],
        "health_advantages": [
            "Beta-glucan fiber helps support healthy cholesterol and long-lasting satiety.",
        ],
        "healthy_alternatives": [
            "Cook rolled oats with milk/curd, chia seeds, and fresh apple or banana (no refined sugar).",
        ],
    },
    "salad": {
        "name": "Fresh Vegetable Salad",
        "category": "Vegetarian",
        "cuisine": "Common",
        "default_grams": 150,
        "per_100g": {"calories": 45, "protein": 1.8, "carbs": 7.5, "fat": 0.9, "fiber": 2.8, "sugar": 3.5},
        "vitamins": "Vitamin A, Vitamin C, Vitamin K, Folate",
        "minerals": "Potassium, Magnesium",
        "clip_prompt": "a bowl of fresh green vegetable salad with cucumber lettuce and tomatoes",
        "aliases": ["caesar_salad", "greek_salad", "caprese_salad", "beet_salad", "seaweed_salad", "salad"],
        "benefits": [
            "Very low in calories while packed with water, fiber, and raw vitamins.",
            "Adds crunch and volume alongside heavier Indian curries or rice.",
        ],
        "health_advantages": [
            "Eating salad before meals helps improve fullness and portion control.",
            "Raw vegetables preserve heat-sensitive vitamin C and folate.",
        ],
        "healthy_alternatives": [
            "Dress with lemon juice, black pepper, and roasted seeds instead of heavy mayonnaise.",
        ],
    },
    "mixed_vegetables": {
        "name": "Mixed Vegetable Stir-Fry / Poriyal",
        "category": "Vegetarian",
        "cuisine": "Common",
        "default_grams": 160,
        "per_100g": {"calories": 72, "protein": 2.5, "carbs": 10.2, "fat": 2.4, "fiber": 3.5, "sugar": 3.2},
        "vitamins": "Vitamin A, Vitamin C, Vitamin K",
        "minerals": "Potassium, Iron, Magnesium",
        "clip_prompt": "a bowl of cooked mixed vegetables carrots beans broccoli peas stir fry",
        "aliases": ["mixed_vegetables", "poriyal", "sabzi"],
        "benefits": [
            "Combines multiple colorful vegetables for broad vitamin and mineral coverage.",
            "Rich in fiber with modest calories.",
        ],
        "health_advantages": [
            "Supports daily micronutrient diversity and digestive health.",
        ],
        "healthy_alternatives": [
            "Steam or lightly saute vegetables with mustard seeds and grated coconut instead of deep-frying.",
        ],
    },
    # ---------------- SNACKS, STREET FOOD & DESSERTS ----------------
    "maggi": {
        "name": "Maggi (Instant Noodles)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 150,
        "per_100g": {"calories": 145, "protein": 3.4, "carbs": 21.5, "fat": 5.0, "fiber": 1.2, "sugar": 1.5},
        "vitamins": "Vitamin B1, Niacin (fortified)",
        "minerals": "Sodium, Iron",
        "clip_prompt": "a bowl of cooked yellow curly Maggi instant noodles",
        "aliases": ["maggi", "noodle", "ramen"],
        "benefits": [
            "Provides fast carbohydrate energy for quick hunger relief.",
            "Easy to upgrade by mixing in green peas, carrots, spinach, or an egg.",
        ],
        "health_advantages": [
            "Portion-controlled homemade noodles with extra veggies can fit occasional snacking.",
        ],
        "healthy_alternatives": [
            "Atta/millet noodles loaded with 1 cup vegetables and boiled egg or paneer.",
            "Vegetable poha or oats upma for lower sodium and higher natural fiber.",
        ],
    },
    "samosa": {
        "name": "Samosa",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 100,
        "per_100g": {"calories": 262, "protein": 4.5, "carbs": 31.0, "fat": 13.5, "fiber": 2.8, "sugar": 1.6},
        "vitamins": "Vitamin B6, Vitamin C (from potato & peas)",
        "minerals": "Potassium, Iron",
        "clip_prompt": "a photo of crispy golden triangular fried Indian samosa",
        "aliases": ["samosa", "kachori"],
        "benefits": [
            "Spiced potato and green pea filling offers quick energy and potassium.",
            "Fresh mint-coriander chutney adds refreshing herbs.",
        ],
        "health_advantages": [
            "Enjoyed occasionally in moderation as a calorie-dense tea-time snack.",
        ],
        "healthy_alternatives": [
            "Air-fried/baked samosa, steamed dhokla, or roasted makhana/chana.",
        ],
    },
    "pakora": {
        "name": "Pakora / Bhajji",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 100,
        "per_100g": {"calories": 270, "protein": 5.8, "carbs": 26.0, "fat": 15.8, "fiber": 3.4, "sugar": 1.8},
        "vitamins": "Folate, Vitamin B6, Vitamin C (onion/spinach)",
        "minerals": "Iron, Potassium, Magnesium",
        "clip_prompt": "a plate of crispy fried Indian onion or vegetable pakora fritters",
        "aliases": ["pakora", "bhajji", "bhajiya"],
        "benefits": [
            "Gram flour (besan) adds plant protein and fiber compared to pure starch snacks.",
            "Onion, spinach, or cauliflower inside adds flavor and phytonutrients.",
        ],
        "health_advantages": [
            "Besan offers a lower glycemic base than refined wheat flour, though deep-frying raises fat.",
        ],
        "healthy_alternatives": [
            "Pan-roasted besan chilla (savory chickpea pancake) or air-fried pakora.",
        ],
    },
    "dhokla": {
        "name": "Khaman Dhokla",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 120,
        "per_100g": {"calories": 152, "protein": 5.8, "carbs": 24.5, "fat": 3.3, "fiber": 2.5, "sugar": 4.0},
        "vitamins": "Folate, Vitamin B1, Vitamin B2",
        "minerals": "Iron, Magnesium, Potassium",
        "clip_prompt": "a plate of spongy yellow steamed Indian khaman dhokla squares with mustard seeds",
        "aliases": ["dhokla", "khaman"],
        "benefits": [
            "Steamed fermented gram-flour snack with moderate calories and good protein.",
            "Light and spongy without deep-frying.",
        ],
        "health_advantages": [
            "Fermentation supports gut health while steaming keeps fat low.",
        ],
        "healthy_alternatives": [
            "Moong dal dhokla with mint chutney and reduced sugar tempering.",
        ],
    },
    "pav_bhaji": {
        "name": "Pav Bhaji",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 280,
        "per_100g": {"calories": 162, "protein": 4.2, "carbs": 22.0, "fat": 6.2, "fiber": 2.9, "sugar": 3.0},
        "vitamins": "Vitamin A, Vitamin C, Vitamin B6",
        "minerals": "Potassium, Iron",
        "clip_prompt": "a plate of Indian pav bhaji spiced mashed vegetable curry with buttered bread buns",
        "aliases": ["pav_bhaji"],
        "benefits": [
            "Bhaji blends multiple vegetables (tomato, cauliflower, peas, capsicum, potato).",
            "Supplies vitamin C and potassium.",
        ],
        "health_advantages": [
            "Vegetable-rich bhaji can be nutritious when butter and white pav are moderated.",
        ],
        "healthy_alternatives": [
            "Ask for less butter and pair vegetable bhaji with whole-wheat pav or multigrain toast.",
        ],
    },
    "momos": {
        "name": "Momos / Steamed Dumplings",
        "category": "Vegetarian",
        "cuisine": "Asian / Indian Street",
        "default_grams": 150,
        "per_100g": {"calories": 165, "protein": 5.5, "carbs": 25.0, "fat": 4.5, "fiber": 1.8, "sugar": 1.2},
        "vitamins": "Vitamin B1, Vitamin C (cabbage/carrot filling)",
        "minerals": "Iron, Potassium",
        "clip_prompt": "a plate of white steamed dumplings momos with red chili chutney",
        "aliases": ["momos", "dumplings", "gyoza"],
        "benefits": [
            "Steamed momos keep oil low compared to fried snacks.",
            "Cabbage, carrot, paneer, or chicken fillings add micronutrients or protein.",
        ],
        "health_advantages": [
            "Steaming avoids frying fats; choosing chicken or paneer filling raises protein.",
        ],
        "healthy_alternatives": [
            "Whole-wheat (atta) steamed veggie or chicken momos instead of deep-fried or kurkure momos.",
        ],
    },
    "sandwich": {
        "name": "Vegetable / Grilled Sandwich",
        "category": "Vegetarian",
        "cuisine": "Common",
        "default_grams": 150,
        "per_100g": {"calories": 195, "protein": 6.8, "carbs": 27.0, "fat": 6.5, "fiber": 2.6, "sugar": 3.2},
        "vitamins": "Vitamin C, Vitamin A, Vitamin B1",
        "minerals": "Calcium, Iron, Potassium",
        "clip_prompt": "a plate of sliced grilled or fresh vegetable cheese sandwich",
        "aliases": ["sandwich", "club_sandwich", "grilled_cheese_sandwich"],
        "benefits": [
            "Combines bread energy with fresh vegetables like cucumber, tomato, and bell pepper.",
            "Easy to customize with paneer, boiled egg, or hummus.",
        ],
        "health_advantages": [
            "Multigrain bread + raw veggies provides quick fiber and balanced portability.",
        ],
        "healthy_alternatives": [
            "Brown/multigrain bread with mint chutney, paneer, and veggies instead of heavy mayo.",
        ],
    },
    "french_fries": {
        "name": "French Fries",
        "category": "Vegetarian",
        "cuisine": "International",
        "default_grams": 120,
        "per_100g": {"calories": 312, "protein": 3.4, "carbs": 41.0, "fat": 15.0, "fiber": 3.8, "sugar": 0.3},
        "vitamins": "Vitamin C, Vitamin B6",
        "minerals": "Potassium, Sodium",
        "clip_prompt": "a serving of golden crispy fried potato french fries",
        "aliases": ["french_fries", "fries"],
        "benefits": [
            "Potatoes naturally provide potassium, vitamin B6, and quick carbohydrates.",
        ],
        "health_advantages": [
            "Best kept as an occasional treat in small portions due to deep-frying oil and salt.",
        ],
        "healthy_alternatives": [
            "Oven-baked or air-fried potato/sweet-potato wedges with herbs.",
        ],
    },
    "gulab_jamun": {
        "name": "Gulab Jamun",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 80,
        "per_100g": {"calories": 325, "protein": 4.0, "carbs": 52.0, "fat": 11.5, "fiber": 0.4, "sugar": 38.0},
        "vitamins": "Vitamin A, Riboflavin (B2)",
        "minerals": "Calcium, Phosphorus",
        "clip_prompt": "a bowl of round brown Indian gulab jamun sweet balls in sugar syrup",
        "aliases": ["gulab_jamun", "rasgulla", "ras_malai"],
        "benefits": [
            "Festive milk-solid dessert offering quick sugar energy and small amounts of calcium.",
        ],
        "health_advantages": [
            "High in added sugar and fat—enjoying 1 piece mindfully satisfies festive cravings.",
        ],
        "healthy_alternatives": [
            "Fresh fruit bowl (mango/strawberry/pomegranate) or 1 rasgulla with syrup squeezed out.",
        ],
    },
    "jalebi": {
        "name": "Jalebi",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 75,
        "per_100g": {"calories": 380, "protein": 2.0, "carbs": 66.0, "fat": 12.0, "fiber": 0.5, "sugar": 45.0},
        "vitamins": "Trace B vitamins",
        "minerals": "Trace Iron, Calcium",
        "clip_prompt": "a plate of orange crispy spiral Indian jalebi sweet",
        "aliases": ["jalebi", "imarti"],
        "benefits": [
            "Traditional fermented sweet supplying rapid sugar energy for festive occasions.",
        ],
        "health_advantages": [
            "Very high in simple sugar and frying oil—best limited to small occasional portions.",
        ],
        "healthy_alternatives": [
            "Fresh sweet fruit like mango, banana, or dates with nuts.",
        ],
    },
    "kheer": {
        "name": "Kheer / Payasam",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 150,
        "per_100g": {"calories": 145, "protein": 3.8, "carbs": 21.0, "fat": 4.8, "fiber": 0.4, "sugar": 14.0},
        "vitamins": "Vitamin B12, Vitamin A, Riboflavin",
        "minerals": "Calcium, Phosphorus",
        "clip_prompt": "a bowl of creamy Indian rice kheer or vermicelli payasam dessert with nuts",
        "aliases": ["kheer", "payasam", "phirni", "basundi"],
        "benefits": [
            "Milk base provides calcium and dairy protein; almonds/cardamom add flavor.",
            "Lower calorie density than deep-fried syrup sweets.",
        ],
        "health_advantages": [
            "Lighter dessert option when made with controlled sugar and low-fat milk.",
        ],
        "healthy_alternatives": [
            "Makhana or oats kheer sweetened lightly with dates or jaggery.",
        ],
    },
    "halwa": {
        "name": "Halwa (Gajar / Suji)",
        "category": "Vegetarian",
        "cuisine": "Indian",
        "default_grams": 100,
        "per_100g": {"calories": 260, "protein": 3.2, "carbs": 36.0, "fat": 11.5, "fiber": 1.6, "sugar": 22.0},
        "vitamins": "Vitamin A (especially carrot halwa), Vitamin E",
        "minerals": "Calcium, Potassium, Iron",
        "clip_prompt": "a bowl of rich orange or golden Indian gajar carrot halwa or suji halwa dessert with nuts",
        "aliases": ["halwa", "gajar_ka_halwa", "sheera", "sohan_halwa"],
        "benefits": [
            "Carrot halwa provides beta-carotene (vitamin A) and milk solids.",
            "Nuts add small amounts of healthy unsaturated fats.",
        ],
        "health_advantages": [
            "Homemade carrot halwa with reduced ghee and sugar offers better nutrition than fried sweets.",
        ],
        "healthy_alternatives": [
            "Grated carrot cooked in low-fat milk with minimal jaggery and cardamom.",
        ],
    },
    "ice_cream": {
        "name": "Ice Cream",
        "category": "Vegetarian",
        "cuisine": "Dessert",
        "default_grams": 100,
        "per_100g": {"calories": 207, "protein": 3.5, "carbs": 24.0, "fat": 11.0, "fiber": 0.5, "sugar": 21.0},
        "vitamins": "Vitamin A, Vitamin B12, Riboflavin",
        "minerals": "Calcium, Phosphorus",
        "clip_prompt": "a bowl or cone of creamy scoops of ice cream dessert",
        "aliases": ["ice_cream", "frozen_yogurt"],
        "benefits": [
            "Dairy-based dessert supplying small amounts of calcium and quick energy.",
        ],
        "health_advantages": [
            "Best enjoyed as an occasional single scoop to avoid excess saturated fat and added sugar.",
        ],
        "healthy_alternatives": [
            "Chilled homemade banana-berry smoothie bowl or plain curd topped with mango/strawberry.",
        ],
    },
    # ---------------- INTERNATIONAL FOODS ----------------
    "fried_rice": {
        "name": "Fried Rice",
        "category": "Vegetarian",
        "cuisine": "International",
        "default_grams": 220,
        "per_100g": {"calories": 163, "protein": 4.2, "carbs": 24.5, "fat": 5.2, "fiber": 1.4, "sugar": 1.2},
        "vitamins": "Vitamin A, Vitamin B6",
        "minerals": "Potassium, Iron, Sodium",
        "clip_prompt": "a plate or bowl of Indo Chinese vegetable or egg fried rice",
        "aliases": ["fried_rice", "paella", "bibimbap", "risotto"],
        "benefits": [
            "Provides rice carbohydrates mixed with diced carrots, beans, and spring onions.",
            "Adding egg, tofu, or chicken boosts protein.",
        ],
        "health_advantages": [
            "Easy to balance by increasing non-starchy vegetables and reducing soy sauce/oil.",
        ],
        "healthy_alternatives": [
            "Home-cooked brown-rice stir-fry with extra veggies and light oil, or steamed rice + dal.",
        ],
    },
    "pasta": {
        "name": "Pasta (Tomato / White Sauce)",
        "category": "Vegetarian",
        "cuisine": "International",
        "default_grams": 200,
        "per_100g": {"calories": 158, "protein": 5.2, "carbs": 25.0, "fat": 4.0, "fiber": 1.8, "sugar": 3.0},
        "vitamins": "Vitamin B1, Folate, Vitamin C (tomato sauce)",
        "minerals": "Iron, Potassium",
        "clip_prompt": "a plate or bowl of cooked Italian penne or spaghetti pasta with sauce",
        "aliases": ["pasta", "spaghetti_bolognese", "spaghetti_carbonara", "lasagna", "macaroni_and_cheese", "ravioli"],
        "benefits": [
            "Durum wheat pasta provides sustained carbohydrate energy and moderate protein.",
            "Tomato-based arrabbiata/marinara sauce supplies lycopene.",
        ],
        "health_advantages": [
            "Tomato-vegetable pasta is noticeably lower in saturated fat than creamy Alfredo sauces.",
        ],
        "healthy_alternatives": [
            "Whole-wheat pasta in tomato-garlic sauce loaded with broccoli, bell peppers, and olives.",
        ],
    },
    "pizza": {
        "name": "Pizza",
        "category": "Vegetarian",
        "cuisine": "International",
        "default_grams": 180,
        "per_100g": {"calories": 266, "protein": 11.0, "carbs": 33.0, "fat": 10.0, "fiber": 2.3, "sugar": 3.6},
        "vitamins": "Vitamin A, Vitamin B12, Lycopene",
        "minerals": "Calcium, Sodium",
        "clip_prompt": "a photo of baked cheese or vegetable pizza slices",
        "aliases": ["pizza"],
        "benefits": [
            "Cheese provides protein and calcium while tomato sauce adds lycopene.",
            "Vegetable toppings contribute fiber and crunch.",
        ],
        "health_advantages": [
            "Portion-controlled thin-crust veggie pizza paired with salad keeps calories balanced.",
        ],
        "healthy_alternatives": [
            "Thin-crust vegetable pizza (1-2 slices) with a large bowl of fresh green salad.",
        ],
    },
    "burger": {
        "name": "Burger",
        "category": "Non-Vegetarian",
        "cuisine": "International",
        "default_grams": 180,
        "per_100g": {"calories": 255, "protein": 12.0, "carbs": 26.0, "fat": 11.5, "fiber": 1.5, "sugar": 4.2},
        "vitamins": "Vitamin B12, Niacin, Vitamin B6",
        "minerals": "Iron, Zinc, Sodium",
        "clip_prompt": "a photo of a burger sandwich with bun patty cheese and lettuce",
        "aliases": ["hamburger", "burger"],
        "benefits": [
            "Provides protein from the patty and energy from the bun.",
            "Lettuce, tomato, and onion add small amounts of vitamins and crunch.",
        ],
        "health_advantages": [
            "Grilled chicken or bean-patty burgers without heavy mayo reduce excess fat.",
        ],
        "healthy_alternatives": [
            "Whole-wheat bun grilled chicken/paneer sandwich with fresh salad instead of fries.",
        ],
    },
    "tacos": {
        "name": "Tacos",
        "category": "Vegetarian",
        "cuisine": "International",
        "default_grams": 160,
        "per_100g": {"calories": 215, "protein": 7.5, "carbs": 24.0, "fat": 9.8, "fiber": 3.2, "sugar": 2.0},
        "vitamins": "Vitamin C, Vitamin A, Folate",
        "minerals": "Iron, Potassium, Calcium",
        "clip_prompt": "a plate of Mexican tacos filled with vegetables beans salsa and meat or cheese",
        "aliases": ["tacos", "taco", "breakfast_burrito"],
        "benefits": [
            "Corn tortillas, black beans, salsa, and lettuce combine fiber, protein, and vitamins.",
            "Fresh tomato salsa supplies vitamin C and antioxidants.",
        ],
        "health_advantages": [
            "Soft corn tacos with beans and grilled veggies offer balanced fiber and protein.",
        ],
        "healthy_alternatives": [
            "Soft corn tortilla tacos with black beans, grilled veggies, and fresh salsa instead of sour cream.",
        ],
    },
    "sushi": {
        "name": "Sushi",
        "category": "Non-Vegetarian",
        "cuisine": "International",
        "default_grams": 160,
        "per_100g": {"calories": 145, "protein": 6.2, "carbs": 26.0, "fat": 1.8, "fiber": 0.9, "sugar": 3.2},
        "vitamins": "Vitamin B12, Niacin, Vitamin A (nori seaweed)",
        "minerals": "Iodine, Selenium, Potassium",
        "clip_prompt": "a plate of Japanese sushi maki rolls and nigiri with rice and seaweed",
        "aliases": ["sushi", "sashimi"],
        "benefits": [
            "Low-fat dish combining seasoned rice, mineral-rich nori seaweed, and fish or veggies.",
            "Fish sushi adds omega-3 fats and vitamin B12.",
        ],
        "health_advantages": [
            "Steamed/raw preparation keeps added cooking fats very low.",
            "Nori seaweed supplies natural iodine for thyroid support.",
        ],
        "healthy_alternatives": [
            "Cucumber, avocado, or salmon maki rolls with low-sodium soy sauce instead of tempura fried rolls.",
        ],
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
            "food_name": "Unrecognized Food",
            "category": "Unknown",
            "cuisine": "Other",
            "portion": portion,
            "default_grams": 0,
            "serving_grams": 0,
            "per_100g": {},
            "calories": None,
            "protein": None,
            "carbs": None,
            "fat": None,
            "fiber": None,
            "sugar": None,
            "vitamins": "Not available until a food is selected.",
            "minerals": "Not available until a food is selected.",
            "benefits": [],
            "health_advantages": [],
            "healthy_alternatives": [],
            "healthy_alternative": "Select a food from the catalog to view healthy alternatives.",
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
    alternatives = food.get("healthy_alternatives", [])

    return {
        "food_key": food_key,
        "food_name": food["name"],
        "category": food["category"],
        "cuisine": food["cuisine"],
        "portion": portion_used,
        "default_grams": food["default_grams"],
        "serving_grams": int(serving_grams) if serving_grams.is_integer() else serving_grams,
        "per_100g": dict(per_100g),
        "calories": round(per_100g["calories"] * factor),
        "protein": round(per_100g["protein"] * factor, 1),
        "carbs": round(per_100g["carbs"] * factor, 1),
        "fat": round(per_100g["fat"] * factor, 1),
        "fiber": round(per_100g["fiber"] * factor, 1),
        "sugar": round(per_100g["sugar"] * factor, 1),
        "vitamins": food["vitamins"],
        "minerals": food["minerals"],
        "benefits": food["benefits"],
        "health_advantages": food.get("health_advantages", []),
        "healthy_alternatives": alternatives,
        "healthy_alternative": alternatives[0] if alternatives else "",
    }


def map_classifier_label_to_food_key(raw_label: str) -> Optional[str]:
    """Map a pretrained classifier label (Food-101 / Indian-80) to a key in FOOD_DATABASE."""
    normalized = raw_label.strip().lower().replace(" ", "_")

    if normalized in FOOD_DATABASE:
        return normalized

    for key, info in FOOD_DATABASE.items():
        if normalized in info.get("aliases", []):
            return key

    keyword_map = [
        ("biryani", "biryani"),
        ("pulao", "pulao"),
        ("dosa", "dosa"),
        ("idli", "idli"),
        ("poori", "poori"),
        ("puri", "poori"),
        ("paratha", "paratha"),
        ("upma", "upma"),
        ("pongal", "pongal"),
        ("khichdi", "khichdi"),
        ("rasam", "rasam"),
        ("sambar", "sambar"),
        ("vada", "vada"),
        ("dhokla", "dhokla"),
        ("pakora", "pakora"),
        ("pav_bhaji", "pav_bhaji"),
        ("rajma", "rajma"),
        ("chapati", "chapati"),
        ("roti", "chapati"),
        ("paneer", "paneer_curry"),
        ("dal", "dal"),
        ("daal", "dal"),
        ("fish", "fish_curry"),
        ("kheer", "kheer"),
        ("jalebi", "jalebi"),
        ("halwa", "halwa"),
        ("ice_cream", "ice_cream"),
        ("french_fries", "french_fries"),
        ("momo", "momos"),
        ("dumpling", "momos"),
        ("taco", "tacos"),
        ("sushi", "sushi"),
        ("pasta", "pasta"),
        ("spaghetti", "pasta"),
        ("banana", "banana"),
        ("apple", "apple"),
        ("orange", "orange"),
        ("mango", "mango"),
        ("grape", "grapes"),
        ("watermelon", "watermelon"),
        ("papaya", "papaya"),
        ("pineapple", "pineapple"),
        ("guava", "guava"),
        ("pomegranate", "pomegranate"),
        ("strawberry", "strawberry"),
        ("kiwi", "kiwi"),
        ("pear", "pear"),
        ("omelette", "omelette"),
        ("egg", "boiled_egg"),
        ("sandwich", "sandwich"),
        ("bread", "bread"),
        ("toast", "bread"),
        ("salad", "salad"),
        ("burger", "burger"),
        ("pizza", "pizza"),
        ("fried_rice", "fried_rice"),
        ("rice", "steamed_rice"),
    ]

    if "chicken" in normalized and "butter" in normalized:
        return "butter_chicken"
    if "chicken" in normalized and (
        "curry" in normalized or "masala" in normalized or "tikka" in normalized
    ):
        return "chicken_curry"
    if "noodle" in normalized or "ramen" in normalized:
        return "maggi"

    for kw, target in keyword_map:
        if kw in normalized:
            return target

    return None
