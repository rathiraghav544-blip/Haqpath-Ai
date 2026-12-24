"""Configured scheme catalogue for Suvidha.

Eligibility rules are screening rules only. Final decisions belong to the
relevant government department and official beneficiary databases.
"""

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
    "Other",
]

SCHEMES = [
    {
        "id": "CM-KAMAL-UP",
        "name": "Chief Minister Karmashil Atmanirbhar Mahila Labh Yojana (CM KAMAL)",
        "category": "Women and Child Development",
        "government": "Uttar Pradesh Government",
        "priority": 300,
        "benefits": (
            "The UMANG government-service listing describes grant assistance of up to ₹20,000 "
            "in two ₹10,000 instalments; the second instalment is conditional on the stated "
            "business-selection, training and bank-approval process. It also describes a separate "
            "optional business-loan facility of ₹5 lakh to ₹10 lakh, subject to bank terms. "
            "A loan is not a grant and must be repaid. The official portal's public description "
            "uses different wording for the assistance, so confirm the latest terms on the portal."
        ),
        "documents": [
            "Aadhaar for e-KYC",
            "UP voter ID / EPIC details, or Form-6 application reference where accepted",
            "Applicant's bank account details for DBT",
            "Other details requested by the official portal during verification",
        ],
        "official_url": "https://cmkamal.up.gov.in/",
        "application_url": "https://cmkamal.up.gov.in/Apply/Aavedan.aspx",
        "verification_note": (
            "Screening fields are based on the official CM-KAMAL application declarations and "
            "the UMANG government-service listing. Public-facing descriptions currently differ "
            "in how the assistance is summarised, so confirm the latest grant/loan terms on the "
            "official portal and government instructions before relying on a specific amount."
        ),
        "eligibility": {
            "rules": [
                {
                    "field": "gender",
                    "operator": "equals",
                    "value": "Female",
                    "weight": 3,
                    "failure_reason": "This scheme is intended for women applicants."
                },
                {
                    "field": "state",
                    "operator": "in",
                    "values": ["Uttar Pradesh", "UP", "Uttar Pradesh (UP)"],
                    "weight": 3,
                    "failure_reason": "The applicant must be a resident of Uttar Pradesh."
                },
                {
                    "field": "age",
                    "operator": "range",
                    "min": 18,
                    "max": 60,
                    "weight": 3,
                    "failure_reason": "The announced age range is 18 to 60 years as of 1 January 2027."
                },
                {
                    "field": "voter_status",
                    "operator": "in",
                    "values": ["Registered", "Form-6 applied"],
                    "weight": 2,
                    "failure_reason": "The official application flow asks for UP voter-list verification or an accepted Form-6 reference."
                },
                {
                    "field": "aadhaar_linked_dbt_account",
                    "operator": "equals",
                    "value": "Yes",
                    "weight": 2,
                    "failure_reason": "An Aadhaar-linked, active DBT bank account in the applicant's own name is required for payment."
                },
                {
                    "field": "applicant_or_spouse_income_tax_payer",
                    "operator": "equals",
                    "value": "No",
                    "weight": 2,
                    "failure_reason": "The official self-declaration excludes applicants or spouses who are income-tax payers."
                },
                {
                    "field": "family_has_government_employee",
                    "operator": "equals",
                    "value": "No",
                    "weight": 2,
                    "failure_reason": "The official self-declaration excludes families with a member employed in the listed government/PSU/local-body services."
                },
                {
                    "field": "applicant_is_government_contract_worker",
                    "operator": "equals",
                    "value": "No",
                    "weight": 1,
                    "failure_reason": "The official application declaration asks the applicant to confirm she is not working in a government department on contract/outsourced/honorarium basis."
                },
                {
                    "field": "elected_public_representative",
                    "operator": "in",
                    "values": ["No", "Yes - Gram Panchayat member"],
                    "weight": 1,
                    "failure_reason": "The declaration excludes elected public representatives, with a stated Gram Panchayat member exception."
                },
                {
                    "field": "another_woman_applied_in_family",
                    "operator": "equals",
                    "value": "No",
                    "weight": 1,
                    "failure_reason": "The scheme listing states that only one woman per family may receive the benefit."
                },
            ]
        },
    },
    {
        "id": "PM-USP-CSSS",
        "name": "PM-USP Central Sector Scheme of Scholarship for College and University Students",
        "category": "Education",
        "government": "Central Government",
        "priority": 9,
        "target_occupations": ["Student"],
        "benefits": (
            "Scholarship assistance for eligible college and university students to support "
            "day-to-day educational expenses. The applicable amount and renewal conditions "
            "must be checked in the current Ministry of Education guidelines."
        ),
        "documents": [
            "Class 12 marksheet",
            "Income certificate",
            "Admission and institution details",
            "Bank account details and documents requested on the National Scholarship Portal",
        ],
        "official_url": "https://scholarships.gov.in/",
        "application_url": "https://scholarships.gov.in/",
        "verification_note": "Configured screening conditions are based on the scheme FAQ/guidelines available for the 2025-26 cycle; check the current cycle notice before applying.",
        "eligibility": {
            "rules": [
                {
                    "field": "occupation",
                    "operator": "equals",
                    "value": "Student",
                    "weight": 3,
                    "failure_reason": "This scholarship is for eligible college and university students."
                },
                {
                    "field": "education_level",
                    "operator": "equals",
                    "value": "Undergraduate",
                    "weight": 2,
                    "failure_reason": "The configured scheme rules apply to undergraduate study."
                },
                {
                    "field": "above_80th_percentile",
                    "operator": "equals",
                    "value": "Yes",
                    "weight": 2,
                    "failure_reason": "The configured rule requires the student to be above the 80th percentile in the relevant Class 12 board examination."
                },
                {
                    "field": "regular_degree_course",
                    "operator": "equals",
                    "value": "Yes",
                    "weight": 2,
                    "failure_reason": "The configured rule requires a regular degree course."
                },
                {
                    "field": "income",
                    "operator": "range",
                    "min": 0,
                    "max": 450000,
                    "weight": 2,
                    "failure_reason": "The configured annual family-income ceiling is ₹4.5 lakh."
                },
                {
                    "field": "receiving_other_scholarship",
                    "operator": "equals",
                    "value": "No",
                    "weight": 1,
                    "failure_reason": "The configured rule does not allow another scholarship/fee reimbursement at the same time."
                },
                {
                    "field": "dropped_after_class12",
                    "operator": "equals",
                    "value": "No",
                    "weight": 1,
                    "failure_reason": "The configured rule requires no discontinuation after Class 12."
                },
            ]
        },
    },
    {
        "id": "PM-KISAN",
        "name": "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
        "category": "Agriculture",
        "government": "Central Government",
        "priority": 8,
        "target_occupations": ["Farmer"],
        "benefits": "₹6,000 per year through Direct Benefit Transfer in three equal instalments, subject to scheme rules and beneficiary verification.",
        "documents": [
            "Aadhaar details",
            "Landholding records as required by the state",
            "Bank account details",
            "Other documents requested during registration/verification",
        ],
        "official_url": "https://pmkisan.gov.in/",
        "application_url": "https://pmkisan.gov.in/",
        "verification_note": "Screening conditions are based on the official PM-KISAN scheme guidelines; land records and exclusion conditions are verified by the relevant authorities.",
        "eligibility": {
            "rules": [
                {
                    "field": "occupation",
                    "operator": "equals",
                    "value": "Farmer",
                    "weight": 2,
                    "failure_reason": "This scheme is for eligible landholding farmer families."
                },
                {
                    "field": "has_cultivable_land",
                    "operator": "equals",
                    "value": "Yes",
                    "weight": 3,
                    "failure_reason": "The farmer family must meet the cultivable-landholding condition."
                },
                {
                    "field": "institutional_landholder",
                    "operator": "equals",
                    "value": "No",
                    "weight": 2,
                    "failure_reason": "Institutional landholders are excluded under the scheme rules."
                },
                {
                    "field": "family_has_exclusion_category",
                    "operator": "equals",
                    "value": "No",
                    "weight": 3,
                    "failure_reason": "The family must not fall under the notified exclusion categories."
                },
            ]
        },
    },
    {
        "id": "PMAY-URBAN-2.0",
        "name": "Pradhan Mantri Awas Yojana - Urban 2.0 (PMAY-U 2.0)",
        "category": "Housing",
        "government": "Central Government",
        "priority": 7,
        "target_areas": ["Urban"],
        "benefits": "Housing assistance under the applicable PMAY-U 2.0 vertical. The amount and form of support depend on the component, household profile and official approval.",
        "documents": [
            "Aadhaar details of family members",
            "Income proof as required by the application channel",
            "Residence and property-related documents",
            "Bank details and declarations required under PMAY-U 2.0",
        ],
        "official_url": "https://pmay-urban.gov.in/",
        "application_url": "https://pmay-urban.gov.in/pmay-u-2.0-guidelines",
        "verification_note": "Income bands and screening conditions should be checked against the latest PMAY-U 2.0 guidelines and the applicable state/ULB process.",
        "income_bands": [
            {"name": "EWS", "min": 0, "max": 300000},
            {"name": "LIG", "min": 300001, "max": 600000},
            {"name": "MIG", "min": 600001, "max": 900000},
        ],
        "eligibility": {
            "rules": [
                {
                    "field": "area",
                    "operator": "equals",
                    "value": "Urban",
                    "weight": 3,
                    "failure_reason": "This entry covers the urban component; rural housing support is handled separately."
                },
                {
                    "field": "income",
                    "operator": "range",
                    "min": 0,
                    "max": 900000,
                    "weight": 2,
                    "failure_reason": "The configured PMAY-U 2.0 screening ceiling is ₹9 lakh annual household income."
                },
                {
                    "field": "owns_pucca_house",
                    "operator": "equals",
                    "value": "No",
                    "weight": 3,
                    "failure_reason": "The household must meet the no-pucca-house condition under the applicable component."
                },
                {
                    "field": "previous_housing_benefit",
                    "operator": "equals",
                    "value": "No",
                    "weight": 2,
                    "failure_reason": "The household must meet the prior-housing-benefit restriction in the applicable guidelines."
                },
            ]
        },
    },
    {
        "id": "PM-JAY",
        "name": "Ayushman Bharat - Pradhan Mantri Jan Arogya Yojana (PM-JAY)",
        "category": "Health",
        "government": "Central Government",
        "priority": 4,
        "benefits": "Cashless secondary and tertiary hospitalisation cover up to ₹5 lakh per eligible family per year at empanelled hospitals, subject to beneficiary and package rules.",
        "documents": [
            "Beneficiary identification details",
            "Aadhaar or another accepted identity document, as requested by the verification centre",
        ],
        "official_url": "https://beneficiary.nha.gov.in/",
        "application_url": "https://beneficiary.nha.gov.in/",
        "verification_note": "Eligibility is determined by the official beneficiary database and applicable state rules; this profile check cannot establish beneficiary status.",
        "eligibility": {
            "rules": [
                {
                    "field": "pmjay_beneficiary_status",
                    "operator": "equals",
                    "value": "Yes",
                    "weight": 1,
                    "failure_reason": "The official beneficiary database must confirm PM-JAY eligibility."
                },
            ]
        },
    },
]