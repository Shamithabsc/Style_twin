"""
Curated 12-season Personal Color Analysis palette data.

Each subseason defines:
- Scoring target vector (temp, depth, chroma, contrast, olive_affinity)
  used by the transparent rule-based scoring engine in color_analysis.py.
- Clothing palette swatches with HEX codes and wardrobe roles.
- Neutral base colors, shades to approach carefully, jewelry metals,
  makeup shades (lipstick, blush, eyeshadow), hair color directions,
  and outfit pairing guidance.
"""

SEASON_PROFILES = [
    {
        "id": "light_spring",
        "name": "Light Spring",
        "family": "Spring",
        "secondary_influence": "Summer",
        "tagline": "Fresh, airy, and softly sunlit.",
        "description": (
            "Light Spring combines delicate lightness with gentle warmth and "
            "clarity. Softly bright, pastel-to-medium hues echo early morning "
            "spring sunlight without feeling heavy or stark."
        ),
        "why_it_works": (
            "Your estimated coloring balances lighter depth with warm-to-neutral "
            "undertones and low-to-medium contrast. Lighter, warm-clear colors "
            "mirror that delicacy instead of overpowering your features."
        ),
        "targets": {
            "temp": 0.45,
            "depth": 0.15,
            "chroma": 0.66,
            "contrast": 0.25,
            "olive_affinity": 0.20,
        },
        "summary_traits": {
            "undertone": "Neutral-Warm",
            "depth": "Light",
            "chroma": "Bright/Clear (Light & Fresh)",
            "contrast": "Low to Medium",
        },
        "palette": [
            {"name": "Warm Peach", "hex": "#F7B299", "role": "Signature"},
            {"name": "Coral Pink", "hex": "#F48B84", "role": "Accent"},
            {"name": "Buttercup Yellow", "hex": "#F5DC7A", "role": "Signature"},
            {"name": "Spring Aqua", "hex": "#7FD1C8", "role": "Accent"},
            {"name": "Apricot", "hex": "#F6C28B", "role": "Everyday"},
            {"name": "Fresh Mint", "hex": "#A6E0C3", "role": "Everyday"},
            {"name": "Warm Periwinkle", "hex": "#99A6E8", "role": "Accent"},
            {"name": "Pistachio Green", "hex": "#B7D994", "role": "Everyday"},
            {"name": "Soft Watermelon", "hex": "#E86F7E", "role": "Statement"},
            {"name": "Sky Turquoise", "hex": "#6BC3DE", "role": "Statement"},
        ],
        "neutrals": [
            {"name": "Warm Ivory", "hex": "#F8F3E8"},
            {"name": "Light Camel", "hex": "#D7B892"},
            {"name": "Soft Sand", "hex": "#E2D2BA"},
            {"name": "Warm Dove Grey", "hex": "#B5AEA4"},
            {"name": "Light Warm Navy", "hex": "#4D607C"},
        ],
        "avoid_colors": [
            {"name": "Pure Black", "hex": "#111111", "reason": "Can feel heavy next to light, airy coloring."},
            {"name": "Deep Burgundy", "hex": "#541A28", "reason": "Too dark and heavy for light-value harmony."},
            {"name": "Muted Charcoal", "hex": "#4A4D52", "reason": "Too cool and dense; try warm dove grey instead."},
        ],
        "metals": {
            "recommended": [
                {"name": "Light Yellow Gold", "hex": "#E5C675"},
                {"name": "Champagne Gold", "hex": "#DFC99B"},
                {"name": "Soft Rose Gold", "hex": "#DCA49B"},
            ],
            "avoid": ["Oxidized Black Metal", "Heavy Gunmetal"],
            "explanation": (
                "Delicate warm golds echo subtle golden brightness without "
                "casting a harsh dark shadow near the face."
            ),
        },
        "makeup": {
            "lipstick": [
                {"name": "Sheer Peach Nude", "hex": "#DC967E"},
                {"name": "Warm Coral Gloss", "hex": "#E6796E"},
                {"name": "Petal Pink", "hex": "#E08795"},
            ],
            "blush": [
                {"name": "Soft Apricot", "hex": "#F2AA8E"},
                {"name": "Warm Baby Pink", "hex": "#F2A9B0"},
            ],
            "eyeshadow": [
                {"name": "Champagne Shimmer", "hex": "#EED8BC"},
                {"name": "Soft Peach Taupe", "hex": "#CFA38C"},
                {"name": "Light Golden Bronze", "hex": "#C09A6B"},
            ],
            "eyeliner_mascara": "Warm brown or soft bronze eyeliner and dark brown mascara.",
            "finish": "Dewy, luminous, lightweight finishes rather than heavy matte.",
            "explanation": (
                "Sheer peach, apricot, and champagne tones brighten lightly "
                "warm coloring while keeping overall contrast soft and natural."
            ),
        },
        "hair_colors": {
            "directions": [
                {"name": "Golden Blonde", "hex": "#CFA96E", "note": "Brightens and matches airy warmth."},
                {"name": "Honey Beige", "hex": "#B99463", "note": "Soft, low-maintenance sunlit dimension."},
                {"name": "Strawberry Blonde", "hex": "#C9855F", "note": "Enhances peachy-warm luminosity."},
                {"name": "Light Golden Brown", "hex": "#8D6A4A", "note": "Gentle depth without stark contrast."},
            ],
            "explanation": (
                "Light-to-medium golden, honey, or warm beige tones prevent hair "
                "from overpowering soft, sunlit features."
            ),
        },
        "outfit_pairings": [
            "Warm Ivory knit + Light Camel trousers + Light Yellow Gold hoops",
            "Spring Aqua blouse + Soft Sand tailored shorts or skirt",
            "Warm Peach dress + Warm Dove Grey cardigan + nude flats",
        ],
    },
    {
        "id": "warm_spring",
        "name": "Warm Spring",
        "family": "Spring",
        "secondary_influence": "Autumn",
        "tagline": "Golden, radiant, and sun-drenched.",
        "description": (
            "Warm Spring is defined above all by unmistakable golden warmth "
            "paired with fresh, lively clarity. Think sunlit corals, marigolds, "
            "leaf greens, and warm cream."
        ),
        "why_it_works": (
            "Warmth is your primary harmonic cue. Clear, golden-undertoned "
            "colors energize your complexion and harmonize naturally with "
            "golden or warm-leaning tones."
        ),
        "targets": {
            "temp": 0.92,
            "depth": 0.38,
            "chroma": 0.78,
            "contrast": 0.50,
            "olive_affinity": 0.25,
        },
        "summary_traits": {
            "undertone": "Warm (Golden)",
            "depth": "Light to Medium",
            "chroma": "Bright/Clear",
            "contrast": "Medium",
        },
        "palette": [
            {"name": "Poppy Coral", "hex": "#F16D54", "role": "Signature"},
            {"name": "Marigold", "hex": "#F0AE33", "role": "Signature"},
            {"name": "Warm Turquoise", "hex": "#2EB5AC", "role": "Accent"},
            {"name": "Leaf Green", "hex": "#6AB34E", "role": "Everyday"},
            {"name": "Tangerine", "hex": "#EF7F39", "role": "Statement"},
            {"name": "Warm Salmon", "hex": "#EA8A77", "role": "Everyday"},
            {"name": "Daffodil Yellow", "hex": "#F5D04A", "role": "Accent"},
            {"name": "Kelly Aqua", "hex": "#4BC39A", "role": "Everyday"},
            {"name": "Tomato Red", "hex": "#DC4738", "role": "Statement"},
            {"name": "Mango Peach", "hex": "#F5A664", "role": "Signature"},
        ],
        "neutrals": [
            {"name": "Warm Cream", "hex": "#F6EDD9"},
            {"name": "Golden Camel", "hex": "#C89759"},
            {"name": "Toasted Tan", "hex": "#B5855A"},
            {"name": "Milk Chocolate", "hex": "#6E4B37"},
            {"name": "Warm Taupe", "hex": "#A9937E"},
        ],
        "avoid_colors": [
            {"name": "Icy Silver-Grey", "hex": "#C9CFD6", "reason": "Too cool and frosty against golden warmth."},
            {"name": "Cool Fuchsia", "hex": "#C92A86", "reason": "Blue-based pink clashes with yellow undertones."},
            {"name": "Stark Optic White", "hex": "#FFFFFF", "reason": "Swap for warm cream for seamless glow."},
        ],
        "metals": {
            "recommended": [
                {"name": "Yellow Gold", "hex": "#D9AE4E"},
                {"name": "Warm Rose Gold", "hex": "#D68F7E"},
                {"name": "Brushed Brass", "hex": "#C39A4A"},
            ],
            "avoid": ["Icy Silver", "Cool Platinum"],
            "explanation": (
                "Rich yellow gold and brushed brass mirror golden warmth "
                "immediately, adding brightness without cool-toned contrast."
            ),
        },
        "makeup": {
            "lipstick": [
                {"name": "Warm Coral Red", "hex": "#DC5D48"},
                {"name": "Peachy Terracotta", "hex": "#CC7A5D"},
                {"name": "Honey Apricot", "hex": "#DC8C63"},
            ],
            "blush": [
                {"name": "Golden Peach", "hex": "#EE956F"},
                {"name": "Coral Flush", "hex": "#EA7E6A"},
            ],
            "eyeshadow": [
                {"name": "Warm Gold", "hex": "#CFA04E"},
                {"name": "Copper Peach", "hex": "#C97D56"},
                {"name": "Warm Chestnut", "hex": "#7D5139"},
            ],
            "eyeliner_mascara": "Rich warm brown or copper-bronze liner with warm brown-black mascara.",
            "finish": "Radiant satin, sunlit glow, and sheer-to-medium warm pigments.",
            "explanation": (
                "Yellow- and orange-based corals, golds, and warm browns stay "
                "cohesive with warm undertones and prevent dullness or ashiness."
            ),
        },
        "hair_colors": {
            "directions": [
                {"name": "Golden Honey Blonde", "hex": "#C6954F", "note": "Amplifies sunny brightness."},
                {"name": "Warm Copper", "hex": "#B55D37", "note": "Vibrant and ultra-harmonious warmth."},
                {"name": "Caramel Chestnut", "hex": "#8B5736", "note": "Rich golden-brown dimension."},
                {"name": "Warm Auburn", "hex": "#924930", "note": "Adds lively glow and definition."},
            ],
            "explanation": (
                "Golden, copper, and caramel tones honor warm undertones; "
                "ashy or blue-black dyes can look disconnected."
            ),
        },
        "outfit_pairings": [
            "Warm Cream tee + Golden Camel wide-leg trousers + Yellow Gold jewelry",
            "Poppy Coral top + Milk Chocolate tailored pants + tan loafers",
            "Warm Turquoise dress + Toasted Tan belt and woven bag",
        ],
    },
    {
        "id": "bright_spring",
        "name": "Bright Spring",
        "family": "Spring",
        "secondary_influence": "Winter",
        "tagline": "Crisp, vivid, and joyfully luminous.",
        "description": (
            "Bright Spring pairs lively clarity and noticeable contrast with "
            "a warm-neutral foundation. Vibrant, clean hues shine best when "
            "worn with crisp neutrals."
        ),
        "why_it_works": (
            "High chroma and clear definition stand out in your coloring. "
            "Pure, saturated colors keep pace with that sparkle instead of "
            "appearing dusty or muted."
        ),
        "targets": {
            "temp": 0.42,
            "depth": 0.42,
            "chroma": 0.95,
            "contrast": 0.80,
            "olive_affinity": 0.20,
        },
        "summary_traits": {
            "undertone": "Neutral-Warm",
            "depth": "Medium",
            "chroma": "Bright/Clear (High Clarity)",
            "contrast": "Medium to High",
        },
        "palette": [
            {"name": "Electric Coral", "hex": "#F75C5C", "role": "Signature"},
            {"name": "Vibrant Turquoise", "hex": "#00B5C0", "role": "Signature"},
            {"name": "Emerald Spring", "hex": "#16B378", "role": "Statement"},
            {"name": "Bright Mango", "hex": "#F99C24", "role": "Accent"},
            {"name": "Clear Poppy", "hex": "#E83834", "role": "Statement"},
            {"name": "Sunny Yellow", "hex": "#F9D62E", "role": "Accent"},
            {"name": "Cobalt Aqua", "hex": "#1A82D9", "role": "Statement"},
            {"name": "Bright Peony", "hex": "#EC5A95", "role": "Accent"},
            {"name": "Fresh Lime", "hex": "#8BD13D", "role": "Everyday"},
            {"name": "Warm Orchid", "hex": "#A95BC9", "role": "Accent"},
        ],
        "neutrals": [
            {"name": "Crisp Warm White", "hex": "#FBF8F1"},
            {"name": "Bright Navy", "hex": "#1F375D"},
            {"name": "Clear Camel", "hex": "#C89D68"},
            {"name": "Warm Charcoal", "hex": "#3B3936"},
            {"name": "Warm Espresso", "hex": "#4A3227"},
        ],
        "avoid_colors": [
            {"name": "Dusty Beige", "hex": "#BCAE9E", "reason": "Too muted; can look flat against clear coloring."},
            {"name": "Muddy Olive", "hex": "#6E6A4E", "reason": "Dulls natural brightness and clarity."},
            {"name": "Heathered Grey", "hex": "#929497", "reason": "Lacks the crisp contrast you carry well."},
        ],
        "metals": {
            "recommended": [
                {"name": "Polished Yellow Gold", "hex": "#E4BD4C"},
                {"name": "Bright Rose Gold", "hex": "#E19A8D"},
                {"name": "Shiny Mixed Gold/Silver", "hex": "#D8D3C8"},
            ],
            "avoid": ["Matte Antiqued Pewter", "Dull Oxidized Brass"],
            "explanation": (
                "High-shine polished metals complement bright clarity, and a "
                "warm-neutral undertone lets both bright gold and mixed metals work."
            ),
        },
        "makeup": {
            "lipstick": [
                {"name": "Clear Poppy Red", "hex": "#E23F3B"},
                {"name": "Bright Coral Pink", "hex": "#F06072"},
                {"name": "Juicy Watermelon", "hex": "#E8556D"},
            ],
            "blush": [
                {"name": "Fresh Coral", "hex": "#F3746A"},
                {"name": "Bright Peachy Pink", "hex": "#F17F8F"},
            ],
            "eyeshadow": [
                {"name": "Luminous Champagne", "hex": "#F2DFC4"},
                {"name": "Clear Bronze", "hex": "#B27B4A"},
                {"name": "Bright Teal Accent", "hex": "#1B9EA8"},
            ],
            "eyeliner_mascara": "Crisp espresso-black or clean black-brown eyeliner and defining mascara.",
            "finish": "Clean, glossy, polished finishes with crisp color payoff.",
            "explanation": (
                "Clear, jewel-bright warm shades energize high-clarity features "
                "without looking muddy or chalky."
            ),
        },
        "hair_colors": {
            "directions": [
                {"name": "Glossy Dark Brown", "hex": "#3B281E", "note": "Preserves crisp contrast."},
                {"name": "Bright Chestnut", "hex": "#6E3F26", "note": "Adds lively warm shine."},
                {"name": "Honey Golden Blonde", "hex": "#CAA05A", "note": "Fresh brightness for lighter bases."},
                {"name": "Vibrant Copper Red", "hex": "#B34B2E", "note": "Matches high-clarity energy."},
            ],
            "explanation": (
                "Rich, glossy, well-defined shades honor clear contrast—avoid "
                "ashy, smoky, or low-shine muted rinses."
            ),
        },
        "outfit_pairings": [
            "Crisp Warm White shirt + Bright Navy trousers + Electric Coral lip or bag",
            "Vibrant Turquoise blouse + Clear Camel skirt + Polished Yellow Gold hoops",
            "Emerald Spring dress + Warm Espresso belt and sleek flats",
        ],
    },
    {
        "id": "light_summer",
        "name": "Light Summer",
        "family": "Summer",
        "secondary_influence": "Spring",
        "tagline": "Cool, misty, and effortlessly refined.",
        "description": (
            "Light Summer unites soft lightness with gentle coolness. "
            "Watercolor blues, cool pinks, lavender mist, and soft stone "
            "neutrals create an airy, serene harmony."
        ),
        "why_it_works": (
            "Your coloring appears light and cool-to-neutral with low contrast. "
            "Soft, lightly cool pastels echo that calm brightness without "
            "casting heavy shadows."
        ),
        "targets": {
            "temp": -0.45,
            "depth": 0.15,
            "chroma": 0.38,
            "contrast": 0.22,
            "olive_affinity": 0.25,
        },
        "summary_traits": {
            "undertone": "Neutral-Cool",
            "depth": "Light",
            "chroma": "Soft/Muted (Delicate)",
            "contrast": "Low to Medium",
        },
        "palette": [
            {"name": "Powder Blue", "hex": "#9FC4E0", "role": "Signature"},
            {"name": "Blush Rose", "hex": "#E7AAB7", "role": "Signature"},
            {"name": "Lavender Mist", "hex": "#BFAFD6", "role": "Accent"},
            {"name": "Seafoam Aqua", "hex": "#96CFCB", "role": "Everyday"},
            {"name": "Cool Watermelon", "hex": "#DD7D96", "role": "Statement"},
            {"name": "Soft Periwinkle", "hex": "#95A4D4", "role": "Everyday"},
            {"name": "Sky Sage", "hex": "#A9C8BE", "role": "Everyday"},
            {"name": "Petal Pink", "hex": "#F1C4CF", "role": "Signature"},
            {"name": "Soft Raspberry", "hex": "#C86787", "role": "Statement"},
            {"name": "Cool Lemon", "hex": "#EFE79D", "role": "Accent"},
        ],
        "neutrals": [
            {"name": "Soft White", "hex": "#F6F5F3"},
            {"name": "Dove Grey", "hex": "#C2C4C8"},
            {"name": "Cool Sand", "hex": "#D7CEC8"},
            {"name": "Rose Taupe", "hex": "#A69195"},
            {"name": "Soft Slate Navy", "hex": "#53657B"},
        ],
        "avoid_colors": [
            {"name": "Warm Orange", "hex": "#E86F24", "reason": "Clashes with cool, airy undertones."},
            {"name": "Stark Black", "hex": "#101010", "reason": "Creates harsh contrast against delicate value."},
            {"name": "Deep Mustard", "hex": "#B38A1F", "reason": "Too heavy and yellow-based."},
        ],
        "metals": {
            "recommended": [
                {"name": "Brushed Silver", "hex": "#C8CDD3"},
                {"name": "White Gold", "hex": "#E0E3E6"},
                {"name": "Cool Rose Gold", "hex": "#D7B0B3"},
            ],
            "avoid": ["Heavy Brass", "Deep Copper"],
            "explanation": (
                "Soft, cool metals illuminate delicate pink-cool undertones "
                "without turning skin yellow or harsh."
            ),
        },
        "makeup": {
            "lipstick": [
                {"name": "Sheer Rose Petal", "hex": "#D28A9E"},
                {"name": "Cool Pink Nude", "hex": "#CC929E"},
                {"name": "Soft Berry Tint", "hex": "#B96E88"},
            ],
            "blush": [
                {"name": "Cool Petal Pink", "hex": "#E8A9B9"},
                {"name": "Soft Rose Mist", "hex": "#DDA0B0"},
            ],
            "eyeshadow": [
                {"name": "Pearl Pink", "hex": "#EEDDE2"},
                {"name": "Soft Taupe Grey", "hex": "#A79BA0"},
                {"name": "Dusty Lavender", "hex": "#A698B5"},
            ],
            "eyeliner_mascara": "Soft charcoal, slate grey, or cool cocoa-taupe liner.",
            "finish": "Soft-focus satin, luminous sheer tints, and pearly highlights.",
            "explanation": (
                "Cool pinks, roses, and soft taupes blend smoothly with light "
                "neutral-cool features without looking heavy or orange."
            ),
        },
        "hair_colors": {
            "directions": [
                {"name": "Ash Blonde", "hex": "#C4B7A0", "note": "Seamless cool brightness."},
                {"name": "Pearl Beige Blonde", "hex": "#D1C4B2", "note": "Soft neutral-cool lift."},
                {"name": "Cool Light Brown", "hex": "#8B7D72", "note": "Gentle depth without brass."},
                {"name": "Soft Mushroom Blonde", "hex": "#A29589", "note": "Natural modern coolness."},
            ],
            "explanation": (
                "Cool, ash, and pearl-toned lighter shades blend effortlessly "
                "while keeping contrast light and calm."
            ),
        },
        "outfit_pairings": [
            "Powder Blue blouse + Dove Grey trousers + Brushed Silver studs",
            "Soft White knit + Rose Taupe skirt + Blush Rose bag",
            "Lavender Mist sweater + Soft Slate Navy denim",
        ],
    },
    {
        "id": "cool_summer",
        "name": "Cool Summer",
        "family": "Summer",
        "secondary_influence": "Winter",
        "tagline": "Poised, serene, and cool-toned.",
        "description": (
            "Cool Summer centers on unmistakably cool, blue-based elegance "
            "with gentle softness. Berry, slate blue, cool mauve, and silver "
            "grey create a cohesive, sophisticated wardrobe."
        ),
        "why_it_works": (
            "Cool temperature is your standout trait, balanced with medium "
            "softness rather than icy starkness. Blue-based tones bring calm "
            "clarity to your complexion."
        ),
        "targets": {
            "temp": -0.90,
            "depth": 0.42,
            "chroma": 0.35,
            "contrast": 0.48,
            "olive_affinity": 0.35,
        },
        "summary_traits": {
            "undertone": "Cool (Blue/Rose)",
            "depth": "Light to Medium",
            "chroma": "Soft/Muted",
            "contrast": "Medium",
        },
        "palette": [
            {"name": "Slate Blue", "hex": "#5E7EA1", "role": "Signature"},
            {"name": "Cool Berry", "hex": "#A84A73", "role": "Statement"},
            {"name": "Dusty Rose", "hex": "#C97D8F", "role": "Signature"},
            {"name": "Soft Plum", "hex": "#7D5B84", "role": "Accent"},
            {"name": "Steel Teal", "hex": "#4B8B94", "role": "Everyday"},
            {"name": "Periwinkle Blue", "hex": "#6E85C4", "role": "Accent"},
            {"name": "Cool Mint", "hex": "#75B5AA", "role": "Everyday"},
            {"name": "Wisteria", "hex": "#9C84BA", "role": "Accent"},
            {"name": "Watermelon Rose", "hex": "#CC5F7F", "role": "Statement"},
            {"name": "Spruce Green", "hex": "#4C7F78", "role": "Everyday"},
        ],
        "neutrals": [
            {"name": "Cool Alabaster", "hex": "#F1F3F5"},
            {"name": "Silver Grey", "hex": "#AEB5BE"},
            {"name": "Slate Charcoal", "hex": "#4E5866"},
            {"name": "Cool Navy", "hex": "#2F4362"},
            {"name": "Cool Cocoa", "hex": "#706266"},
        ],
        "avoid_colors": [
            {"name": "Golden Mustard", "hex": "#C89B2D", "reason": "Strongly yellow; pulls warmth away from cool skin."},
            {"name": "Warm Terracotta", "hex": "#C26541", "reason": "Orange-brown cast clashes with rose-cool tones."},
            {"name": "Warm Camel", "hex": "#C89B63", "reason": "Swap for silver grey or cool cocoa."},
        ],
        "metals": {
            "recommended": [
                {"name": "Sterling Silver", "hex": "#C5CBD2"},
                {"name": "White Gold", "hex": "#DDE1E6"},
                {"name": "Platinum", "hex": "#D0D4D9"},
            ],
            "avoid": ["Yellow Gold", "Copper", "Warm Brass"],
            "explanation": (
                "Pure cool silver, white gold, and platinum harmonize directly "
                "with blue-based undertones."
            ),
        },
        "makeup": {
            "lipstick": [
                {"name": "Cool Mauve Rose", "hex": "#A9637A"},
                {"name": "Soft Raspberry", "hex": "#B54A6F"},
                {"name": "Rosewood Pink", "hex": "#BC7284"},
            ],
            "blush": [
                {"name": "Cool Berry Pink", "hex": "#D4889E"},
                {"name": "Muted Plum Rose", "hex": "#C17C93"},
            ],
            "eyeshadow": [
                {"name": "Cool Silver Taupe", "hex": "#9C979E"},
                {"name": "Smoky Plum", "hex": "#6E556B"},
                {"name": "Icy Rose Pearl", "hex": "#DFCED4"},
            ],
            "eyeliner_mascara": "Slate grey, cool plum, or soft charcoal eyeliner with black-grey mascara.",
            "finish": "Velvet satin or soft cool shimmer—skip golden bronzer.",
            "explanation": (
                "Blue-based mauves, berries, and cool taupes reinforce cool "
                "harmony without introducing distracting orange or bronze."
            ),
        },
        "hair_colors": {
            "directions": [
                {"name": "Cool Ash Brown", "hex": "#655851", "note": "Clean, zero-brass depth."},
                {"name": "Soft Espresso Ash", "hex": "#423937", "note": "Refined medium-dark framing."},
                {"name": "Silver Ash Blonde", "hex": "#ABA49C", "note": "Ideal if naturally lighter."},
                {"name": "Mushroom Brown", "hex": "#7A6E69", "note": "Balanced cool taupe shine."},
            ],
            "explanation": (
                "Ash-based and cool brown shades keep warmth muted and maintain "
                "calm cool-toned harmony."
            ),
        },
        "outfit_pairings": [
            "Cool Alabaster shirt + Slate Charcoal trousers + Cool Berry blazer",
            "Slate Blue knit + Cool Navy denim + Sterling Silver jewelry",
            "Dusty Rose dress + Silver Grey trench or cardigan",
        ],
    },
    {
        "id": "soft_summer",
        "name": "Soft Summer",
        "family": "Summer",
        "secondary_influence": "Autumn",
        "tagline": "Muted, velvety, and quietly romantic.",
        "description": (
            "Soft Summer balances gentle coolness with noticeable softness "
            "and muted depth. Dusty mauve, sage, heather grey, and smoky blue "
            "feel effortless and velvety."
        ),
        "why_it_works": (
            "Mutedness is your defining quality. Greyed-down, blended shades "
            "echo low-to-medium contrast and suit neutral-cool or subtle olive "
            "undertones beautifully."
        ),
        "targets": {
            "temp": -0.35,
            "depth": 0.48,
            "chroma": 0.14,
            "contrast": 0.26,
            "olive_affinity": 0.75,
        },
        "summary_traits": {
            "undertone": "Neutral-Cool (Olive-friendly)",
            "depth": "Medium",
            "chroma": "Soft/Muted",
            "contrast": "Low to Medium",
        },
        "palette": [
            {"name": "Dusty Mauve", "hex": "#9E7E8B", "role": "Signature"},
            {"name": "Muted Sage", "hex": "#8BA498", "role": "Signature"},
            {"name": "Smoky Blue", "hex": "#6C8294", "role": "Everyday"},
            {"name": "Heathered Rose", "hex": "#BA8C96", "role": "Accent"},
            {"name": "Soft Eucalyptus", "hex": "#769993", "role": "Everyday"},
            {"name": "Dusty Plum", "hex": "#7D6277", "role": "Statement"},
            {"name": "Greyed Lavender", "hex": "#9D91AD", "role": "Accent"},
            {"name": "Muted Teal", "hex": "#5E8689", "role": "Statement"},
            {"name": "Antique Pink", "hex": "#C9A1A8", "role": "Everyday"},
            {"name": "Blue Spruce", "hex": "#58767D", "role": "Everyday"},
        ],
        "neutrals": [
            {"name": "Oatmeal Stone", "hex": "#DED6CE"},
            {"name": "Mushroom Taupe", "hex": "#998E88"},
            {"name": "Heathered Grey", "hex": "#9FA4A8"},
            {"name": "Soft Slate", "hex": "#5E6870"},
            {"name": "Muted Navy", "hex": "#3E4E63"},
        ],
        "avoid_colors": [
            {"name": "Neon Yellow", "hex": "#E7FF2B", "reason": "Far too bright and jarring against muted harmony."},
            {"name": "Stark Black", "hex": "#121212", "reason": "Try muted navy or soft slate for a softer frame."},
            {"name": "Bright Orange", "hex": "#F56C20", "reason": "Overpowers delicate muted undertones."},
        ],
        "metals": {
            "recommended": [
                {"name": "Brushed Silver", "hex": "#BFC4C9"},
                {"name": "Pewter", "hex": "#979BA1"},
                {"name": "Muted Rose Gold", "hex": "#C9A3A0"},
            ],
            "avoid": ["High-Shine Yellow Gold", "Bright Neon-Gold Plating"],
            "explanation": (
                "Softly brushed, satin-finish cool-neutral metals echo muted "
                "depth instead of creating flashy glare."
            ),
        },
        "makeup": {
            "lipstick": [
                {"name": "Muted Rose Nude", "hex": "#B4808A"},
                {"name": "Dusty Mauve", "hex": "#9D6E7B"},
                {"name": "Soft Fig", "hex": "#8F5F6A"},
            ],
            "blush": [
                {"name": "Muted Rose", "hex": "#C7969F"},
                {"name": "Soft Mauve Blush", "hex": "#B68894"},
            ],
            "eyeshadow": [
                {"name": "Heather Taupe", "hex": "#94888C"},
                {"name": "Soft Sage Mist", "hex": "#8E9C94"},
                {"name": "Smoky Cocoa Mauve", "hex": "#6E5B62"},
            ],
            "eyeliner_mascara": "Soft grey-brown, taupe-plum, or muted charcoal liner.",
            "finish": "Velvet matte, diffused satin, and softly blended edges.",
            "explanation": (
                "Muted rose, mauve, and taupe tones preserve subtle harmony "
                "without looking overly bold, orange, or stark."
            ),
        },
        "hair_colors": {
            "directions": [
                {"name": "Mushroom Brown", "hex": "#7D7069", "note": "Iconic Soft Summer balance."},
                {"name": "Soft Ash Brunette", "hex": "#5E524D", "note": "Quiet, diffused coolness."},
                {"name": "Brondie Beige", "hex": "#9D8B7B", "note": "Gentle highlights without stark stripes."},
                {"name": "Smoky Taupe Blonde", "hex": "#A89B90", "note": "Natural, muted softness."},
            ],
            "explanation": (
                "Diffused, low-contrast neutral-ash shades avoid brassiness "
                "and mirror the softness of your features."
            ),
        },
        "outfit_pairings": [
            "Muted Sage blouse + Oatmeal Stone trousers + Brushed Silver accents",
            "Dusty Mauve knit + Muted Navy pants + taupe boots",
            "Smoky Blue dress + Mushroom Taupe cardigan + Pewter jewelry",
        ],
    },
    {
        "id": "soft_autumn",
        "name": "Soft Autumn",
        "family": "Autumn",
        "secondary_influence": "Summer",
        "tagline": "Earthy, gentle, and warmly muted.",
        "description": (
            "Soft Autumn blends subtle warmth with smoky, velvet softness. "
            "Sage, muted terracotta, warm taupe, and soft olive feel grounded "
            "and effortlessly polished—especially on neutral-warm or olive skin."
        ),
        "why_it_works": (
            "Muted, gently warm earth tones complement medium, blended contrast "
            "without looking neon, icy, or overly heavy."
        ),
        "targets": {
            "temp": 0.35,
            "depth": 0.52,
            "chroma": 0.14,
            "contrast": 0.28,
            "olive_affinity": 0.85,
        },
        "summary_traits": {
            "undertone": "Neutral-Warm (Strong Olive Match)",
            "depth": "Medium",
            "chroma": "Soft/Muted",
            "contrast": "Low to Medium",
        },
        "palette": [
            {"name": "Soft Olive", "hex": "#7E835C", "role": "Signature"},
            {"name": "Muted Terracotta", "hex": "#C28067", "role": "Signature"},
            {"name": "Warm Sage", "hex": "#8F9E84", "role": "Everyday"},
            {"name": "Dusty Peach", "hex": "#DAA389", "role": "Everyday"},
            {"name": "Soft Teal", "hex": "#5E8C88", "role": "Accent"},
            {"name": "Antique Gold", "hex": "#C09F5E", "role": "Accent"},
            {"name": "Muted Salmon", "hex": "#C98578", "role": "Accent"},
            {"name": "Moss Green", "hex": "#6E7F58", "role": "Statement"},
            {"name": "Spiced Rose", "hex": "#B47A76", "role": "Statement"},
            {"name": "Warm Slate Teal", "hex": "#537574", "role": "Everyday"},
        ],
        "neutrals": [
            {"name": "Oat Cream", "hex": "#ECE3D3"},
            {"name": "Warm Greige", "hex": "#ABA095"},
            {"name": "Muted Camel", "hex": "#B89A78"},
            {"name": "Soft Espresso", "hex": "#5E4B3E"},
            {"name": "Warm Khaki", "hex": "#9C9275"},
        ],
        "avoid_colors": [
            {"name": "Electric Fuchsia", "hex": "#E31B8E", "reason": "Too bright and cool for softly warm depth."},
            {"name": "Icy White", "hex": "#F8FBFF", "reason": "Too stark; choose oat cream instead."},
            {"name": "Jet Black", "hex": "#0F0F0F", "reason": "Swap for soft espresso or warm charcoal."},
        ],
        "metals": {
            "recommended": [
                {"name": "Brushed Gold", "hex": "#CBB074"},
                {"name": "Antique Brass", "hex": "#B39256"},
                {"name": "Soft Rose Gold", "hex": "#CD9E8D"},
            ],
            "avoid": ["High-Shine Icy Silver", "Mirror Chrome"],
            "explanation": (
                "Matte or brushed warm metals blend softly with muted warmth "
                "and flatter neutral-olive skin without harsh contrast."
            ),
        },
        "makeup": {
            "lipstick": [
                {"name": "Warm Nude Terracotta", "hex": "#B57863"},
                {"name": "Spiced Rose Nude", "hex": "#AE746E"},
                {"name": "Soft Peach Brown", "hex": "#BD836B"},
            ],
            "blush": [
                {"name": "Muted Peach", "hex": "#D89A82"},
                {"name": "Warm Dusty Rose", "hex": "#C88E84"},
            ],
            "eyeshadow": [
                {"name": "Soft Bronze Taupe", "hex": "#9A7E66"},
                {"name": "Muted Olive Moss", "hex": "#7D7B59"},
                {"name": "Warm Cream Satin", "hex": "#E6D5BE"},
            ],
            "eyeliner_mascara": "Warm brown, bronze-olive, or soft espresso liner.",
            "finish": "Soft satin, suede matte, and natural skin-like glow.",
            "explanation": (
                "Desaturated peach, terracotta, and moss tones mimic nature's "
                "softest earth palette and keep features softly defined."
            ),
        },
        "hair_colors": {
            "directions": [
                {"name": "Soft Golden Brown", "hex": "#7A5B42", "note": "Natural earthy warmth."},
                {"name": "Toasted Almond", "hex": "#917056", "note": "Gentle dimension with low contrast."},
                {"name": "Warm Mushroom Blonde", "hex": "#A69079", "note": "Subtle neutral-warm lift."},
                {"name": "Muted Auburn Brown", "hex": "#7D4E38", "note": "Adds gentle spiced warmth."},
            ],
            "explanation": (
                "Blended caramel, almond, and soft golden-brown tones honor "
                "low-contrast earthy warmth."
            ),
        },
        "outfit_pairings": [
            "Soft Olive utility shirt + Oat Cream trousers + Brushed Gold hoops",
            "Muted Terracotta knit + Warm Greige pants + Soft Espresso loafers",
            "Warm Sage dress + Muted Camel trench + Antique Brass pendant",
        ],
    },
    {
        "id": "warm_autumn",
        "name": "Warm Autumn",
        "family": "Autumn",
        "secondary_influence": "Spring",
        "tagline": "Rich, spiced, and golden-hearted.",
        "description": (
            "Warm Autumn radiates unmistakable golden-earth richness. "
            "Cinnamon, rust, ochre, olive green, and warm bronze capture the "
            "glow of late afternoon harvest light."
        ),
        "why_it_works": (
            "Deep golden warmth is the anchor of your palette. Rich, spicy "
            "shades harmonize seamlessly with warm undertones and medium depth."
        ),
        "targets": {
            "temp": 0.92,
            "depth": 0.60,
            "chroma": 0.42,
            "contrast": 0.52,
            "olive_affinity": 0.55,
        },
        "summary_traits": {
            "undertone": "Warm (Golden/Rich)",
            "depth": "Medium",
            "chroma": "Soft/Muted to Rich",
            "contrast": "Medium",
        },
        "palette": [
            {"name": "Rust Terracotta", "hex": "#B85535", "role": "Signature"},
            {"name": "Mustard Ochre", "hex": "#C89328", "role": "Signature"},
            {"name": "Rich Olive", "hex": "#5E6B32", "role": "Everyday"},
            {"name": "Burnt Sienna", "hex": "#A64F2E", "role": "Statement"},
            {"name": "Warm Pumpkin", "hex": "#CF6E33", "role": "Accent"},
            {"name": "Forest Moss", "hex": "#45633A", "role": "Everyday"},
            {"name": "Spiced Amber", "hex": "#BC7A36", "role": "Accent"},
            {"name": "Deep Teal", "hex": "#286D6E", "role": "Statement"},
            {"name": "Warm Brick", "hex": "#9E3E31", "role": "Statement"},
            {"name": "Golden Khaki", "hex": "#9B8A4E", "role": "Everyday"},
        ],
        "neutrals": [
            {"name": "Warm Ecru", "hex": "#F1E6D0"},
            {"name": "Golden Camel", "hex": "#B9884B"},
            {"name": "Rich Cognac", "hex": "#8B4E2D"},
            {"name": "Dark Chocolate", "hex": "#452A1D"},
            {"name": "Warm Bronze Grey", "hex": "#6E6254"},
        ],
        "avoid_colors": [
            {"name": "Icy Pastel Pink", "hex": "#F2D4E4", "reason": "Too cool and chalky next to rich golden warmth."},
            {"name": "Cool Cobalt", "hex": "#1B4DB5", "reason": "Stark blue clashes with earthy golden tones."},
            {"name": "Cool Charcoal", "hex": "#454A52", "reason": "Try dark chocolate or bronze grey instead."},
        ],
        "metals": {
            "recommended": [
                {"name": "Rich Yellow Gold", "hex": "#C9963A"},
                {"name": "Antique Copper", "hex": "#B46A42"},
                {"name": "Burnished Bronze", "hex": "#9C703B"},
            ],
            "avoid": ["Sterling Silver", "Platinum", "Icy Chrome"],
            "explanation": (
                "Deep yellow gold, copper, and bronze mirror spicy autumn "
                "warmth with a natural sunlit glow."
            ),
        },
        "makeup": {
            "lipstick": [
                {"name": "Terracotta Brick", "hex": "#AE4F3A"},
                {"name": "Cinnamon Spice", "hex": "#9E5C43"},
                {"name": "Warm Caramel Rose", "hex": "#B56E55"},
            ],
            "blush": [
                {"name": "Toasted Apricot", "hex": "#CF7C58"},
                {"name": "Warm Terracotta", "hex": "#BA6D52"},
            ],
            "eyeshadow": [
                {"name": "Burnished Bronze", "hex": "#96613A"},
                {"name": "Warm Copper", "hex": "#B5653B"},
                {"name": "Golden Ochre", "hex": "#BA8C3D"},
            ],
            "eyeliner_mascara": "Rich chocolate brown or deep bronze eyeliner and warm brown-black mascara.",
            "finish": "Satin, velvety, softly golden shimmer.",
            "explanation": (
                "Cinnamon, bronze, and brick shades bring warmth straight to the "
                "center of the face without turning chalky or cool."
            ),
        },
        "hair_colors": {
            "directions": [
                {"name": "Rich Auburn", "hex": "#8A3F25", "note": "Iconic Warm Autumn radiance."},
                {"name": "Honey Chestnut", "hex": "#7E4B2D", "note": "Deep golden-brown shine."},
                {"name": "Warm Copper Brown", "hex": "#964E2E", "note": "Lively spicy dimension."},
                {"name": "Dark Caramel", "hex": "#6B4229", "note": "Rich warmth for deeper bases."},
            ],
            "explanation": (
                "Golden, copper, and auburn pigments match warm-earth tones "
                "and keep skin glowing."
            ),
        },
        "outfit_pairings": [
            "Rust Terracotta sweater + Dark Chocolate trousers + Rich Yellow Gold hoops",
            "Rich Olive shirt + Warm Ecru wide-leg pants + Rich Cognac belt",
            "Deep Teal midi dress + Burnished Bronze jewelry and tan boots",
        ],
    },
    {
        "id": "deep_autumn",
        "name": "Deep Autumn",
        "family": "Autumn",
        "secondary_influence": "Winter",
        "tagline": "Velvety, opulent, and richly grounded.",
        "description": (
            "Deep Autumn balances rich, dramatic depth with warm-neutral "
            "earthiness. Espresso, burgundy-rust, deep forest, teal, and antique "
            "gold create striking, warm sophistication—and flatter olive tones beautifully."
        ),
        "why_it_works": (
            "Depth is your strongest harmonic feature alongside warmth. Rich, "
            "dark shades support your contrast without appearing icy or stark."
        ),
        "targets": {
            "temp": 0.50,
            "depth": 0.85,
            "chroma": 0.46,
            "contrast": 0.76,
            "olive_affinity": 0.82,
        },
        "summary_traits": {
            "undertone": "Neutral-Warm (Deep & Olive-friendly)",
            "depth": "Deep",
            "chroma": "Medium-Rich",
            "contrast": "Medium to High",
        },
        "palette": [
            {"name": "Deep Burgundy Rust", "hex": "#7B2D26", "role": "Signature"},
            {"name": "Forest Emerald", "hex": "#1F4F3F", "role": "Signature"},
            {"name": "Petrol Teal", "hex": "#1E5B63", "role": "Statement"},
            {"name": "Dark Olive", "hex": "#4B542D", "role": "Everyday"},
            {"name": "Spiced Plum", "hex": "#663442", "role": "Accent"},
            {"name": "Warm Crimson", "hex": "#9E2A2B", "role": "Statement"},
            {"name": "Burnt Amber", "hex": "#A86125", "role": "Accent"},
            {"name": "Antique Mustard", "hex": "#AD8024", "role": "Accent"},
            {"name": "Deep Terracotta", "hex": "#8F422B", "role": "Everyday"},
            {"name": "Aubergine Brown", "hex": "#4D2C34", "role": "Statement"},
        ],
        "neutrals": [
            {"name": "Warm Ivory", "hex": "#EFE7D6"},
            {"name": "Dark Espresso", "hex": "#2D1D16"},
            {"name": "Warm Charcoal", "hex": "#3A3532"},
            {"name": "Deep Cognac", "hex": "#6E3A20"},
            {"name": "Dark Warm Navy", "hex": "#223042"},
        ],
        "avoid_colors": [
            {"name": "Pale Pastel Baby Blue", "hex": "#C8E0F0", "reason": "Too light and frosty; can wash out deep features."},
            {"name": "Muted Dusty Pink", "hex": "#D8B9C1", "reason": "Lacks the depth your coloring carries effortlessly."},
            {"name": "Neon Lime", "hex": "#A9F53A", "reason": "Too harsh and electric next to velvety richness."},
        ],
        "metals": {
            "recommended": [
                {"name": "Deep Antique Gold", "hex": "#B88934"},
                {"name": "Rich Bronze", "hex": "#8C6233"},
                {"name": "Burnished Copper", "hex": "#A25838"},
            ],
            "avoid": ["Pale Icy Silver", "Frosted White Gold"],
            "explanation": (
                "Richer, deeper warm metals match your high depth without "
                "looking washed-out or frosty."
            ),
        },
        "makeup": {
            "lipstick": [
                {"name": "Deep Brick Red", "hex": "#8B2B29"},
                {"name": "Rich Mocha Berry", "hex": "#7D423E"},
                {"name": "Roasted Terracotta", "hex": "#924535"},
            ],
            "blush": [
                {"name": "Deep Spiced Rose", "hex": "#A85E58"},
                {"name": "Warm Terracotta Plum", "hex": "#965349"},
            ],
            "eyeshadow": [
                {"name": "Dark Espresso", "hex": "#3C271F"},
                {"name": "Antique Bronze", "hex": "#885E37"},
                {"name": "Deep Forest Gold", "hex": "#4B5232"},
            ],
            "eyeliner_mascara": "Rich espresso-black or deep bronze-black liner and full dark mascara.",
            "finish": "Velvet matte, rich satin, and subtle metallic bronze glow.",
            "explanation": (
                "Deep brick, espresso, and antique bronze shades mirror rich "
                "depth and balanced warmth without turning neon or ashy."
            ),
        },
        "hair_colors": {
            "directions": [
                {"name": "Espresso Brown", "hex": "#2B1C16", "note": "Sculpts and flatters deep contrast."},
                {"name": "Dark Chocolate", "hex": "#3F261B", "note": "Soft warmth with luxurious depth."},
                {"name": "Mahogany Auburn", "hex": "#5C2A21", "note": "Rich red-brown warmth."},
                {"name": "Warm Caramel Balayage", "hex": "#8A5A36", "note": "Subtle dimension against dark base."},
            ],
            "explanation": (
                "Deep espresso, chocolate, and mahogany shades honor dark depth "
                "and rich contrast without appearing flat."
            ),
        },
        "outfit_pairings": [
            "Dark Espresso turtleneck + Warm Ivory trousers + Deep Antique Gold cuffs",
            "Forest Emerald blouse + Dark Warm Navy pants + bronze belt",
            "Deep Burgundy Rust dress + Warm Charcoal coat",
        ],
    },
    {
        "id": "deep_winter",
        "name": "Deep Winter",
        "family": "Winter",
        "secondary_influence": "Autumn",
        "tagline": "Dramatic, sleek, and jewel-toned.",
        "description": (
            "Deep Winter pairs commanding depth with cool-neutral clarity. "
            "Ink black, crisp ivory-white, burgundy plum, emerald, and deep "
            "sapphire shine with dramatic polish—often flattering olive undertones too."
        ),
        "why_it_works": (
            "Strong depth and clear contrast anchor your coloring. Deep, crisp "
            "jewel tones echo that natural intensity effortlessly."
        ),
        "targets": {
            "temp": -0.50,
            "depth": 0.88,
            "chroma": 0.72,
            "contrast": 0.90,
            "olive_affinity": 0.80,
        },
        "summary_traits": {
            "undertone": "Neutral-Cool (Deep & Olive-friendly)",
            "depth": "Deep",
            "chroma": "Bright/Clear (Rich)",
            "contrast": "High",
        },
        "palette": [
            {"name": "Deep Sapphire", "hex": "#1B3B73", "role": "Signature"},
            {"name": "Emerald Jewel", "hex": "#0E5A46", "role": "Signature"},
            {"name": "Black Cherry", "hex": "#5B1932", "role": "Statement"},
            {"name": "Royal Plum", "hex": "#50245C", "role": "Statement"},
            {"name": "True Ruby", "hex": "#9E1B32", "role": "Statement"},
            {"name": "Deep Pine", "hex": "#14453D", "role": "Everyday"},
            {"name": "Midnight Teal", "hex": "#104E5B", "role": "Accent"},
            {"name": "Berry Magenta", "hex": "#99255C", "role": "Accent"},
            {"name": "Dark Indigo", "hex": "#25295E", "role": "Everyday"},
            {"name": "Cool Crimson", "hex": "#B51E3A", "role": "Accent"},
        ],
        "neutrals": [
            {"name": "Crisp Soft White", "hex": "#F7F7F5"},
            {"name": "Jet Black", "hex": "#141416"},
            {"name": "Deep Charcoal", "hex": "#303338"},
            {"name": "Midnight Navy", "hex": "#18223A"},
            {"name": "Cool Espresso", "hex": "#2E2326"},
        ],
        "avoid_colors": [
            {"name": "Warm Orange", "hex": "#DE6B28", "reason": "Clashes sharply with cool jewel clarity."},
            {"name": "Pale Beige", "hex": "#DDD1BE", "reason": "Too light and muted next to high contrast."},
            {"name": "Dusty Peach", "hex": "#E2B59F", "reason": "Soft warm tone flattens dramatic depth."},
        ],
        "metals": {
            "recommended": [
                {"name": "Polished Silver", "hex": "#C9CFD6"},
                {"name": "White Gold", "hex": "#DFE3E8"},
                {"name": "Antique Silver / Light Gold", "hex": "#BEB8AA"},
            ],
            "avoid": ["Warm Copper", "Yellowish Brass"],
            "explanation": (
                "Cool, sleek silver and white gold shine best—and because Deep "
                "Winter borders Autumn, subtle champagne/muted gold can work too."
            ),
        },
        "makeup": {
            "lipstick": [
                {"name": "True Ruby Red", "hex": "#9B1D33"},
                {"name": "Deep Plum Berry", "hex": "#6E2646"},
                {"name": "Cool Dark Rose", "hex": "#8B3B52"},
            ],
            "blush": [
                {"name": "Cool Berry Flush", "hex": "#A84E68"},
                {"name": "Deep Plum Rose", "hex": "#93475E"},
            ],
            "eyeshadow": [
                {"name": "Charcoal Slate", "hex": "#3C3E47"},
                {"name": "Deep Aubergine", "hex": "#4E2B42"},
                {"name": "Icy Pewter", "hex": "#9EA2AB"},
            ],
            "eyeliner_mascara": "Crisp jet black or deep charcoal liner and lengthening black mascara.",
            "finish": "Sleek satin or velvet matte with crisp definition.",
            "explanation": (
                "Rich berry, ruby, and charcoal shades match high-contrast depth "
                "so features remain poised and luminous."
            ),
        },
        "hair_colors": {
            "directions": [
                {"name": "Blue-Black", "hex": "#181920", "note": "Amplifies dramatic contrast."},
                {"name": "Neutral Dark Espresso", "hex": "#28201E", "note": "Rich sleek framing."},
                {"name": "Cool Darkest Brown", "hex": "#332928", "note": "Deep depth without redness."},
                {"name": "Deep Plum Tint", "hex": "#3B1E2C", "note": "Subtle jewel sheen in sunlight."},
            ],
            "explanation": (
                "Very dark neutral-to-cool shades anchor Deep Winter contrast "
                "without brassy or honey-toned distractions."
            ),
        },
        "outfit_pairings": [
            "Crisp Soft White shirt + Jet Black tailored trousers + True Ruby lip",
            "Emerald Jewel blazer + Midnight Navy knit + Polished Silver earrings",
            "Black Cherry dress + Deep Charcoal coat + sleek black boots",
        ],
    },
    {
        "id": "cool_winter",
        "name": "Cool Winter",
        "family": "Winter",
        "secondary_influence": "Summer",
        "tagline": "Crystalline, sharp, and undeniably cool.",
        "description": (
            "Cool Winter showcases crisp, high-contrast coolness. Pure white, "
            "blue-red, royal blue, icy pink, and sterling silver create a "
            "striking, razor-sharp editorial aesthetic."
        ),
        "why_it_works": (
            "Cool blue undertones combined with high contrast allow you to "
            "wear pure, icy, and jewel-clear colors with zero visual clutter."
        ),
        "targets": {
            "temp": -0.92,
            "depth": 0.68,
            "chroma": 0.74,
            "contrast": 0.82,
            "olive_affinity": 0.55,
        },
        "summary_traits": {
            "undertone": "Cool (Crisp Blue)",
            "depth": "Medium to Deep",
            "chroma": "Bright/Clear",
            "contrast": "High",
        },
        "palette": [
            {"name": "Royal Blue", "hex": "#1A4BA6", "role": "Signature"},
            {"name": "Cool True Red", "hex": "#C81D3A", "role": "Signature"},
            {"name": "Magenta Berry", "hex": "#B52472", "role": "Statement"},
            {"name": "Emerald Cool", "hex": "#0B7A62", "role": "Statement"},
            {"name": "Icy Lavender", "hex": "#D4D2F0", "role": "Accent"},
            {"name": "Icy Pink", "hex": "#F0D1E2", "role": "Accent"},
            {"name": "Violet Jewel", "hex": "#5E2B97", "role": "Statement"},
            {"name": "Cool Fuchsia", "hex": "#C41E77", "role": "Accent"},
            {"name": "Teal Ice", "hex": "#0D7B8E", "role": "Everyday"},
            {"name": "Cranberry", "hex": "#9E1F47", "role": "Everyday"},
        ],
        "neutrals": [
            {"name": "Pure Optic White", "hex": "#FFFFFF"},
            {"name": "Jet Black", "hex": "#101012"},
            {"name": "Cool Charcoal", "hex": "#3B424D"},
            {"name": "Cool Navy", "hex": "#162A4D"},
            {"name": "Icy Silver Grey", "hex": "#BFC7D1"},
        ],
        "avoid_colors": [
            {"name": "Warm Mustard", "hex": "#C49524", "reason": "Strongly yellow; clashes directly with icy coolness."},
            {"name": "Terracotta Rust", "hex": "#BC5E3A", "reason": "Warm orange tones look discordant."},
            {"name": "Golden Beige", "hex": "#D1B88E", "reason": "Swap for icy grey or pure white."},
        ],
        "metals": {
            "recommended": [
                {"name": "Sterling Silver", "hex": "#CDD3DA"},
                {"name": "Platinum", "hex": "#D8DCE0"},
                {"name": "White Gold", "hex": "#E6E9ED"},
            ],
            "avoid": ["Yellow Gold", "Brass", "Copper"],
            "explanation": (
                "Unmistakably cool, crisp silver, platinum, and white gold "
                "complement blue-based clarity cleanly."
            ),
        },
        "makeup": {
            "lipstick": [
                {"name": "Blue-Based True Red", "hex": "#C41E3A"},
                {"name": "Cool Fuchsia Berry", "hex": "#B8296B"},
                {"name": "Icy Mauve Pink", "hex": "#BC6E91"},
            ],
            "blush": [
                {"name": "Cool Pink", "hex": "#D97B9F"},
                {"name": "Berry Rose", "hex": "#C26087"},
            ],
            "eyeshadow": [
                {"name": "Silver Quartz", "hex": "#C6CCD6"},
                {"name": "Cool Slate", "hex": "#535A6B"},
                {"name": "Smoky Violet", "hex": "#664E7C"},
            ],
            "eyeliner_mascara": "Crisp jet black eyeliner and high-contrast black mascara.",
            "finish": "Clean satin, crisp matte lip, or icy pearl sheen.",
            "explanation": (
                "Zero-warmth berry, blue-red, and silver-slate tones keep "
                "cool contrast razor-sharp and luminous."
            ),
        },
        "hair_colors": {
            "directions": [
                {"name": "Jet Blue-Black", "hex": "#161820", "note": "Iconic crisp Cool Winter contrast."},
                {"name": "Cool Dark Ash Brown", "hex": "#352E30", "note": "Zero red or brass warmth."},
                {"name": "Icy Silver", "hex": "#BFC4CC", "note": "Stunning natural silver embrace."},
                {"name": "Dark Espresso Ash", "hex": "#2B2526", "note": "Sleek cool definition."},
            ],
            "explanation": (
                "Pure ash, blue-black, or icy silver hair tones maintain "
                "Cool Winter crispness without muddy golden cast."
            ),
        },
        "outfit_pairings": [
            "Pure Optic White crisp shirt + Jet Black trousers + Royal Blue coat",
            "Cool True Red dress + Sterling Silver jewelry + black heels",
            "Icy Lavender knit + Cool Charcoal skirt + crisp white sneakers",
        ],
    },
    {
        "id": "bright_winter",
        "name": "Bright Winter",
        "family": "Winter",
        "secondary_influence": "Spring",
        "tagline": "Electric, crisp, and high-contrast.",
        "description": (
            "Bright Winter merges maximum clarity with dramatic contrast on a "
            "cool-neutral canvas. Vivid jewel tones paired with black and pure "
            "white look effortlessly modern and radiant."
        ),
        "why_it_works": (
            "Your features carry vivid saturation and sharp contrast. Pure, "
            "unmuted hues light up your face where dusty shades would fall flat."
        ),
        "targets": {
            "temp": -0.42,
            "depth": 0.58,
            "chroma": 0.95,
            "contrast": 0.94,
            "olive_affinity": 0.30,
        },
        "summary_traits": {
            "undertone": "Neutral-Cool (High Clarity)",
            "depth": "Medium to Deep",
            "chroma": "Bright/Clear (Vivid)",
            "contrast": "High",
        },
        "palette": [
            {"name": "Electric Fuchsia", "hex": "#E01B84", "role": "Signature"},
            {"name": "Cobalt Blue", "hex": "#0047AB", "role": "Signature"},
            {"name": "Vivid Emerald", "hex": "#009E6B", "role": "Statement"},
            {"name": "Laser Cyan", "hex": "#00A6D6", "role": "Accent"},
            {"name": "True Scarlet", "hex": "#DB1F36", "role": "Statement"},
            {"name": "Clear Violet", "hex": "#7132B8", "role": "Accent"},
            {"name": "Icy Lemon", "hex": "#F7F36A", "role": "Accent"},
            {"name": "Shocking Coral Pink", "hex": "#F03E73", "role": "Statement"},
            {"name": "Crisp Turquoise", "hex": "#00B5AD", "role": "Everyday"},
            {"name": "Berry Crush", "hex": "#B21E69", "role": "Everyday"},
        ],
        "neutrals": [
            {"name": "Pure Optic White", "hex": "#FFFFFF"},
            {"name": "True Black", "hex": "#0D0D0F"},
            {"name": "Crisp Charcoal", "hex": "#363A40"},
            {"name": "Bright Dark Navy", "hex": "#122449"},
            {"name": "Cool Stone White", "hex": "#EAECEF"},
        ],
        "avoid_colors": [
            {"name": "Muted Taupe", "hex": "#9E9087", "reason": "Too dusty and blended for vivid contrast."},
            {"name": "Soft Olive", "hex": "#7B7F5C", "reason": "Muddies high-clarity vibrancy."},
            {"name": "Dusty Beige", "hex": "#C8B8A2", "reason": "Swap for optic white or crisp charcoal."},
        ],
        "metals": {
            "recommended": [
                {"name": "High-Shine Silver", "hex": "#D5DBE2"},
                {"name": "White Gold", "hex": "#E7EBEE"},
                {"name": "Polished Platinum", "hex": "#D0D4D8"},
            ],
            "avoid": ["Matte Antiqued Bronze", "Dull Brushed Brass"],
            "explanation": (
                "High-polish bright metals match electric clarity and crisp "
                "high-contrast styling."
            ),
        },
        "makeup": {
            "lipstick": [
                {"name": "Vivid Fuchsia", "hex": "#D9267B"},
                {"name": "Clear True Red", "hex": "#D62238"},
                {"name": "Bright Berry Gloss", "hex": "#B9286B"},
            ],
            "blush": [
                {"name": "Cool Bright Pink", "hex": "#E56393"},
                {"name": "Crisp Berry Pop", "hex": "#CE4E7C"},
            ],
            "eyeshadow": [
                {"name": "Pure Pearl White", "hex": "#F2F4F8"},
                {"name": "Steel Silver", "hex": "#98A1B0"},
                {"name": "Electric Plum", "hex": "#5C2F7C"},
            ],
            "eyeliner_mascara": "Crisp black winged or tightline eyeliner and bold black mascara.",
            "finish": "Clean glossy lips, crisp definition, high-shine highlights.",
            "explanation": (
                "Clean, vibrant pigments stand up to high contrast and clarity, "
                "keeping the face bright and fresh."
            ),
        },
        "hair_colors": {
            "directions": [
                {"name": "Glossy Jet Black", "hex": "#121318", "note": "Delivers iconic crisp contrast."},
                {"name": "Dark Espresso Shine", "hex": "#241D1D", "note": "Polished depth with cool neutrality."},
                {"name": "Cool Dark Brown", "hex": "#34292A", "note": "Sleek, zero-brass framing."},
                {"name": "Platinum Ice Blonde", "hex": "#E5E7EB", "note": "High-contrast option for light bases."},
            ],
            "explanation": (
                "High-gloss, high-contrast hair shades mirror vivid clarity "
                "far better than muted, dusty balayage."
            ),
        },
        "outfit_pairings": [
            "Pure Optic White blouse + True Black trousers + Electric Fuchsia lip or heel",
            "Cobalt Blue blazer + Crisp Charcoal knit + High-Shine Silver hoops",
            "Vivid Emerald dress + True Black structured bag and sleek shoes",
        ],
    },
]

SEASON_BY_ID = {season["id"]: season for season in SEASON_PROFILES}


def get_enriched_season_profiles() -> list[dict]:
    """
    Merge the Excel workbook's Season_Palette_Reference swatches into each of
    the 12 seasonal profiles. Falls back gracefully if the sheet is unavailable.
    """
    try:
        from dataset_loader import (
            get_season_palette_reference_map,
            normalize_season_subtype,
        )
        ref_map = get_season_palette_reference_map()
    except Exception:
        ref_map = {}

    enriched: list[dict] = []
    for season in SEASON_PROFILES:
        key = " ".join(season["name"].lower().split())
        ref_entry = ref_map.get(key)
        ref_swatches = ref_entry["swatches"] if ref_entry else []
        ref_status = ref_entry["status"] if ref_entry else "Curated styling palette"

        enriched.append({
            **season,
            "reference_swatches": ref_swatches,
            "palette_status": ref_status,
            "palette_source": (
                "Season_Palette_Reference (celebrity_measurements_expanded_demo.xlsx)"
                if ref_swatches
                else "Built-in fallback reference"
            ),
            "is_illustrative": True,
        })
    return enriched
