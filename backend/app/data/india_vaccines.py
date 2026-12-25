"""Reference data for vaccines available in India per MoHFW / UIP guidelines."""

from typing import TypedDict


class VaccineEntry(TypedDict):
    id: str
    name: str
    short_name: str
    program: str
    diseases: list[str]
    age_groups: list[str]
    min_age_months: float
    recommended_age: str
    doses_schedule: str
    summary: str
    advantages: list[str]
    disadvantages: list[str]
    source_note: str


AGE_GROUP_ORDER: list[str] = [
    "Newborn (At Birth)",
    "Infants (6 Weeks - 1 Year)",
    "Toddlers & Children (1 - 6 Years)",
    "Adolescents (9 - 18 Years)",
    "Pregnant Women",
    "Adults & Seniors (18+ / 60+)",
    "All Ages (As Needed)",
]


INDIA_VACCINES: list[VaccineEntry] = [
    {
        "id": "bcg",
        "name": "BCG (Bacille Calmette-Guerin)",
        "short_name": "BCG",
        "program": "UIP (Free Govt)",
        "diseases": ["Tuberculosis (TB)"],
        "age_groups": ["Newborn (At Birth)", "Infants (6 Weeks - 1 Year)"],
        "min_age_months": 0.0,
        "recommended_age": "At birth (or as early as possible up to 1 year of age)",
        "doses_schedule": "Single dose, intradermal injection (left upper arm)",
        "summary": (
            "Protects newborns and young children against severe, life-threatening forms of "
            "tuberculosis such as TB meningitis and miliary TB."
        ),
        "advantages": [
            "Free at all Government health centers under UIP.",
            "Strong protection against fatal childhood TB meningitis.",
            "Single-dose schedule with decades of safety data.",
        ],
        "disadvantages": [
            "Causes a small raised blister/scar at the injection site.",
            "Lower effectiveness against adult pulmonary (lung) TB.",
            "Avoid in infants with severe immunodeficiency.",
        ],
        "source_note": "MoHFW National Immunization Schedule (UIP)",
    },
    {
        "id": "hep-b-birth",
        "name": "Hepatitis B Vaccine (Birth Dose & Catch-up)",
        "short_name": "Hep-B",
        "program": "UIP (Free Govt)",
        "diseases": ["Hepatitis B"],
        "age_groups": ["Newborn (At Birth)", "Adults & Seniors (18+ / 60+)"],
        "min_age_months": 0.0,
        "recommended_age": "At birth (within 24 hours); 3-dose catch-up for unvaccinated adults",
        "doses_schedule": "Birth dose IM injection (followed by Pentavalent at 6, 10, 14 weeks)",
        "summary": (
            "Prevents Hepatitis B virus infection, which causes chronic liver disease, "
            "cirrhosis, and liver cancer."
        ),
        "advantages": [
            "Blocks mother-to-child transmission when given within 24 hours of birth.",
            "Provides long-lasting protection against chronic liver infection.",
            "Free for newborns under the Government UIP.",
        ],
        "disadvantages": [
            "Mild soreness or low-grade fever for 1-2 days.",
            "Unvaccinated adults require a 3-dose series over 6 months.",
            "Birth dose loses efficacy against perinatal spread if delayed beyond 24 hours.",
        ],
        "source_note": "MoHFW National Immunization Schedule (UIP)",
    },
    {
        "id": "opv",
        "name": "bOPV (Bivalent Oral Polio Vaccine)",
        "short_name": "OPV",
        "program": "UIP (Free Govt)",
        "diseases": ["Poliomyelitis (Polio)"],
        "age_groups": [
            "Newborn (At Birth)",
            "Infants (6 Weeks - 1 Year)",
            "Toddlers & Children (1 - 6 Years)",
        ],
        "min_age_months": 0.0,
        "recommended_age": "At birth (OPV-0), 6, 10, 14 weeks, and Booster at 16-24 months",
        "doses_schedule": "2 oral drops per dose (+ Pulse Polio rounds up to 5 years)",
        "summary": (
            "Oral drops that protect children from poliomyelitis, a contagious viral "
            "disease that can cause irreversible paralysis."
        ),
        "advantages": [
            "Painless oral administration (no needle required).",
            "Builds gut immunity, helping stop community transmission.",
            "Provided free across Govt hospitals and Pulse Polio booths.",
        ],
        "disadvantages": [
            "Requires multiple doses and strict cold-chain storage.",
            (
                "Extremely rare risk of vaccine-associated paralysis in severely "
                "immunocompromised children."
            ),
            "Does not cover type-2 poliovirus alone (paired with fIPV for full cover).",
        ],
        "source_note": "MoHFW National Immunization Schedule (UIP)",
    },
    {
        "id": "pentavalent",
        "name": "Pentavalent Vaccine (DPT + Hep-B + Hib)",
        "short_name": "Pentavalent",
        "program": "UIP (Free Govt)",
        "diseases": [
            "Diphtheria",
            "Pertussis (Whooping Cough)",
            "Tetanus",
            "Hepatitis B",
            "Hib (Meningitis & Pneumonia)",
        ],
        "age_groups": ["Infants (6 Weeks - 1 Year)"],
        "min_age_months": 1.5,
        "recommended_age": "6 weeks, 10 weeks, and 14 weeks of age",
        "doses_schedule": "3 intramuscular doses (anterolateral thigh)",
        "summary": (
            "A 5-in-1 combination shot protecting infants against Diphtheria, Pertussis, "
            "Tetanus, Hepatitis B, and Hib bacteria."
        ),
        "advantages": [
            "Protects against 5 serious diseases in a single injection per visit.",
            "Reduces needle pricks and clinic visits for infants.",
            "Free across all Government immunization clinics.",
        ],
        "disadvantages": [
            "Commonly causes mild fever, fussiness, or thigh swelling for 24-48 hours.",
            "Requires all 3 primary doses on schedule for full immunity.",
            "Rare severe allergic reactions require medical observation.",
        ],
        "source_note": "MoHFW National Immunization Schedule (UIP)",
    },
    {
        "id": "fipv",
        "name": "fIPV (Fractional Inactivated Polio Vaccine)",
        "short_name": "fIPV",
        "program": "UIP (Free Govt)",
        "diseases": ["Poliomyelitis (Polio)"],
        "age_groups": ["Infants (6 Weeks - 1 Year)"],
        "min_age_months": 1.5,
        "recommended_age": "6 weeks, 14 weeks, and 9 months of age",
        "doses_schedule": "3 fractional intradermal doses (0.1 mL right upper arm)",
        "summary": (
            "Killed-virus polio injection given alongside oral drops to ensure complete "
            "bloodstream immunity against all poliovirus strains."
        ),
        "advantages": [
            "Contains inactivated virus so it cannot cause vaccine-derived polio.",
            "Safe for immunocompromised infants when paired appropriately.",
            "Fractional dosing expands vaccine availability free of cost.",
        ],
        "disadvantages": [
            "Requires skilled intradermal injection technique.",
            "May cause temporary redness or mild stinging at the injection site.",
            "Does not provide strong mucosal gut immunity on its own without OPV.",
        ],
        "source_note": "MoHFW National Immunization Schedule (UIP)",
    },
    {
        "id": "rvv",
        "name": "Rotavirus Vaccine (RVV)",
        "short_name": "Rotavirus",
        "program": "UIP (Free Govt)",
        "diseases": ["Rotavirus Diarrhea"],
        "age_groups": ["Infants (6 Weeks - 1 Year)"],
        "min_age_months": 1.5,
        "recommended_age": "6 weeks, 10 weeks, and 14 weeks (first dose before 15 weeks)",
        "doses_schedule": "3 oral liquid doses",
        "summary": (
            "Protects infants from severe rotavirus gastroenteritis, a leading cause of "
            "hospitalization from dehydration in babies."
        ),
        "advantages": [
            "Easy oral drops with no injection pain.",
            "Significantly lowers severe diarrhea and hospital stays in babies.",
            "Free under UIP nationwide.",
        ],
        "disadvantages": [
            "Strict upper age limit (must start early in infancy).",
            "Can cause mild temporary loose stools or irritability.",
            "Very small rare risk of intussusception (bowel blockage); avoid if prior history.",
        ],
        "source_note": "MoHFW National Immunization Schedule (UIP)",
    },
    {
        "id": "pcv",
        "name": "Pneumococcal Conjugate Vaccine (PCV)",
        "short_name": "PCV",
        "program": "UIP (Free Govt)",
        "diseases": ["Pneumococcal Pneumonia", "Meningitis", "Sepsis"],
        "age_groups": ["Infants (6 Weeks - 1 Year)", "Adults & Seniors (18+ / 60+)"],
        "min_age_months": 1.5,
        "recommended_age": "6 weeks, 14 weeks, and Booster at 9-12 months (also 65+ seniors)",
        "doses_schedule": (
            "2 primary IM doses + 1 booster (adults: single/conjugate advice per physician)"
        ),
        "summary": (
            "Guards against Streptococcus pneumoniae bacteria, preventing severe pneumonia, "
            "ear infections, meningitis, and bloodstream sepsis."
        ),
        "advantages": [
            "Dramatically lowers infant pneumonia deaths and hospitalizations.",
            "Free for infants across India under UIP expansion.",
            "Also valuable for elderly adults (65+) and chronic lung/heart patients.",
        ],
        "disadvantages": [
            "Mild fever, drowsiness, or injection-site tenderness.",
            "Adult/senior doses outside UIP must be purchased privately.",
            "Protects against covered serotypes, not all pneumonia causes.",
        ],
        "source_note": "MoHFW National Immunization Schedule (UIP) / API",
    },
    {
        "id": "mr",
        "name": "MR (Measles & Rubella Vaccine)",
        "short_name": "MR",
        "program": "UIP (Free Govt)",
        "diseases": ["Measles", "Rubella"],
        "age_groups": ["Infants (6 Weeks - 1 Year)", "Toddlers & Children (1 - 6 Years)"],
        "min_age_months": 9.0,
        "recommended_age": "9-12 months (Dose 1) and 16-24 months (Dose 2)",
        "doses_schedule": "2 subcutaneous doses (right upper arm)",
        "summary": (
            "Protects children against Measles (which causes severe rash, pneumonia, and brain "
            "swelling) and Rubella (which causes birth defects if contracted in pregnancy)."
        ),
        "advantages": [
            "Two doses give >95% long-term immunity against Measles and Rubella.",
            "Prevents Congenital Rubella Syndrome in future generations.",
            "Free at all Government centers.",
        ],
        "disadvantages": [
            "Can cause mild fever or faint rash 5-12 days after vaccination.",
            "Live vaccine—contraindicated during pregnancy and severe immunosuppression.",
            "Must be used promptly after reconstitution.",
        ],
        "source_note": "MoHFW National Immunization Schedule (UIP)",
    },
    {
        "id": "je",
        "name": "Japanese Encephalitis (JE) Vaccine",
        "short_name": "JE",
        "program": "UIP (Free Govt - Endemic Districts)",
        "diseases": ["Japanese Encephalitis"],
        "age_groups": ["Infants (6 Weeks - 1 Year)", "Toddlers & Children (1 - 6 Years)"],
        "min_age_months": 9.0,
        "recommended_age": "9-12 months (Dose 1) and 16-24 months (Dose 2) in endemic districts",
        "doses_schedule": "2 subcutaneous doses (select endemic districts notified by MoHFW)",
        "summary": (
            "Protects against mosquito-borne Japanese Encephalitis, a viral brain infection "
            "prevalent in specific high-risk districts of India."
        ),
        "advantages": [
            "Prevents fatal or disabling viral encephalitis in endemic areas.",
            "Free under UIP in government-identified endemic districts.",
            "Strong protection after completing the 2-dose schedule.",
        ],
        "disadvantages": [
            "Not routinely stocked in non-endemic districts under UIP.",
            "Mild fever, headache, or injection-site redness.",
            "Requires mosquito bite prevention alongside vaccination.",
        ],
        "source_note": "MoHFW National Immunization Schedule (UIP)",
    },
    {
        "id": "dpt-booster",
        "name": "DPT Booster (Diphtheria, Pertussis & Tetanus)",
        "short_name": "DPT Booster",
        "program": "UIP (Free Govt)",
        "diseases": ["Diphtheria", "Pertussis (Whooping Cough)", "Tetanus"],
        "age_groups": ["Toddlers & Children (1 - 6 Years)"],
        "min_age_months": 16.0,
        "recommended_age": "16-24 months (Booster-1) and 5-6 years (Booster-2)",
        "doses_schedule": "2 intramuscular booster doses",
        "summary": (
            "Reinforces childhood immunity against Diphtheria, Whooping Cough (Pertussis), "
            "and Tetanus after primary Pentavalent doses."
        ),
        "advantages": [
            "Maintains critical immunity through preschool and early school years.",
            "Free at all Government centers.",
            "Prevents severe respiratory and toxin-mediated illnesses.",
        ],
        "disadvantages": [
            "Whole-cell pertussis component often causes temporary fever or limb swelling.",
            "Rare high fever or persistent crying in young children.",
            "Not given to children over 7 years (Td is used instead).",
        ],
        "source_note": "MoHFW National Immunization Schedule (UIP)",
    },
    {
        "id": "td",
        "name": "Td (Tetanus & Adult Diphtheria Vaccine)",
        "short_name": "Td",
        "program": "UIP (Free Govt)",
        "diseases": ["Tetanus", "Diphtheria"],
        "age_groups": [
            "Adolescents (9 - 18 Years)",
            "Pregnant Women",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 120.0,
        "recommended_age": (
            "10 years, 16 years, during pregnancy (Td-1 & Td-2, 4 weeks apart), "
            "and every 10 years in adults"
        ),
        "doses_schedule": "Intramuscular injection (upper arm)",
        "summary": (
            "Replaced older TT shots to protect adolescents, pregnant women, and adults "
            "against both Tetanus and waning Diphtheria immunity."
        ),
        "advantages": [
            "Protects both mother and newborn against neonatal tetanus.",
            "Adds Diphtheria protection compared to plain TT.",
            "Free for school-age children and pregnant women under UIP.",
        ],
        "disadvantages": [
            "Local arm pain or stiffness for 1-2 days.",
            "Requires booster every 10 years in adulthood (or after deep wounds).",
            "Does not contain pertussis (Tdap is needed if whooping cough booster is desired).",
        ],
        "source_note": "MoHFW National Immunization Schedule (UIP)",
    },
    {
        "id": "hpv",
        "name": "HPV Vaccine (Cervavac / Quadrivalent HPV)",
        "short_name": "HPV",
        "program": "MoHFW / NTAGI Approved",
        "diseases": ["Cervical Cancer (HPV)", "HPV Infections"],
        "age_groups": ["Adolescents (9 - 18 Years)", "Adults & Seniors (18+ / 60+)"],
        "min_age_months": 108.0,
        "recommended_age": "9-14 years (girls primary target); catch-up from 15-26 years",
        "doses_schedule": "1-2 doses for ages 9-14; 3 doses (0, 2, 6 months) for ages 15-26",
        "summary": (
            "Prevents Human Papillomavirus infections responsible for most cervical cancers "
            "and genital warts; includes India's indigenous Cervavac."
        ),
        "advantages": [
            "Highly effective at preventing cervical cancer before virus exposure.",
            "Indigenous Cervavac makes vaccination significantly more affordable in India.",
            "Long-lasting protection without routine adult boosters.",
        ],
        "disadvantages": [
            "Out-of-pocket cost in private clinics where public rollout is still phasing in.",
            "Mild arm pain, dizziness, or brief headache after injection.",
            "Does not treat existing HPV infections or replace routine cervical screening.",
        ],
        "source_note": "MoHFW / NTAGI & FOGSI Guidelines",
    },
    {
        "id": "tcv",
        "name": "Typhoid Conjugate Vaccine (TCV)",
        "short_name": "Typhoid (TCV)",
        "program": "MoHFW / IAP Recommended",
        "diseases": ["Typhoid Fever"],
        "age_groups": [
            "Infants (6 Weeks - 1 Year)",
            "Toddlers & Children (1 - 6 Years)",
            "Adolescents (9 - 18 Years)",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 6.0,
        "recommended_age": "From 6-9 months of age onwards (children, teens & adults)",
        "doses_schedule": "Single intramuscular dose (0.5 mL)",
        "summary": (
            "Protects against Salmonella Typhi bacteria in typhoid-endemic regions of India, "
            "offering longer immunity than older polysaccharide shots."
        ),
        "advantages": [
            "Safe for infants as young as 6 months and effective in adults.",
            "Single dose provides longer protection than older 2-year typhoid vaccines.",
            "Helps reduce drug-resistant typhoid complications.",
        ],
        "disadvantages": [
            "Not yet part of universal UIP across all states (mostly private clinics).",
            "Mild fever or soreness at injection site.",
            "Does not protect against Paratyphoid fever.",
        ],
        "source_note": "MoHFW / IAP Immunization Guidelines",
    },
    {
        "id": "hep-a",
        "name": "Hepatitis A Vaccine",
        "short_name": "Hep-A",
        "program": "MoHFW / IAP Recommended",
        "diseases": ["Hepatitis A"],
        "age_groups": [
            "Toddlers & Children (1 - 6 Years)",
            "Adolescents (9 - 18 Years)",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 12.0,
        "recommended_age": "12-24 months (or any susceptible adolescent/adult)",
        "doses_schedule": "2 intramuscular doses (6-12 months apart)",
        "summary": (
            "Prevents Hepatitis A, a food- and water-borne viral liver infection that causes "
            "jaundice and prolonged fatigue."
        ),
        "advantages": [
            "Nearly 100% effective in preventing food/water-borne Hepatitis A.",
            "Long-term immunity after completing 2 doses.",
            "Especially valuable for children, travelers, and chronic liver patients.",
        ],
        "disadvantages": [
            "Requires private purchase outside UIP.",
            "Needs 2 doses spaced 6-12 months apart for full durability.",
            "Mild injection-site tenderness or brief fatigue.",
        ],
        "source_note": "IAP / API Immunization Guidelines",
    },
    {
        "id": "varicella",
        "name": "Varicella (Chickenpox) Vaccine",
        "short_name": "Chickenpox",
        "program": "MoHFW / IAP Recommended",
        "diseases": ["Chickenpox (Varicella)"],
        "age_groups": [
            "Toddlers & Children (1 - 6 Years)",
            "Adolescents (9 - 18 Years)",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 12.0,
        "recommended_age": "12-15 months (Dose 1) and 4-6 years (Dose 2); catch-up for adults",
        "doses_schedule": "2 subcutaneous doses",
        "summary": (
            "Protects children and non-immune adults against chickenpox, preventing severe "
            "skin blisters, secondary infections, and missed school/work."
        ),
        "advantages": [
            "Prevents severe chickenpox and complications like pneumonia in adults.",
            "Two doses offer strong protection and reduce future shingles risk.",
            "Well tolerated in children and teens.",
        ],
        "disadvantages": [
            "Not included in free Government UIP (available privately).",
            "Live vaccine—avoid in pregnancy and severely immunocompromised patients.",
            "Occasional mild rash or low fever after vaccination.",
        ],
        "source_note": "IAP / API Immunization Guidelines",
    },
    {
        "id": "influenza",
        "name": "Seasonal Influenza (Flu) Vaccine",
        "short_name": "Influenza (Flu)",
        "program": "MoHFW / API Recommended",
        "diseases": ["Seasonal Influenza (Flu)"],
        "age_groups": [
            "Infants (6 Weeks - 1 Year)",
            "Toddlers & Children (1 - 6 Years)",
            "Adolescents (9 - 18 Years)",
            "Pregnant Women",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 6.0,
        "recommended_age": "6 months and older, pregnant women, and seniors 60+ (Annually)",
        "doses_schedule": (
            "1 dose every year (first-time children <9 yrs need 2 doses, 4 weeks apart)"
        ),
        "summary": (
            "Updated annually to protect against circulating seasonal flu viruses, "
            "recommended by MoHFW for pregnant women, healthcare workers, and high-risk adults."
        ),
        "advantages": [
            "Reduces severe flu hospitalizations in elderly, diabetics, and asthma patients.",
            "Safe in pregnancy and protects newborns during early months.",
            "Updated yearly to match circulating strains.",
        ],
        "disadvantages": [
            "Must be taken every year because flu strains mutate.",
            "Mild arm soreness or short flu-like aches for 1-2 days.",
            "Available mainly through private clinics (free mainly for priority groups).",
        ],
        "source_note": "MoHFW Seasonal Influenza Guidelines",
    },
    {
        "id": "rabies",
        "name": "Anti-Rabies Vaccine (ARV)",
        "short_name": "Rabies",
        "program": "Govt Programme (Free at Govt Hospitals)",
        "diseases": ["Rabies"],
        "age_groups": ["All Ages (As Needed)"],
        "min_age_months": 0.0,
        "recommended_age": "Any age immediately after an animal bite/scratch (or high-risk PrEP)",
        "doses_schedule": (
            "Post-bite (PEP): Days 0, 3, 7, 14, 28 IM (or 4-visit ID); PrEP: Days 0, 7"
        ),
        "summary": (
            "Life-saving vaccine given after dog, cat, or mammal bites/scratches to prevent "
            "rabies, which is nearly 100% fatal once symptoms start."
        ),
        "advantages": [
            "Virtually 100% effective at preventing fatal rabies when started promptly.",
            "Provided free under the National Rabies Control Programme at Govt hospitals.",
            "Safe for all ages, including infants and pregnant women.",
        ],
        "disadvantages": [
            "Requires strict adherence to multiple scheduled clinic visits.",
            "Severe bites (Category III) also require Rabies Immunoglobulin (RIG) on Day 0.",
            "Local soreness, mild swelling, or low fever.",
        ],
        "source_note": "MoHFW National Rabies Control Programme",
    },
    {
        "id": "covid-19",
        "name": "COVID-19 Vaccine (Covishield / Covaxin / Corbevax)",
        "short_name": "COVID-19",
        "program": "MoHFW Approved",
        "diseases": ["COVID-19 (SARS-CoV-2)"],
        "age_groups": ["Adolescents (9 - 18 Years)", "Adults & Seniors (18+ / 60+)"],
        "min_age_months": 144.0,
        "recommended_age": "12 years and above, adults, and seniors 60+ (per MoHFW Co-WIN)",
        "doses_schedule": "Primary series + precaution (booster) dose per MoHFW guidance",
        "summary": (
            "Reduces severe illness, hospitalization, and death caused by SARS-CoV-2 "
            "across teens, adults, and senior citizens."
        ),
        "advantages": [
            "Strongly lowers risk of severe COVID-19 pneumonia and ICU admission.",
            "Multiple approved platforms in India (inactivated, viral vector, protein subunit).",
            "Especially protective for seniors (60+) and people with comorbidities.",
        ],
        "disadvantages": [
            "Temporary fever, fatigue, body aches, or arm pain for 1-2 days.",
            "Does not completely block mild infection or transmission from newer variants.",
            "Very rare adverse events require standard post-dose observation.",
        ],
        "source_note": "MoHFW Co-WIN / NTAGI COVID-19 Guidelines",
    },
]
