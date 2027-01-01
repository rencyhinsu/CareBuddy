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
    {
        "id": "mmr",
        "name": "MMR (Measles, Mumps & Rubella Vaccine)",
        "short_name": "MMR",
        "program": "MoHFW / IAP Recommended",
        "diseases": ["Measles", "Mumps", "Rubella"],
        "age_groups": [
            "Infants (6 Weeks - 1 Year)",
            "Toddlers & Children (1 - 6 Years)",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 9.0,
        "recommended_age": "9 months, 15 months, and 4-6 years (plus adult catch-up)",
        "doses_schedule": "2 to 3 subcutaneous doses per IAP pediatric schedule",
        "summary": (
            "Adds Mumps protection alongside Measles and Rubella, preventing painful "
            "parotid gland swelling, viral meningitis, and congenital rubella syndrome."
        ),
        "advantages": [
            "Broader 3-disease cover compared to Govt UIP's 2-disease MR vaccine.",
            "Prevents painful mumps complications like orchitis or hearing loss.",
            "Widely available across Indian pediatric clinics.",
        ],
        "disadvantages": [
            "Not free in routine UIP (parents pay privately when adding Mumps cover).",
            "Live vaccine—contraindicated during pregnancy and severe immunosuppression.",
            "Occasional mild fever or rash 7-10 days after vaccination.",
        ],
        "source_note": "IAP ACVIP Immunization Schedule / CDSCO",
    },
    {
        "id": "mmrv",
        "name": "MMRV (Measles, Mumps, Rubella & Varicella Combo)",
        "short_name": "MMRV",
        "program": "IAP / CDSCO Approved",
        "diseases": ["Measles", "Mumps", "Rubella", "Chickenpox (Varicella)"],
        "age_groups": ["Toddlers & Children (1 - 6 Years)"],
        "min_age_months": 15.0,
        "recommended_age": "15 months and 4-6 years (for toddlers/children 12m - 12y)",
        "doses_schedule": "2 subcutaneous doses (often given as 2nd-dose combo)",
        "summary": (
            "Single combination shot covering four childhood viral illnesses—Measles, "
            "Mumps, Rubella, and Chickenpox—reducing total needle pricks."
        ),
        "advantages": [
            "Combines MMR and Chickenpox into one injection.",
            "Improves vaccine completion with fewer clinic needle visits.",
            "Strong long-term immunity against four contagious rashes.",
        ],
        "disadvantages": [
            "Higher private clinic cost than individual shots.",
            "Slightly higher chance of fever when used as the very first 12-15m dose.",
            "Live vaccine; avoid in pregnant or immunocompromised individuals.",
        ],
        "source_note": "CDSCO Approved / IAP ACVIP Pediatric Schedule",
    },
    {
        "id": "hexavalent",
        "name": "Hexavalent 6-in-1 Vaccine (DTaP-IPV-Hib-HepB)",
        "short_name": "Hexavalent 6-in-1",
        "program": "IAP / CDSCO Approved",
        "diseases": [
            "Diphtheria",
            "Pertussis (Whooping Cough)",
            "Tetanus",
            "Poliomyelitis (Polio)",
            "Hib Pneumonia & Meningitis",
            "Hepatitis B",
        ],
        "age_groups": ["Infants (6 Weeks - 1 Year)", "Toddlers & Children (1 - 6 Years)"],
        "min_age_months": 1.5,
        "recommended_age": "6, 10, 14 weeks (plus optional 16-18 month booster)",
        "doses_schedule": "3 primary IM doses (6, 10, 14 weeks) replacing Pentavalent + IPV",
        "summary": (
            "All-in-one infant vaccine combining acellular ('painless') DPT, inactivated "
            "Polio (IPV), Hib, and Hepatitis B in a single syringe."
        ),
        "advantages": [
            "Uses acellular pertussis (DTaP), causing fewer high-fever reactions.",
            "Reduces multiple injections (Pentavalent + IPV) into one prick.",
            "Includes injectable Polio (IPV) alongside Hepatitis B and Hib.",
        ],
        "disadvantages": [
            "Paid private-sector vaccine (typically ₹2,500-₹3,500+ per dose).",
            "Acellular pertussis immunity can wane faster than whole-cell DTwP.",
            "Mild localized thigh tenderness for 24-48 hours.",
        ],
        "source_note": "IAP ACVIP Schedule / CDSCO Approved (Hexaxim / Infanrix Hexa)",
    },
    {
        "id": "dtap-ipv",
        "name": "DTaP / DTaP-IPV Painless Booster",
        "short_name": "DTaP-IPV",
        "program": "IAP / CDSCO Approved",
        "diseases": [
            "Diphtheria",
            "Pertussis (Whooping Cough)",
            "Tetanus",
            "Poliomyelitis (Polio)",
        ],
        "age_groups": ["Toddlers & Children (1 - 6 Years)"],
        "min_age_months": 16.0,
        "recommended_age": "16-18 months (Booster 1) and 4-6 years (School-Entry Booster)",
        "doses_schedule": "Single IM booster dose at each age milestone",
        "summary": (
            "Acellular ('painless') diphtheria, tetanus, pertussis, and polio booster "
            "preferred in private clinics to minimize post-shot fever and soreness."
        ),
        "advantages": [
            "Noticeably fewer fevers and painful leg swelling than whole-cell DPT.",
            "Includes inactivated Polio booster in the same injection.",
            "Well tolerated at toddler and school-entry ages.",
        ],
        "disadvantages": [
            "Costs significantly more than free Govt DPT booster shots.",
            "Mild redness or low fever may still occur in some children.",
            "Must still follow scheduled booster timings for lasting immunity.",
        ],
        "source_note": "IAP ACVIP Schedule / CDSCO Approved (Tetraxim / Boostrix-IPV)",
    },
    {
        "id": "ipv-standalone",
        "name": "IPV Standalone (Inactivated Polio Vaccine)",
        "short_name": "IPV",
        "program": "MoHFW / IAP Approved",
        "diseases": ["Poliomyelitis (Polio)"],
        "age_groups": [
            "Infants (6 Weeks - 1 Year)",
            "Toddlers & Children (1 - 6 Years)",
            "All Ages (As Needed)",
        ],
        "min_age_months": 1.5,
        "recommended_age": "6, 10, 14 weeks & boosters; catch-up/travel doses at any age",
        "doses_schedule": "Full 0.5 mL intramuscular/subcutaneous dose",
        "summary": (
            "Full-dose injectable killed poliovirus vaccine protecting against all "
            "three poliovirus types (1, 2, and 3) without live-virus risk."
        ),
        "advantages": [
            "Zero risk of vaccine-associated paralysis (killed virus).",
            "Essential for immunocompromised patients and international travel certificates.",
            "Covers poliovirus types 1, 2, and 3 reliably.",
        ],
        "disadvantages": [
            "Injectable administration (needle prick) rather than oral drops.",
            "Higher cost per dose in private clinics compared to free UIP fIPV/OPV.",
            "Does not create strong gut immunity on its own without OPV.",
        ],
        "source_note": "MoHFW Polio Eradication & IAP Guidelines",
    },
    {
        "id": "hib-standalone",
        "name": "Hib Standalone Vaccine (Haemophilus influenzae Type b)",
        "short_name": "Hib",
        "program": "CDSCO / IAP Approved",
        "diseases": ["Hib Pneumonia & Meningitis"],
        "age_groups": [
            "Infants (6 Weeks - 1 Year)",
            "Toddlers & Children (1 - 6 Years)",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 1.5,
        "recommended_age": "Catch-up for missed infant doses or high-risk children/adults",
        "doses_schedule": "1 catch-up IM dose above 15 months (3 doses if starting <6m)",
        "summary": (
            "Standalone shot preventing invasive Haemophilus influenzae type b "
            "infections such as bacterial meningitis, epiglottitis, and pneumonia."
        ),
        "advantages": [
            "Allows targeted catch-up without repeating full Pentavalent doses.",
            "Critical protection for people without a working spleen (asplenia/sickle cell).",
            "Excellent safety record across infants and adults.",
        ],
        "disadvantages": [
            "Mostly needed only if Pentavalent/Hexavalent was missed or for special risk.",
            "Protects only against type b, not other respiratory bacteria.",
            "Mild soreness or redness at the injection site.",
        ],
        "source_note": "IAP ACVIP Catch-up Guidelines / CDSCO",
    },
    {
        "id": "tdap",
        "name": "Tdap (Tetanus, Diphtheria & Acellular Pertussis)",
        "short_name": "Tdap",
        "program": "IAP / FOGSI Recommended",
        "diseases": ["Tetanus", "Diphtheria", "Pertussis (Whooping Cough)"],
        "age_groups": [
            "Adolescents (9 - 18 Years)",
            "Pregnant Women",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 120.0,
        "recommended_age": (
            "10-12 years, during every pregnancy (27-36 weeks), and adult 10-year catch-up"
        ),
        "doses_schedule": "Single IM booster dose (Upper arm)",
        "summary": (
            "Adolescent, pregnancy, and adult booster adding Pertussis (whooping cough) "
            "protection to Tetanus and Diphtheria—passing vital antibodies to newborns."
        ),
        "advantages": [
            "Pregnancy dose shields newborns from fatal whooping cough before 6-week shots.",
            "Protects teens, parents, grandparents, and healthcare workers.",
            "Safe, acellular formulation with minimal side effects.",
        ],
        "disadvantages": [
            "Private vaccine cost (around ₹1,100-₹1,500; Govt UIP provides Td free).",
            "Temporary arm pain or mild fatigue for 1-2 days.",
            "Recommended once per pregnancy even if previously vaccinated.",
        ],
        "source_note": "IAP ACVIP / FOGSI Maternal Immunization Guidelines",
    },
    {
        "id": "rubella-catchup",
        "name": "Rubella Vaccine (Pre-Pregnancy / Adult Catch-up)",
        "short_name": "Rubella",
        "program": "MoHFW / FOGSI Recommended",
        "diseases": ["Rubella"],
        "age_groups": ["Adolescents (9 - 18 Years)", "Adults & Seniors (18+ / 60+)"],
        "min_age_months": 144.0,
        "recommended_age": (
            "Adolescent girls and women planning pregnancy (at least 1 month before)"
        ),
        "doses_schedule": "Single subcutaneous dose (if unvaccinated or seronegative)",
        "summary": (
            "Prevents Rubella (German Measles) before pregnancy so mothers do not pass "
            "Congenital Rubella Syndrome (deafness, blindness, heart defects) to babies."
        ),
        "advantages": [
            "Prevents devastating birth defects caused by rubella infection in pregnancy.",
            "Single dose provides long-term immunity.",
            "Widely manufactured in India (affordable via MR/MMR or monovalent).",
        ],
        "disadvantages": [
            "Must NOT be given during pregnancy; avoid conceiving for 4 weeks after dose.",
            "Mild joint ache or brief low-grade fever in adult women.",
            "Usually checked with a Rubella IgG blood test before conception.",
        ],
        "source_note": "MoHFW Rubella Elimination / FOGSI Pre-conception Guidelines",
    },
    {
        "id": "meningococcal",
        "name": "Meningococcal Conjugate Vaccine (MenACWY)",
        "short_name": "MenACWY",
        "program": "IAP / CDSCO Approved",
        "diseases": ["Meningococcal Meningitis & Sepsis"],
        "age_groups": [
            "Infants (6 Weeks - 1 Year)",
            "Toddlers & Children (1 - 6 Years)",
            "Adolescents (9 - 18 Years)",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 9.0,
        "recommended_age": "From 9 months+; teens, college students abroad, Hajj/Umrah travelers",
        "doses_schedule": "1 IM dose (2+ years) or 2 doses 3 months apart (9-23 months)",
        "summary": (
            "Protects against dangerous Neisseria meningitidis bacteria (groups A, C, W, Y) "
            "that cause rapid-onset brain meningitis and bloodstream infection."
        ),
        "advantages": [
            "Mandatory for Hajj/Umrah travel and required by many overseas universities.",
            "Essential for people with asplenia, sickle cell disease, or complement defects.",
            "Protects against 4 major meningococcal serogroups in one shot.",
        ],
        "disadvantages": [
            "Expensive private/travel vaccine (often ₹4,000-₹5,500 per dose).",
            "Does not cover serogroup B.",
            "Mild injection-site pain, headache, or tiredness for 1-2 days.",
        ],
        "source_note": "CDSCO Approved (Menactra / Menveo) / IAP High-Risk Schedule",
    },
    {
        "id": "ppsv23",
        "name": "PPSV23 (23-Valent Pneumococcal Polysaccharide Vaccine)",
        "short_name": "PPSV23",
        "program": "MoHFW / API Geriatric Recommended",
        "diseases": ["Pneumococcal Pneumonia & Meningitis"],
        "age_groups": ["Toddlers & Children (1 - 6 Years)", "Adults & Seniors (18+ / 60+)"],
        "min_age_months": 24.0,
        "recommended_age": (
            "Seniors 65+ and ages 2-64 with diabetes, COPD, asthma, heart, or kidney disease"
        ),
        "doses_schedule": "Single IM/SC dose (typically 8 weeks to 1 year after PCV13/PCV14)",
        "summary": (
            "Adult and high-risk vaccine protecting against 23 strains of Streptococcus "
            "pneumoniae that cause severe pneumonia and sepsis in older adults."
        ),
        "advantages": [
            "Covers 23 pneumococcal serotypes—the widest serotype coverage for seniors.",
            "Reduces pneumonia hospitalizations in diabetics, heart, and lung patients.",
            "Single-dose schedule for most adults 65+.",
        ],
        "disadvantages": [
            "Not effective in infants under 2 years (use PCV for babies).",
            "Polysaccharide immunity fades after 5-10 years; high-risk patients need booster.",
            "Temporary arm soreness or mild redness.",
        ],
        "source_note": "Association of Physicians of India (API) Adult Immunization Guidelines",
    },
    {
        "id": "pcv20",
        "name": "PCV20 / Higher-Valency Pneumococcal Conjugate",
        "short_name": "PCV20",
        "program": "CDSCO Approved",
        "diseases": ["Pneumococcal Pneumonia & Meningitis"],
        "age_groups": ["Adults & Seniors (18+ / 60+)", "Infants (6 Weeks - 1 Year)"],
        "min_age_months": 1.5,
        "recommended_age": (
            "Adults 18+ with chronic illnesses, seniors 60+, or pediatric private use"
        ),
        "doses_schedule": "Single adult IM dose (no follow-up PPSV23 usually required)",
        "summary": (
            "Next-generation conjugate pneumococcal vaccine offering broader 20-strain "
            "protection against severe bacterial pneumonia and bloodstream infections."
        ),
        "advantages": [
            "Simplifies adult pneumonia vaccination into a single lifetime shot.",
            "Stronger T-cell immune memory than older polysaccharide vaccines.",
            "Covers 7 additional pneumococcal strains beyond PCV13.",
        ],
        "disadvantages": [
            "Higher private-market price than PCV10/PCV14 or PPSV23.",
            "Availability may vary across smaller towns.",
            "Arm pain, fatigue, or mild muscle ache for 1-2 days.",
        ],
        "source_note": "CDSCO / Adult Pneumococcal Immunization Consensus",
    },
    {
        "id": "shingles-rzv",
        "name": "Shingles Vaccine (Herpes Zoster Recombinant — Shingrix)",
        "short_name": "Shingles (RZV)",
        "program": "CDSCO / API Approved",
        "diseases": ["Shingles (Herpes Zoster)"],
        "age_groups": ["Adults & Seniors (18+ / 60+)"],
        "min_age_months": 600.0,
        "recommended_age": "Adults 50 years and older (and immunocompromised adults 18+)",
        "doses_schedule": "2 IM doses given 2 to 6 months apart",
        "summary": (
            "Non-live recombinant vaccine preventing painful Herpes Zoster (shingles) "
            "skin rashes and debilitating long-term nerve pain (post-herpetic neuralgia)."
        ),
        "advantages": [
            "Over 90% effective at preventing shingles even in adults aged 70+.",
            "Safe for immunocompromised adults because it uses no live virus.",
            "Significantly prevents chronic post-shingles nerve pain.",
        ],
        "disadvantages": [
            "Expensive private vaccine (around ₹10,000+ per dose; 2 doses needed).",
            "Commonly causes 1-3 days of sore arm, fever, shivering, or body aches.",
            "Requires returning for the second dose at 2-6 months.",
        ],
        "source_note": "CDSCO Approved / API Adult Immunization Consensus",
    },
    {
        "id": "rsv",
        "name": "RSV Protection (Nirsevimab Infant Antibody / Adult RSV)",
        "short_name": "RSV",
        "program": "CDSCO Approved",
        "diseases": ["RSV Lower Respiratory Infection (Bronchiolitis)"],
        "age_groups": [
            "Newborn (At Birth)",
            "Infants (6 Weeks - 1 Year)",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 0.0,
        "recommended_age": (
            "Newborns/infants entering first RSV season (Beyfortus) & seniors 60+ (per doctor)"
        ),
        "doses_schedule": "Single-season IM injection for eligible infants or older adults",
        "summary": (
            "Protects vulnerable newborns, premature babies, and older adults against "
            "Respiratory Syncytial Virus (RSV), a leading cause of infant bronchiolitis."
        ),
        "advantages": [
            "Nirsevimab provides immediate passive protection for fragile infants.",
            "Sharp reduction in infant ICU stays for severe wheezing/bronchiolitis.",
            "Adult RSV options help protect high-risk seniors with COPD or heart disease.",
        ],
        "disadvantages": [
            "Specialized high-cost biologics available mainly in tertiary private hospitals.",
            "Infant monoclonal antibody lasts one RSV season (~5 months).",
            "Mild injection-site tenderness or rash.",
        ],
        "source_note": "CDSCO Approved (Nirsevimab / Palivizumab) & SEC Adult Review",
    },
    {
        "id": "hep-a-b-combo",
        "name": "Hepatitis A + Hepatitis B Combination Vaccine",
        "short_name": "Hep A+B",
        "program": "CDSCO / API Approved",
        "diseases": ["Hepatitis A", "Hepatitis B"],
        "age_groups": ["Adolescents (9 - 18 Years)", "Adults & Seniors (18+ / 60+)"],
        "min_age_months": 192.0,
        "recommended_age": "Adults 18+ (and teens 16+) needing dual liver protection",
        "doses_schedule": "3 IM doses at 0, 1, and 6 months (accelerated 0, 7, 21 days for travel)",
        "summary": (
            "Combined adult vaccine protecting simultaneously against food/water-borne "
            "Hepatitis A and blood/body-fluid transmitted Hepatitis B."
        ),
        "advantages": [
            "Dual liver protection in 3 shots instead of 5 separate injections.",
            "Ideal for adults with chronic liver disease, travelers, and health staff.",
            "Accelerated schedule available for urgent travel.",
        ],
        "disadvantages": [
            "Three-visit schedule over 6 months (plus 12m booster if accelerated).",
            "Only available in private clinics/hospitals.",
            "Mild arm pain or temporary fatigue.",
        ],
        "source_note": "CDSCO Approved (Twinrix) / API Adult Guidelines",
    },
    {
        "id": "cholera-ocv",
        "name": "Oral Cholera Vaccine (OCV — Shanchol / Euvichol)",
        "short_name": "Cholera (OCV)",
        "program": "CDSCO / WHO Prequalified",
        "diseases": ["Cholera"],
        "age_groups": [
            "Toddlers & Children (1 - 6 Years)",
            "Adolescents (9 - 18 Years)",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 12.0,
        "recommended_age": "1 year and above in flood-prone, outbreak, or high-risk travel zones",
        "doses_schedule": "2 oral liquid doses given 14 days apart",
        "summary": (
            "Oral liquid vaccine protecting against severe watery diarrhoea caused by "
            "Vibrio cholerae O1 and O139 during outbreaks and monsoon floods."
        ),
        "advantages": [
            "Painless oral liquid dose—no injection required.",
            "High short-to-medium-term protection (3-5 years) against severe cholera.",
            "Manufactured in India and WHO-prequalified for rapid outbreak control.",
        ],
        "disadvantages": [
            "Protection fades after ~3-5 years; revaccination needed if ongoing risk.",
            "Does not prevent diarrhoea caused by other bacteria or viruses.",
            "Occasional mild abdominal discomfort or nausea.",
        ],
        "source_note": "CDSCO / ICMR-NICED Cholera Control Guidance",
    },
    {
        "id": "yellow-fever",
        "name": "Yellow Fever Vaccine (17D Live Attenuated)",
        "short_name": "Yellow Fever",
        "program": "MoHFW Quarantine & Travel Centres",
        "diseases": ["Yellow Fever"],
        "age_groups": [
            "Infants (6 Weeks - 1 Year)",
            "Toddlers & Children (1 - 6 Years)",
            "Adolescents (9 - 18 Years)",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 9.0,
        "recommended_age": (
            "9 months to 59 years traveling to/from Yellow Fever endemic Africa & South America"
        ),
        "doses_schedule": (
            "Single dose at Govt-designated Yellow Fever Centres (>=10 days pre-travel)"
        ),
        "summary": (
            "Live vaccine mandatory for international travel between India and Yellow "
            "Fever endemic countries, accompanied by an official ICVP booklet."
        ),
        "advantages": [
            "Single dose provides lifelong international protection & certificate validity.",
            "Mandatory immigration compliance for Africa/South America travel.",
            "Administered strictly with cold-chain verification at Govt Travel Centres.",
        ],
        "disadvantages": [
            "Available ONLY at designated Govt of India Yellow Fever Vaccination Centres.",
            "Live vaccine: caution above 60 years; contraindicated <6 months or severe allergy.",
            "Must be taken at least 10 days before arrival/departure.",
        ],
        "source_note": "MoHFW International Health Regulations (IHR) / Port Health",
    },
    {
        "id": "typhoid-vi-ps",
        "name": "Vi-Polysaccharide Typhoid Vaccine (Vi-PS)",
        "short_name": "Typhoid (Vi-PS)",
        "program": "CDSCO Approved",
        "diseases": ["Typhoid Fever"],
        "age_groups": [
            "Toddlers & Children (1 - 6 Years)",
            "Adolescents (9 - 18 Years)",
            "Adults & Seniors (18+ / 60+)",
        ],
        "min_age_months": 24.0,
        "recommended_age": "Ages 2 years and above (every 3 years where TCV is unavailable)",
        "doses_schedule": "Single 0.5 mL IM injection every 3 years",
        "summary": (
            "Traditional injectable typhoid polysaccharide shot protecting children "
            "aged 2+ and adults against Salmonella Typhi where conjugate TCV isn't used."
        ),
        "advantages": [
            "Lower-cost typhoid option widely stocked in pharmacies and clinics.",
            "Single injection gives ~2-3 years of protection within 1-2 weeks.",
            "Safe in adults and children aged 2 years and older.",
        ],
        "disadvantages": [
            "Not effective under 2 years of age (Typhoid Conjugate TCV is superior).",
            "Requires repeat boosters every 3 years because immunity wanes.",
            "Does not cover Paratyphoid fever.",
        ],
        "source_note": "CDSCO Approved / IAP Typhoid Reference",
    },
    {
        "id": "tt-emergency",
        "name": "TT (Tetanus Toxoid — Wound & Emergency Reference)",
        "short_name": "TT",
        "program": "CDSCO Approved (Phased to Td)",
        "diseases": ["Tetanus"],
        "age_groups": ["All Ages (As Needed)"],
        "min_age_months": 60.0,
        "recommended_age": (
            "Wound injury prophylaxis when Td booster is unavailable (MoHFW prefers Td)"
        ),
        "doses_schedule": "Single IM injection after dirty cuts/accidents if >5-10 yrs since dose",
        "summary": (
            "Emergency tetanus shot given after cuts, road injuries, or puncture wounds; "
            "MoHFW recommends replacing routine TT with Td for dual diphtheria cover."
        ),
        "advantages": [
            "Inexpensive and stocked in nearly every clinic and emergency room.",
            "Quickly boosts tetanus antitoxin levels after contaminated injuries.",
            "Well-established emergency safety profile.",
        ],
        "disadvantages": [
            "Lacks Diphtheria protection—Govt UIP replaced TT with Td.",
            "Severe contaminated wounds in unvaccinated patients also need Tetanus Ig.",
            "Over-frequent TT shots within 5 years can cause extra arm swelling.",
        ],
        "source_note": "MoHFW Td Transition Circular / CDSCO",
    },
]
