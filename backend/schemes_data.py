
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
        "id": "PM-KISAN",
        "name": "Pradhan Mantri Kisan Samman Nidhi",
        "category": "Agriculture",
        "level": "Central Government",
        "eligibility": {
            "rules": [
                {
                    "field": "has_cultivable_land",
                    "operator": "equals",
                    "value": "Yes",
                    "missing_values": ["", "Not sure"],
                    "failure_reason": "Cultivable landholding is required."
                },
                {
                    "field": "institutional_landholder",
                    "operator": "equals",
                    "value": "No",
                    "missing_values": ["", "Not sure"],
                    "failure_reason": "Institutional landholders are excluded."
                },
                {
                    "field": "family_has_exclusion_category",
                    "operator": "equals",
                    "value": "No",
                    "missing_values": ["", "Not sure"],
                    "failure_reason": "A family member may fall under PM-KISAN exclusion criteria."
                }
            ]
        },
        "benefits": [
            "Financial assistance of ₹6,000 per year",
            "Paid in three equal installments through DBT"
        ],
        "official_url": "https://pmkisan.gov.in/",
        "source": "Official PM-KISAN Operational Guidelines",
        "verification_status": "Official guidelines checked"
    },
        {
        "id": "PM-JAY",
        "name": "Ayushman Bharat - Pradhan Mantri Jan Arogya Yojana",
        "category": "Health",
        "level": "Central Government",
        "eligibility": {
            "rules": [
                {
                    "field": "pmjay_beneficiary_status",
                    "operator": "equals",
                    "value": "Yes",
                    "missing_values": ["", "Not sure"],
                    "failure_reason": "Beneficiary status is not confirmed."
                }
            ]
        },
        "benefits": [
            "Health coverage up to ₹5 lakh per eligible family per year",
            "Cashless hospitalisation at empanelled hospitals"
        ],
        "official_url": "https://beneficiary.nha.gov.in/",
        "source": "National Health Authority",
        "verification_status": "Beneficiary database verification required"
    },
    {
        "id": "PMAY-URBAN",
        "name": "Pradhan Mantri Awas Yojana - Urban",
        "category": "Housing",
        "level": "Central Government",
        "eligibility": {
            "income_bands": [
                {"name": "EWS", "min": 0, "max": 300000},
                {"name": "LIG", "min": 300001, "max": 600000},
                {"name": "MIG", "min": 600001, "max": 900000}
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

