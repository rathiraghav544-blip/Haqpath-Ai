
SCHEME_CATEGORIES = [
    "Education",
    "Agriculture",
    "Health",
    "Housing",
    "Employment",
    "Women and Child Development",
    "Social Welfare",
    "Business and Entrepreneurship",
    "Skill Development",
    "Financial Inclusion",
    "Pension",
    "Food and Nutrition",
    "Energy",
    "Rural Development",
    "Other"
]


SCHEMES = [
    {
        "id": "PMAY-U-2.0",
        "name": "Pradhan Mantri Awas Yojana - Urban 2.0",
        "category": "Housing",
        "level": "Central Government",
        "description": "A government housing scheme supporting eligible urban households to construct, purchase or rent affordable houses.",
        "eligibility": {
            "area": "Urban",
            "income_categories": {
                "EWS": "Up to ₹3 lakh annually",
                "LIG": "₹3 lakh to ₹6 lakh annually",
                "MIG": "₹6 lakh to ₹9 lakh annually"
            },
            "previous_housing_benefit": {
                "lookback_years": 20,
                "required": True
            },
            "conditions": [
                "Family should not own a pucca house anywhere in India.",
                "Previous housing scheme benefits during the last 20 years may make the family ineligible."
            ]
        },
        "benefits": [
            "Housing assistance under applicable scheme components.",
            "Financial assistance depends on the selected component and eligibility."
        ],
        "documents": [
            "Aadhaar details",
            "Income proof",
            "Bank account details",
            "Other documents required by the selected component"
        ],
        "official_url": "https://pmay-urban.gov.in/",
        "guidelines_url": "https://pmay-urban.gov.in/pmay-u-2.0-guidelines",
        "source": "Ministry of Housing and Urban Affairs",
        "last_verified": "2026-11-28",
        "verification_status": "Official guidelines checked"
    }
]

