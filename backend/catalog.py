"""Default categories and seed samples.

Categories are fixed sections. The actual sample items are seeded into the data
store on first run, then managed by the admin (add / edit / delete) at runtime.
"""

CATEGORIES = [
    {"key": "food",   "label": "Food Samples",   "icon": "🍔"},
    {"key": "beauty", "label": "Beauty Samples", "icon": "💄"},
    {"key": "gift",   "label": "Gift Cards",     "icon": "🎁"},
]

CATEGORY_KEYS = {c["key"] for c in CATEGORIES}

# Seed items (used only the first time, when the store has no items yet).
DEFAULT_ITEMS = [
    {"id": "snack-pack",  "category": "food", "title": "Claim Your Snack Pack",     "icon": "🍿", "remaining": 20},
    {"id": "coffee",      "category": "food", "title": "Try New Coffee Flavour",    "icon": "☕", "remaining": 45},
    {"id": "protein-bar", "category": "food", "title": "Free Protein Bar",          "icon": "🍫", "remaining": 21},
    {"id": "cereal",      "category": "food", "title": "Breakfast Cereal Sample",   "icon": "🥣", "remaining": 38},
    {"id": "tea",         "category": "food", "title": "Herbal Tea Variety Pack",   "icon": "🍵", "remaining": 52},

    {"id": "serum",       "category": "beauty", "title": "Free Hydrating Serum",    "icon": "🧴", "remaining": 29},
    {"id": "face-cream",  "category": "beauty", "title": "Trial Size Face Cream",   "icon": "🧴", "remaining": 28},
    {"id": "lipstick",    "category": "beauty", "title": "Claim Your Lipstick Sample", "icon": "💄", "remaining": 15},
    {"id": "shampoo",     "category": "beauty", "title": "Nourishing Shampoo Sachet", "icon": "🧴", "remaining": 41},
    {"id": "mask",        "category": "beauty", "title": "Sheet Face Mask",         "icon": "🧖", "remaining": 47},

    {"id": "amazon-5",    "category": "gift", "title": "£5 Amazon Gift Card Draw",  "icon": "🎁", "remaining": 70},
    {"id": "starbucks",   "category": "gift", "title": "Enter to Win a Starbucks Card", "icon": "🎁", "remaining": 33},
    {"id": "tesco-10",    "category": "gift", "title": "Claim £10 Tesco Voucher",   "icon": "🎟️", "remaining": 20},
    {"id": "spotify",     "category": "gift", "title": "3 Months Spotify Premium",  "icon": "🎵", "remaining": 25},
]
