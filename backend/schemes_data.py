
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
    },
    {
        "id": "PM-USP-CSSS",
        "name": "PM-USP Central Sector Scheme of Scholarship for College and University Students",
        "category": "Education",
        "level": "Central Government",
        "eligibility": {
            "rules": [
                {
                    "field": "occupation",
                    "operator": "equals",
                    "value": "Student",
                    "failure_reason": "This scholarship is intended for students."
                },
                {
                    "field": "education_level",
                    "operator": "equals",
                    "value": "Undergraduate",
                    "failure_reason": "This assessment currently covers undergraduate students."
                },
                {
                    "field": "above_80th_percentile",
                    "operator": "equals",
                    "value": "Yes",
                    "failure_reason": "The student must be above the 80th percentile in the relevant Class 12 board stream."
                },
                {
                    "field": "regular_degree_course",
                    "operator": "equals",
                    "value": "Yes",
                    "failure_reason": "A regular degree course is required; distance and correspondence courses are not eligible."
                },
                {
                    "field": "income",
                    "operator": "range",
                    "min": 0,
                    "max": 450000,
                    "failure_reason": "Annual family income must not exceed ₹4.5 lakh."
                },
                {
                    "field": "receiving_other_scholarship",
                    "operator": "equals",
                    "value": "No",
                    "failure_reason": "Students receiving another scholarship or fee reimbursement are not eligible."
                },
                {
                    "field": "dropped_after_class12",
                    "operator": "equals",
                    "value": "No",
                    "failure_reason": "Students who took a drop after Class 12 are not eligible for a fresh application."
                }
            ]
        },
        "benefits": [
            "Financial assistance towards day-to-day expenses during higher studies."
        ],
        "official_url": "https://scholarships.gov.in/",
        "source": "Ministry of Education, Government of India",
        "verification_status": "Eligibility conditions checked against official 2025-26 FAQ and guidelines"
    }
]

