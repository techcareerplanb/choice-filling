#!/usr/bin/env python3
"""
Ingest Round 2 (2026) Seat Matrix CSVs for 5 States:
1. Rajasthan (rajasthan_seat_matrix_round_2_2026.csv)
2. Uttar Pradesh (up_seat_matrix_normalized_round_2_2026.csv)
3. Punjab (punjab_seat_matrix_round_2_2026.csv)
4. Haryana (haryana_seat_matrix_wide_round_2_2026.csv)
5. Uttarakhand (uttarakhand_seat_matrix_open_quota_round_2_2026.csv + uttarakhand_seat_matrix_state_quota_round_2_2026.csv)
"""

import os
import re
import csv
import json

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
RAW_DIR = os.path.join(ROOT_DIR, 'data/raw')
PROCESSED_DIR = os.path.join(ROOT_DIR, 'data/processed')

def clean(s):
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9]', ' ', (s or '').lower())).strip()

# Find global max ID in data/raw/*.json
global_max_id = 0
for fname in os.listdir(RAW_DIR):
    if fname.endswith('.json'):
        fpath = os.path.join(RAW_DIR, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                d = json.load(f)
                if isinstance(d, list):
                    for r in d:
                        if isinstance(r, dict) and isinstance(r.get('id'), int):
                            if r['id'] > global_max_id:
                                global_max_id = r['id']
        except Exception:
            pass

next_opt_id = max(global_max_id + 1, 882300)
print(f"Global max option ID: {global_max_id}. Starting new options at: {next_opt_id}\n")

# ==============================================================================
# STATE 1: RAJASTHAN
# ==============================================================================
print("=== [1/5] Processing Rajasthan Round 2 ===")
raj_raw_path = os.path.join(RAW_DIR, 'Rajasthan.json')
with open(raj_raw_path, 'r', encoding='utf-8') as f:
    raj_raw = json.load(f)

RAJ_COLLEGE_MAP = {
    clean("Dr SNMC Jodhpur"): 287,
    clean("GMC Kota"): 285,
    clean("JLN MC Ajmer"): 288,
    clean("RNT MC Udaipur"): 282,
    clean("SMS MC Jaipur"): 284,
    clean("SPMC Bikaner"): 283,
    clean("RUHS CMS Jaipur"): 293,
    clean("GMC Bhilwara"): 3445,
    clean("GMC Pali"): 3428,
    clean("JMC Jhalawar"): 286,
    clean("ESIC Alwar"): 6136,
    clean("GMC Bharatpur"): 3424,
    clean("Government Medical College, Bharatpur"): 3424,
    clean("Government Medical College, Rampura, Bharatpur"): 3424,
    clean("Govt Medical College, Rampura"): 3424,
    clean("GMC Churu"): 3425,
    clean("GMC Dungarpur"): 3426,
    clean("Govt DH Kekri"): 1437,
    clean("GH Barmer"): 754,
    clean("Govt Amrit Kaur Hosp Beawar Dist Ajmer"): 769,
    clean("Govt Mahatma Gandhi DH Banswara"): 773,
    clean("MGH Bhilwara"): 922,
    clean("Govt DH Bundi"): 730,
    clean("SSG Govt DH Chittorgarh"): 1186,
    clean("Govt. DB General DH Churu"): 771,
    clean("DH Dholpur"): 622,
    clean("GMC & Assoc. Hosp. Dungarpur"): 761,
    clean("Govt Dist civil Hosp Sri Ganganagar"): 772,
    clean("MGH Govt DH Hanumangarh Town"): 964,
    clean("General Hospital, Jalore"): 1436,
    clean("Govt BDK Hosp Jhunjhunu"): 770,
    clean("GH Karauli"): 710,
    clean("JLN Govt Dist. Hosp. Nagaur"): 838,
    clean("DH Pratapgarh"): 630,
    clean("RK Govt District Hospital Rajsamand"): 1049,
    clean("GH Sawai Madhopur"): 742,
    clean("SK Hospital Sikar"): 1087,
    clean("GH Sirohi"): 629,
    clean("Govt Dist Sadat Hosp. Tonk"): 1438,
    clean("Rajiv Gandhi Govt. GH Alwar"): 1065,
    clean("Govt. RDBP Jaipuria Hospital, Jaipur"): 777,
    clean("Pacific Medical College & Hospital, Udaipur"): 291,
    clean("Pacific Institute of Medical Sciences, Umarda, Udaipur"): 290,
    clean("Mahatma Gandhi Medical College and Hospital, Jaipur"): 289,
    clean("National Institute of Medical Sciences & Research, (NIMS) Jaipur"): 295,
    clean("Jaipur National University Institute of Medical Sciences and Resarch Centre, Jaipur"): 292,
    clean("Geetanjali Medical College & Hospital, Udaipur"): 294,
    clean("Dr S S Tantia Medical College Hospital & Research Centre, Sri Ganganagar"): 5749,
    clean("Ananta Institute of Medical Sciences & Research Centre, Rajsamand"): 1346,
    clean("American International Institute of Medical Sciences, Bedwas"): 1345,
    # 4 new colleges approved by user
    clean("GMC Sikar"): 6733,
    clean("GMC Alwar"): 6734,
    clean("JIET Medical College and Hospital, Jodhpur"): 6735,
    clean("Vyas Medical College, Jodhpur"): 6736
}

RAJ_NEW_COLLEGES_META = {
    6733: {"name": "Government Medical College, Sikar", "short_name": "Govt Med Coll, Sikar"},
    6734: {"name": "Government Medical College, Alwar", "short_name": "Govt Med Coll, Alwar"},
    6735: {"name": "JIET Medical College and Hospital, Jodhpur", "short_name": "JIET Med Coll, Jodhpur"},
    6736: {"name": "Vyas Medical College, Jodhpur", "short_name": "Vyas Med Coll, Jodhpur"}
}

RAJ_COURSE_MAP = {
    "DNB Emergency Medicine": 82,
    "MD (ANAESTHESIOLOGY)": 32,
    "MD (BIOCHEMISTRY)": 37,
    "MD (EMERGENCY MEDICINE)": 43,
    "MD (FAMILY MEDICINE)": 44,
    "MD (FORENSIC MEDICINE)": 45,
    "MD (GENERAL MEDICINE)": 46,
    "MD (GERIATRICS/GERIATRIC MEDICINE)": 47,
    "MD (HOSPITAL ADMINISTRATION)": 48,
    "MD (IMMUNOHAEMATOLOGY & BLOOD TRANSFUSION/ TRANSFUSION MEDICINE)": 49,
    "MD (LABORATORY MEDICINE)": 50,
    "MD (MICROBIOLOGY)": 51,
    "MD (NUCLEAR MEDICINE)": 52,
    "MD (PAEDIATRICS)": 53,
    "MD (PALLIATIVE MEDICINE)": 54,
    "MD (PATHOLOGY)": 55,
    "MD (PHARMACOLOGY)": 57,
    "MD (PHYSICAL MED. & REHABILITATION)": 58,
    "MD (PHYSIOLOGY)": 59,
    "MD (PREVENTIVE & SOCIAL MEDICINE (PSM)/ COMMUNITY MEDICINE)": 63,
    "MD (PSYCHIATRY)": 60,
    "MD (RADIO-DIAGNOSIS/ RADIOLOGY)": 62,
    "MD (RADIOTHERAPY/ RADIATION ONCOLOGY)": 61,
    "MD (RESPIRATORY MEDICINE/T.B. & CHEST/ TUBERCULOSIS & RESPIRATORY DISEASES)": 67,
    "MD (SKIN & V.D./DERMATOLOGY VEN. & LEPROSY)": 42,
    "MD (TROPICAL MEDICINE)": 66,
    "MD/MS (ANATOMY)": 34,
    "MS (E.N.T./ OTORHINOLARYNGOLOGY)": 68,
    "MS (GENERAL SURGERY)": 69,
    "MS (OBSTETRICS & GYNAECOLOGY)": 70,
    "MS (OPHTHALMOLOGY)": 71,
    "MS (ORTHOPAEDICS)": 72,
    "MS (TRAUMATOLOGY & SURGERY)": 73,
    "Post MBBS Diploma Anaesthesia": 146,
    "Post MBBS Diploma ENT": 147,
    "Post MBBS Diploma Family Medicine": 148,
    "Post MBBS Diploma Obs & Gyne": 149,
    "Post MBBS Diploma Ophthalmology": 150,
    "Post MBBS Diploma Paediatrics": 151,
    "Post MBBS Diploma TB & Chest": 153
}

def get_raj_quota(college_type, quota_name):
    if college_type == 'Government':
        return {
            "id": 106,
            "name": "Rajasthan Govt Seats - Govt Quota",
            "short_name": "RAJ Govt - Govt Quota",
            "tooltip_content": None,
            "tooltip_content_html": None,
            "master_quota": "Rajasthan Govt Seats"
        }
    if college_type in ('RUHS-CMS', 'Society'):
        if 'Management' in quota_name:
            return {
                "id": 506,
                "name": "Rajasthan Govt Seats - Management Quota",
                "short_name": "RAJ Govt - Mgmt Quota",
                "tooltip_content": None,
                "tooltip_content_html": None,
                "master_quota": "Rajasthan Govt Seats"
            }
        return {
            "id": 106,
            "name": "Rajasthan Govt Seats - Govt Quota",
            "short_name": "RAJ Govt - Govt Quota",
            "tooltip_content": None,
            "tooltip_content_html": None,
            "master_quota": "Rajasthan Govt Seats"
        }
    if college_type == 'Private':
        if quota_name == 'All India Nature':
            return {
                "id": 107,
                "name": "Rajasthan Private Seats - All India (Eligibility)",
                "short_name": "RAJ Priv-All India",
                "tooltip_content": None,
                "tooltip_content_html": None,
                "master_quota": "Rajasthan Private Seats"
            }
        if quota_name == 'State Quota':
            return {
                "id": 108,
                "name": "Rajasthan Private Seats - Govt Quota",
                "short_name": "RAJ Priv-Govt Quota",
                "tooltip_content": None,
                "tooltip_content_html": None,
                "master_quota": "Rajasthan Private Seats"
            }
        if quota_name == 'Management Quota':
            return {
                "id": 109,
                "name": "Rajasthan Private Seats - Management Quota",
                "short_name": "RAJ Priv-Mgmt Quota",
                "tooltip_content": None,
                "tooltip_content_html": None,
                "master_quota": "Rajasthan Private Seats"
            }
    if college_type == 'Government Hospital':
        return {
            "id": 178,
            "name": "Rajasthan DNB Inservice Seats",
            "short_name": "Raj DNB Serv",
            "tooltip_content": None,
            "tooltip_content_html": None,
            "master_quota": "Rajasthan DNB Inservice Seats"
        }
    return None

raj_inst_map = {}
raj_course_map = {}
raj_existing_keys = set()
raj_option_map = {}

for r in raj_raw:
    if r.get('institute'):
        raj_inst_map[r['institute']['id']] = r['institute']
    if r.get('course'):
        raj_course_map[r['course']['id']] = r['course']
    key = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}_{r.get('category')}"
    raj_existing_keys.add(key)
    triplet = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}"
    if triplet not in raj_option_map or r.get('category') == 'GEN':
        raj_option_map[triplet] = r['id']

raj_seat_matrix_r2 = []
raj_new_options_count = 0

with open(os.path.join(RAW_DIR, 'rajasthan_seat_matrix_round_2_2026.csv'), 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        inst_id = RAJ_COLLEGE_MAP.get(clean(row['college']))
        course_id = RAJ_COURSE_MAP.get(row['course'].strip())
        quota_obj = get_raj_quota(row['college_type'].strip(), row['quota'].strip())
        seats = int(row['seats'])

        if not inst_id or not course_id or not quota_obj:
            print(f"[WARN] Skipping unmatched row in Rajasthan CSV: {row}")
            continue

        triplet = f"{inst_id}_{course_id}_{quota_obj['id']}"
        choice_key = f"{triplet}_GEN"
        opt_id = raj_option_map.get(triplet)

        if choice_key not in raj_existing_keys:
            opt_id = next_opt_id
            next_opt_id += 1
            raj_option_map[triplet] = opt_id
            raj_existing_keys.add(choice_key)

            sample = next((x for x in raj_raw if x.get('institute', {}).get('id') == inst_id), None)
            inst_obj = raj_inst_map.get(inst_id) or {
                "id": inst_id,
                "name": RAJ_NEW_COLLEGES_META.get(inst_id, {}).get("name", row['college']),
                "short_name": RAJ_NEW_COLLEGES_META.get(inst_id, {}).get("short_name", row['college']),
                "logo_url": None,
                "district": None
            }
            crs_obj = raj_course_map.get(course_id) or {
                "id": course_id,
                "name": row['course'].strip(),
                "short_name": row['course'].strip()
            }

            new_choice = {
                "id": opt_id,
                "state": "Rajasthan",
                "institute": inst_obj,
                "course": crs_obj,
                "quota": quota_obj,
                "category": "GEN",
                "counselling": {"id": 25, "name": "Rajasthan - PG Medical", "short_name": "RJSTHN PG"},
                "fee_id": sample.get('fee_id') if sample else None,
                "fee": sample.get('fee') if sample else None,
                "stipend_year_1": sample.get('stipend_year_1') if sample else None,
                "bond_years": sample.get('bond_years') if sample else None,
                "bond_penalty": sample.get('bond_penalty') if sample else None,
                "beds": sample.get('beds') if sample else "-",
                "choice_list_count": 0
            }
            raj_raw.append(new_choice)
            raj_new_options_count += 1

        raj_seat_matrix_r2.append({
            "optionId": opt_id,
            "instituteId": inst_id,
            "courseId": course_id,
            "quotaId": quota_obj['id'],
            "instituteCode": "",
            "instituteName": row['college'].strip(),
            "programRaw": row['course'].strip(),
            "totalSeats": seats,
            "categorySeats": {"1": seats},
            "year": 2026,
            "round": 2,
            "sourceType": row['quota'].strip(),
            "source": "Rajasthan State Counselling"
        })

print(f"Rajasthan: Created {len(raj_seat_matrix_r2)} seat matrix entries (R2). Added {raj_new_options_count} new choices.")
with open(raj_raw_path, 'w', encoding='utf-8') as f:
    json.dump(raj_raw, f, indent=2, ensure_ascii=False)


# ==============================================================================
# STATE 2: UTTAR PRADESH
# ==============================================================================
print("\n=== [2/5] Processing Uttar Pradesh Round 2 ===")
up_raw_path = os.path.join(RAW_DIR, 'Uttar pradesh.json')
with open(up_raw_path, 'r', encoding='utf-8') as f:
    up_raw = json.load(f)

# Update UP categories.json with ST-PH (ID 17)
up_cats_path = os.path.join(PROCESSED_DIR, 'Uttar pradesh/categories.json')
with open(up_cats_path, 'r', encoding='utf-8') as f:
    up_cats = json.load(f)
if not any(c['id'] == 17 for c in up_cats):
    up_cats.append({"id": 17, "name": "ST-PH"})
    with open(up_cats_path, 'w', encoding='utf-8') as f:
        json.dump(up_cats, f, indent=2, ensure_ascii=False)
    print("Added ST-PH (ID 17) to data/processed/Uttar pradesh/categories.json")

UP_EXACT_MAP = {
    "AUTONOMOUS MEDICAL COLLEGE, AYODHYA": 512,
    "AUTONOMOUS MEDICAL COLLEGE, BAHRAICH": 5334,
    "AUTONOMOUS MEDICAL COLLEGE, BASTI": 5330,
    "AUTONOMOUS MEDICAL COLLEGE, DEORIA": 5336,
    "AUTONOMOUS MEDICAL COLLEGE, ETAH": 3501,
    "AUTONOMOUS MEDICAL COLLEGE, FATEHPUR": 6141,
    "AUTONOMOUS MEDICAL COLLEGE, FIROZABAD": 5332,
    "AUTONOMOUS MEDICAL COLLEGE, GHAZIPUR": 6410,
    "AUTONOMOUS MEDICAL COLLEGE, HARDOI": 3502,
    "AUTONOMOUS MEDICAL COLLEGE, JAUNPUR": 5337,
    "AUTONOMOUS MEDICAL COLLEGE, MIRZAPUR": 6143,
    "AUTONOMOUS MEDICAL COLLEGE, PRATAPGARH": 6375,
    "AUTONOMOUS MEDICAL COLLEGE, SHAHJAHANPUR": 5333,
    "AUTONOMOUS MEDICAL COLLEGE, SIDDHARTHNAGAR": 6140,
    "BABA RAGHAV DAS MEDICAL COLLEGE, GORAKHPUR": 380,
    "CAREER INSTITUTE OF MEDICAL SCIENCES, LKO": 395,
    "CAREER INSTITUTE OF MEDICAL SCIENCES, LKO (MUSLIM MINORITY)": 395,
    "DR. RAM MANOHAR LOHIA INSTITUTE OF MEDICAL SCIENCES, LUCKNOW": 400,
    "ERA MEDICAL COLLEGE LUCKNOW": 374,
    "ERA MEDICAL COLLEGE LUCKNOW (MUSLIM MINORITY)": 374,
    "F.H. MEDICAL COLLEGE & HOSPITAL, AGRA": 389,
    "F.H. MEDICAL COLLEGE & HOSPITAL, AGRA (MUSLIM MINORITY)": 389,
    "G.S. MEDICAL COLLEGE, HAPUR": 1930,
    "GANESH SHANKAR VIDYARTHI MEMORIAL MEDICAL COLLEGE, KANPUR": 376,
    "GOVERNMENT INSTITUTE OF MEDICAL SCIENCES, GREATER NOIDA": 755,
    "GOVERNMENT MEDICAL COLLEGE, AMBEDKAR NAGAR": 1476,
    "GOVERNMENT MEDICAL COLLEGE, AZAMGARH": 1354,
    "GOVERNMENT MEDICAL COLLEGE, BADAUN": 1475,
    "GOVERNMENT MEDICAL COLLEGE, BANDA": 1353,
    "GOVERNMENT MEDICAL COLLEGE, JALAUN": 1944,
    "GOVERNMENT MEDICAL COLLEGE, KANNAUJ": 2339,
    "GOVERNMENT MEDICAL COLLEGE, SAHARANPUR": 1355,
    "HERITAGE MEDICAL COLLEGE, VARANASI": 388,
    "HIND MEDICAL COLLEGE BARABANKI": 398,
    "HIND MEDICAL COLLEGE, SITAPUR": 391,
    "INSTITUTE OF MENTAL HEALTH & HOSPITAL, AGRA": 404,
    "INTEGRAL INSTITUTE OF MEDICAL SCIENCES, LUCKNOW": 390,
    "INTEGRAL INSTITUTE OF MEDICAL SCIENCES, LUCKNOW (MUSLIM MINORITY)": 390,
    "K.D. MEDICAL COLLEGE, MATHURA": 1356,
    "K.M. MEDICAL COLLEGE, MATHURA": 1357,
    "KING GEORGES MEDICAL UNIVESITY, LUCKNOW": 372,
    "LALA LAJPAT RAI MEMORIAL MEDICAL COLLEGE, MEERUT": 373,
    "MAHARANI LAXMI BAI MEDICAL COLLEGE, JHANSI": 377,
    "MAYO INSTITUTE OF MEDICAL SCIENCE, BARABANKI": 392,
    "MOTI LAL NEHRU MEDICAL COLLEGE, PRAYAGRAJ": 375,
    "MUZAFFAR NAGAR MEDICAL COLLEGE MUZAFFAR NAGAR": 382,
    "NARAINA MEICAL COLLEGE & RESEARCH CENTRE, KANPUR": 6342,
    "NATIONAL CAPITAL MEDICAL COLLEGE, MEERUT": 1931,
    "NOIDA INTERNATIONAL INSTITUTE OF MEDICAL SCIENCES, GREATER NOIDA": 5742,
    "POST GRADUATE INSTITUTE OF CHILD HEALTH, NOIDA": 394,
    "PRASAD MEDICAL COLLEGE, LUCKNOW": 1929,
    "RAJSHREE MEDICAL RESEARCH INSTITUTE BAREILLY": 393,
    "RAMA MEDICAL COLLEGE HOSPITAL & RESEARCH CENTRE, HAPUR": 399,
    "RAMA MEDICAL COLLEGE KANPUR": 396,
    "REGIONAL INSTITUTE OF OPHTHALMOLOGY, SITAPUR": 387,
    "ROHILKHAND MEDICAL COLLEGE, BAREILLY": 383,
    "SANJAY GANDHI POSTGRADUATE INSTITUTE OF MEDICAL SCIENCE, LUCKNOW": 379,
    "SARASWATI INSTITUTE OF MEDICAL SCIENCES HAPUR": 384,
    "SARASWATI MEDICAL COLLEGE, UNNAO": 6369,
    "SAROJINI NAIDU MEDICAL COLLGE, AGRA": 369,
    "SCHOOL OF MEDICAL SCIENCES & RESEARCH, SHARDA UNIVERSITY G. NOIDA": 385,
    "SHRI RAM MURTI MEDICAL SCIENCES BARILLY": 402,
    "SKS HOSPITAL MEDICAL COLLEGE & RESEARCH CENTER, MATHURA": 6370,
    "SUBHARATI MEDICAL COLLEGE, MEERUT": 381,
    "T.S. MISHRA MEDICAL COLLEGE & HOSPITAL, LUCKNOW": 397,
    "TEERTHANKER MAHAVEER UNIVERSITY, MORADABAD": 378,
    "TEERTHANKER MAHAVEER UNIVERSITY, MORADABAD (JAIN MINORITY)": 378,
    "UNITED MEDICAL COLLEGE, PRAYAGRAJ": 3435,
    "UTTAR PRADESH UNIVERSITY OF MEDICAL SCIENCES, SAIFAI, ETAWAH": 5308,
    "VARUNARJUN MEDICAL COLLEGE, SHAHAJANPUR": 1358,
    "VENKATESHWARA MEDICAL COLLEGE, AMROHA": 1359,
    # Pilibhit matches existing 6265
    "AUTONOMOUS MEDICAL COLLEGE, PILIBHIT": 6265,
    # 8 new colleges approved by user
    "AUTONOMOUS MEDICAL COLLEGE, SULTANPUR": 6737,
    "AUTONOMOUS MEDICAL COLLEGE, CHANDAULI": 6738,
    "AUTONOMOUS MEDICAL COLLEGE, BULANDSAHAR": 6739,
    "KSSS CANCER INSTITUTE, LUCKNOW": 6740,
    "AJAY SANGAAL INSTITUTE OF MEDICAL SCIENCES AND AYUSHMAN HOSPITAL SHAMLI (UP)": 6741,
    "KMC MEDICAL COLLEGE & HOSPITAL, MAHARAJGANJ, UTTAR PRADESH": 6742,
    "DR. B.S. KUSHWAH MEDICAL COLLEGE, KANPUR": 6743,
    "SHRI SIDDHI VINAYAK MEDICAL COLLEGE & HOSPITAL SAMBHAL (UP) 244302": 6744
}

UP_NEW_COLLEGES_META = {
    6737: {"name": "Autonomous State Medical College, Sultanpur", "short_name": "ASMC, Sultanpur"},
    6738: {"name": "Autonomous State Medical College, Chandauli", "short_name": "ASMC, Chandauli"},
    6739: {"name": "Autonomous State Medical College, Bulandshahr", "short_name": "ASMC, Bulandshahr"},
    6740: {"name": "Kalyan Singh Super Speciality Cancer Institute, Lucknow", "short_name": "KSSSCI, Lucknow"},
    6741: {"name": "Ajay Sangal Institute of Medical Sciences and Ayushman Hospital, Shamli", "short_name": "Ajay Sangal IMS, Shamli"},
    6742: {"name": "KMC Medical College & Hospital, Maharajganj", "short_name": "KMC Med Coll, Maharajganj"},
    6743: {"name": "Dr. B.S. Kushwah Medical College, Kanpur", "short_name": "Dr BS Kushwah MC, Kanpur"},
    6744: {"name": "Shri Siddhi Vinayak Medical College & Hospital, Sambhal", "short_name": "Shri Siddhi Vinayak MC, Sambhal"}
}

UP_COURSE_MAP = {
    "MD ANAESTHESIA": 32,
    "MS ANATOMY": 34,
    "MD BIOCHEMISTRY": 37,
    "MD COMMUNITY MEDICINE": 63,
    "MD DERMATOLOGY": 42,
    "MD EMERGENCY MEDICINE": 43,
    "MS ENT": 68,
    "MD FORENSIC MEDICINE": 45,
    "MD GENERAL MEDICINE": 46,
    "MS GENERAL SURGERY": 69,
    "MD Hospital Administration": 48,
    "MD IMMUNOHAEMATOLOGY & BLOOD TRANSFUISION": 49,
    "MD Lab Medicine": 50,
    "MD MICROBIOLOGY": 51,
    "MD NUCLEAR MEDICINE": 52,
    "MS OBSTETRICS & GYNAECOLOGY": 70,
    "MS OPHTHALMOLOGY": 71,
    "MS ORTHOPAEDICS": 72,
    "MD PAEDIATRICS": 53,
    "MD PATHOLOGY": 55,
    "MD PHARMACOLOGY": 57,
    "MD PHYSICAL MEDICINE AND REHABILITATION": 58,
    "MD PHYSIOLOGY": 59,
    "MD PSYCHIATRY": 60,
    "MD RADIATION ONCOLOGY": 61,
    "MD RADIODIAGNOSIS": 62,
    "MD RESPIRATORY MEDICINE": 67,
    "MD Sports Medicine": 64,
    "MD TRAUMATOLOGY & SURGERY": 73,
    "MD Palliative Medicine": 54,
    "DA": 1,
    "DCH": 3,
    "DGO": 18,
    "DLO": 21,
    "DMRD": 27,
    "DVD": 6,
    "D ORTH": 20
}

UP_CAT_MAPPING = {
    "UR OP": ("1", "UR"),
    "EW OP": ("4", "EW"),
    "BC OP": ("5", "BC"),
    "BS OP": ("8", "BS"),
    "SC OP": ("9", "SC"),
    "ST OP": ("11", "ST"),
    "BC PH": ("12", "BC-PH"),
    "SS OP": ("13", "SS"),
    "SC PH": ("14", "SC-PH"),
    "UR PH": ("15", "UR-PH"),
    "EW PH": ("16", "EW-PH"),
    "ST PH": ("17", "ST-PH")
}

def get_up_quota(college_type, college_name):
    if college_type == 'Govt.':
        return {
            "id": 115,
            "name": "Uttar Pradesh Govt Quota",
            "short_name": "UP-Govt Quota",
            "tooltip_content": None,
            "tooltip_content_html": None,
            "master_quota": "Uttar Pradesh Govt Quota"
        }
    if 'MINORITY' in college_name:
        return {
            "id": 117,
            "name": "Uttar Pradesh Private Seats - Minority Quota",
            "short_name": "UP Priv-Min. Quota",
            "tooltip_content": None,
            "tooltip_content_html": None,
            "master_quota": "Uttar Pradesh Private Seats"
        }
    return {
        "id": 116,
        "name": "Uttar Pradesh Private Seats - Open Quota",
        "short_name": "UP Priv-Open Quota",
        "tooltip_content": None,
        "tooltip_content_html": None,
        "master_quota": "Uttar Pradesh Private Seats"
    }

up_inst_map = {}
up_course_map = {}
up_existing_keys = set()
up_option_map = {}

for r in up_raw:
    if r.get('institute'):
        up_inst_map[r['institute']['id']] = r['institute']
    if r.get('course'):
        up_course_map[r['course']['id']] = r['course']
    key = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}_{r.get('category')}"
    up_existing_keys.add(key)
    triplet = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}"
    if triplet not in up_option_map or r.get('category') == 'UR':
        up_option_map[triplet] = r['id']

# Group normalized UP rows by (college, course, quota)
up_grouped = {}
with open(os.path.join(RAW_DIR, 'up_seat_matrix_normalized_round_2_2026.csv'), 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        col = row['college'].strip()
        crs = row['course'].strip()
        q = row['quota'].strip()
        col_type = row['college_type'].strip()
        cat = row['category'].strip()
        seats = int(row['seats'])
        if seats <= 0:
            continue

        key = (col, crs, col_type)
        if key not in up_grouped:
            up_grouped[key] = []
        up_grouped[key].append((cat, seats))

up_seat_matrix_r2 = []
up_new_options_count = 0

for (col, crs, col_type), cat_seats in up_grouped.items():
    inst_id = UP_EXACT_MAP.get(col)
    course_id = UP_COURSE_MAP.get(crs)
    quota_obj = get_up_quota(col_type, col)

    if not inst_id or not course_id or not quota_obj:
        print(f"[WARN] Skipping unmatched group in UP: {col} | {crs}")
        continue

    triplet = f"{inst_id}_{course_id}_{quota_obj['id']}"
    opt_id = up_option_map.get(triplet)

    category_seats = {}
    categories_to_ensure = []

    for cat_raw, seats in cat_seats:
        cat_info = UP_CAT_MAPPING.get(cat_raw)
        if cat_info:
            cat_id_str, raw_cat_name = cat_info
            category_seats[cat_id_str] = category_seats.get(cat_id_str, 0) + seats
            categories_to_ensure.append(raw_cat_name)

    total_seats = sum(category_seats.values())

    # Ensure choices exist in UP raw for these categories
    sample = next((x for x in up_raw if x.get('institute', {}).get('id') == inst_id), None)
    inst_obj = up_inst_map.get(inst_id) or {
        "id": inst_id,
        "name": UP_NEW_COLLEGES_META.get(inst_id, {}).get("name", col),
        "short_name": UP_NEW_COLLEGES_META.get(inst_id, {}).get("short_name", col),
        "logo_url": None,
        "district": None
    }
    crs_obj = up_course_map.get(course_id) or {
        "id": course_id,
        "name": crs,
        "short_name": crs
    }

    for cat_name in set(categories_to_ensure):
        choice_key = f"{triplet}_{cat_name}"
        if choice_key not in up_existing_keys:
            this_opt_id = next_opt_id
            next_opt_id += 1
            if not opt_id:
                opt_id = this_opt_id
            up_option_map[triplet] = this_opt_id
            up_existing_keys.add(choice_key)

            new_choice = {
                "id": this_opt_id,
                "state": "Uttar Pradesh",
                "institute": inst_obj,
                "course": crs_obj,
                "quota": quota_obj,
                "category": cat_name,
                "counselling": {"id": 32, "name": "Uttar Pradesh - PG Medical", "short_name": "UP PG"},
                "fee_id": sample.get('fee_id') if sample else None,
                "fee": sample.get('fee') if sample else None,
                "stipend_year_1": sample.get('stipend_year_1') if sample else None,
                "bond_years": sample.get('bond_years') if sample else None,
                "bond_penalty": sample.get('bond_penalty') if sample else None,
                "beds": sample.get('beds') if sample else "-",
                "choice_list_count": 0
            }
            up_raw.append(new_choice)
            up_new_options_count += 1

    if not opt_id:
        opt_id = next_opt_id
        next_opt_id += 1
        up_option_map[triplet] = opt_id

    up_seat_matrix_r2.append({
        "optionId": opt_id,
        "instituteId": inst_id,
        "courseId": course_id,
        "quotaId": quota_obj['id'],
        "instituteCode": "",
        "instituteName": col,
        "programRaw": crs,
        "totalSeats": total_seats,
        "categorySeats": category_seats,
        "year": 2026,
        "round": 2,
        "sourceType": quota_obj['name'],
        "source": "UP DGME State Counselling"
    })

print(f"Uttar Pradesh: Created {len(up_seat_matrix_r2)} seat matrix entries (R2). Added {up_new_options_count} new choices.")
with open(up_raw_path, 'w', encoding='utf-8') as f:
    json.dump(up_raw, f, indent=2, ensure_ascii=False)


# ==============================================================================
# STATE 3: PUNJAB
# ==============================================================================
print("\n=== [3/5] Processing Punjab Round 2 ===")
pb_raw_path = os.path.join(RAW_DIR, 'Punjab.json')
with open(pb_raw_path, 'r', encoding='utf-8') as f:
    pb_raw = json.load(f)

PB_COLLEGE_MAP = {
    clean("Adesh Institute of Medical Sciences & Research, Bathinda"): 280,
    clean("CIVIL HOSPITAL GURDASPUR NEAR BY PASS JEEVANWAL BABRI, GURDASPUR PUNJAB-143521"): 3506,
    clean("CIVIL HOSPITAL KAPURTHALA, SULTANPUR ROAD PUNJAB"): 3507,
    clean("CIVIL HOSPITAL MALERKOTLA, RAILWAY ROAD, PUNJAB"): 6233,
    clean("CIVIL HOSPITAL PATHANKOT, PUNJAB"): 3612,
    clean("CIVIL HOSPITAL, JALANDAHAR ROAD, HOSHIARPUR"): 3509,
    clean("Christian Medical College, Ludhiana"): 277,
    clean("DISRICT HOSPITAL FAZILKA, SULLEMANI BORDER ROAD, NEAR COURT COMPLEX FAZILKA"): 6237,
    clean("DISRICT HOSPITAL TARNTARAN"): 6238,
    clean("DISRICT HOSPITAL, MAIN BAZAAR MOGA, PUNJAB"): 6239,
    clean("DISTRICT HOSPITAL FARIDKOT, CIVIL HOSPITAL FARIDKOT, PUNJAB-151203"): 3109,
    clean("DISTRICT HOSPITAL NAWANSHAHAR VPO BARNALA KALAN, CHANDIGARH ROAD, SBS NAGAR, PUNJAB"): 3515,
    clean("DISTRICT HOSPITAL, PHASE-6, SAS NAGAR, MOHALI, PUNJAB"): 3514,
    clean("Dayanand Medical College and Hospital Ludhiana"): 275,
    clean("Dr.B.R Ambedkar State Institute of Medical Sciences S.A.S Nagar,Mohali"): 3517,
    clean("Gian Sagar Medical College & Hospital, Banur"): 281,
    clean("Government Medical College, Amritsar"): 273,
    clean("Government Medical College, Patiala"): 278,
    clean("Guru Gobind Singh Medical College Faridkot"): 276,
    clean("Homi Bhabha Cancer Hospital,Sangrur"): 1941,
    clean("INSTITUTE OF MENTAL HEALTH, GOVT. MENTAL HEALTH HOSPITAL, AMRITSAR"): 817,
    clean("JBMM DISTRICT HOSPITAL RAM BAGH PHATAK, NANDARI CINEMA CHOWK, AMRITSAR"): 836,
    clean("LORD MAHAVIR CIVIL HOSPITAL, OLD JAIL ROAD, LUDHIANA"): 902,
    clean("MATA KAUSHALYA GOVT. HOSPITAL, NEAR COURT COMPLEX LAHORI GATE, PATIALA"): 938,
    clean("Netaji Subhas National Institute of Sports, Patiala"): 279,
    clean("SBLS CIVIL HOSPITAL, JAIL ROAD, NEAR JYOTI CHOWK, JALANDHAR"): 1120,
    clean("SDH Phagwara"): 6395,
    clean("SDH RAJPURA, RAJPURA TOWN PUNJAB"): 6240,
    clean("SHAHEED BHAI MANI SINGH DISTRICT HOSPITAL, OPP. POLICE LINE, MANSA ROAD, BATHINDA"): 1125,
    clean("Sri Guru Ram Das Institute of Medical Sciences and Research Amritsar"): 274,
    # 2 from All-India
    clean("CIVIL HOSPITAL ROPAR, PUNJAB"): 6235,
    clean("CIVIL HOSPITAL, WATER WORKS ROAD, MANSA, PUNJAB"): 6236,
    # 1 new college approved by user
    clean("Civil Hospital, Muktsar Sahib"): 6745
}

PB_NEW_COLLEGES_META = {
    6235: {"name": "Civil Hospital, Ropar, Punjab-140001", "short_name": "Civil Hosp, Ropar"},
    6236: {"name": "Civil Hospital, Mansa, Punjab-151505", "short_name": "Civil Hosp, Mansa"},
    6745: {"name": "Civil Hospital, Muktsar Sahib", "short_name": "Civil Hosp, Muktsar"}
}

PB_BRANCH_MAP = {
    # MD/MS
    "MD/MS Anaesthesia": 32,
    "MD/MS Anatomy": 34,
    "MD/MS Biochemistry": 37,
    "MD/MS Community Medicine": 63,
    "MD/MS DA": 1,
    "MD/MS DCH": 3,
    "MD/MS Dermatology Venerology & Leprosy": 42,
    "MD/MS ENT": 68,
    "MD/MS Otorhinolaryngology (ENT)": 68,
    "MD/MS Emergency Medicine": 43,
    "MD/MS Family Medicine": 44,
    "MD/MS Forensic Medicine": 45,
    "MD/MS General Medicine": 46,
    "MD/MS General Surgery": 69,
    "MD/MS Immuno Haematology & Blood Transfusion": 49,
    "MD/MS Microbiology": 51,
    "MD/MS Obst. & Gynae": 70,
    "MD/MS Opthalmology": 71,
    "MD/MS Orthopaedics": 72,
    "MD/MS Paediatrics": 53,
    "MD/MS Pathology": 55,
    "MD/MS Pharmacology": 57,
    "MD/MS Physiology": 59,
    "MD/MS Post Graduation Diploma in Sports Medicine": 28,
    "MD/MS Preventive & social Medicine": 63,
    "MD/MS Psychiatry": 60,
    "MD/MS Radiation Oncology": 61,
    "MD/MS Radio-diagnosis": 62,
    "MD/MS Radiotherapy": 61,
    "MD/MS Tuberculosis & Respiratory Medicine": 67,
    # Post MBBS DNB
    "Post MBBS DNB Anaesthesia": 77,
    "Post MBBS DNB ENT": 95,
    "Post MBBS DNB Family Medicine": 83,
    "Post MBBS DNB General Medicine": 85,
    "Post MBBS DNB General Surgery": 86,
    "Post MBBS DNB Obst. & Gynae": 92,
    "Post MBBS DNB Opthalmology": 93,
    "Post MBBS DNB Orthopaedics": 94,
    "Post MBBS DNB Paediatrics": 97,
    "Post MBBS DNB Psychiatry": 103,
    "Post MBBS DNB Respiratory Medicine": 106,
    # Post MBBS Diploma
    "Post MBBS Diploma Anaesthesiology": 146,
    "Post MBBS Diploma Obst. & Gynae": 149,
    "Post MBBS Diploma Paediatrics": 151,
    "Post MBBS Diploma Radio-diagnosis": 152,
    "Post MBBS Diploma Tuberculosis and chest Disease": 153
}

PB_QUOTA_OBJS = {
    177: {"id": 177, "name": "Punjab DNB Inservice Seats", "short_name": "PB DNB Serv", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Punjab DNB Inservice Seats"},
    551: {"id": 551, "name": "Punjab Domicile Seats", "short_name": "PB Govt-All", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Punjab State Quota"},
    552: {"id": 552, "name": "Punjab Adesh Institutional Preference Quota", "short_name": "PB Adesh-IP", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Punjab State Quota"},
    553: {"id": 553, "name": "Punjab BFUHS Institutional Preference Quota", "short_name": "PB BFUHS-IP", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Punjab State Quota"},
    554: {"id": 554, "name": "Punjab SGRD Institutional Preference Quota", "short_name": "PB SGRD-IP", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Punjab State Quota"},
    555: {"id": 555, "name": "Punjab CMC Minority Quota (Category B)", "short_name": "PB CMC-Minority", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Punjab State Quota"},
    556: {"id": 556, "name": "Punjab SGRD Sikh Minority Quota", "short_name": "PB SGRD-Minority", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Punjab State Quota"},
    557: {"id": 557, "name": "Punjab NRI Quota", "short_name": "PB NRI Quota", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Punjab State Quota"},
    558: {"id": 558, "name": "Punjab Sikh Minority NRI Quota", "short_name": "PB SGRD NRI", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Punjab State Quota"},
    559: {"id": 559, "name": "Punjab Open Quota (All India Basis)", "short_name": "Punjab Open Quota (AI Basis)", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Punjab Open Quota"}
}

def get_pb_quota(college_id, quota_name, cat_name):
    # District / Civil Hospitals
    if college_id in [3506, 3507, 6233, 3612, 3509, 6237, 6238, 6239, 3109, 3515, 3514, 836, 902, 938, 1120, 6395, 6240, 1125, 6235, 6236, 6745]:
        return PB_QUOTA_OBJS[177]

    # GMC Amritsar, Patiala, Faridkot, Mohali, Homi Bhabha, IMH Amritsar, NIS Patiala
    if college_id in [273, 278, 276, 3517, 1941, 817, 279]:
        if cat_name in ['IP', 'PWD (IP)', 'EWS (IP)']:
            return PB_QUOTA_OBJS[553]
        return PB_QUOTA_OBJS[551]

    # DMC Ludhiana (275)
    if college_id == 275:
        if quota_name in ['Government Quota', 'Government Quota (IP)']:
            if cat_name in ['IP', 'PWD (IP)']:
                return PB_QUOTA_OBJS[553]
            return PB_QUOTA_OBJS[551]
        if quota_name == 'Management Quota':
            if cat_name == 'NRI':
                return PB_QUOTA_OBJS[557]
            return PB_QUOTA_OBJS[559]

    # CMC Ludhiana (277)
    if college_id == 277:
        if quota_name == 'Minority Quota':
            return PB_QUOTA_OBJS[555]
        if quota_name == 'NRI Quota':
            return PB_QUOTA_OBJS[557]
        if quota_name == 'A':
            if cat_name == 'IP':
                return PB_QUOTA_OBJS[553]
            return PB_QUOTA_OBJS[551]

    # SGRD Amritsar (274)
    if college_id == 274:
        if quota_name == 'General Quota as per Punjab Govt. Notification':
            if cat_name in ['IP', 'PWD (IP)']:
                return PB_QUOTA_OBJS[554]
            if cat_name == 'NRI':
                return PB_QUOTA_OBJS[557]
            return PB_QUOTA_OBJS[551]
        if quota_name in ['Sikh Minority Seats', 'Sikh Minority Management Seats']:
            if cat_name == 'NRI':
                return PB_QUOTA_OBJS[558]
            return PB_QUOTA_OBJS[556]

    # Adesh Bathinda (280)
    if college_id == 280:
        if quota_name == 'General Merit (50%)':
            return PB_QUOTA_OBJS[552]
        return PB_QUOTA_OBJS[559]

    # Gian Sagar (281)
    if college_id == 281:
        if quota_name == 'Government Quota':
            if cat_name in ['IP', 'PWD (IP)']:
                return PB_QUOTA_OBJS[553]
            return PB_QUOTA_OBJS[551]
        if quota_name == 'Management Quota':
            if cat_name == 'NRI':
                return PB_QUOTA_OBJS[557]
            return PB_QUOTA_OBJS[559]

    return PB_QUOTA_OBJS[551]

PB_CAT_MAP = {
    'General Category': ('1', 'GEN'),
    'Christian': ('1', 'GEN'),
    'IP': ('2', 'GEN-IP'),
    'Backward Classes': ('3', 'BC'),
    'Scheduled Caste': ('4', 'SC'),
    'EWS (IP)': ('5', 'EWS-IP'),
    'NRI': ('6', 'NRI-I'),
    'PWD (IP)': ('8', 'GEN-PwD-IP'),
    'Persons with Disability': ('9', 'GEN-PwD')
}

pb_inst_map = {}
pb_course_map = {}
pb_existing_keys = set()
pb_option_map = {}

for r in pb_raw:
    if r.get('institute'):
        pb_inst_map[r['institute']['id']] = r['institute']
    if r.get('course'):
        pb_course_map[r['course']['id']] = r['course']
    key = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}_{r.get('category')}"
    pb_existing_keys.add(key)
    triplet = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}"
    if triplet not in pb_option_map or r.get('category') == 'GEN':
        pb_option_map[triplet] = r['id']

# Group Punjab rows by (college, branch, quota_id)
pb_grouped = {}
with open(os.path.join(RAW_DIR, 'punjab_seat_matrix_round_2_2026.csv'), 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        crs_type = row['course'].strip()
        branch = row['branch'].strip()
        # Exclude Ultrasonography training as requested by user
        if crs_type == 'Six months Training in Ultrasonography' or 'Ultrasonography' in branch:
            continue

        col = row['college'].strip()
        quota_str = row['quota'].strip()
        cat_str = row['category'].strip()
        vacant = int(row['vacant_seats'])

        inst_id = PB_COLLEGE_MAP.get(clean(col))
        course_id = PB_BRANCH_MAP.get(branch)
        quota_obj = get_pb_quota(inst_id, quota_str, cat_str) if inst_id else None

        if not inst_id or not course_id or not quota_obj:
            print(f"[WARN] Skipping unmatched Punjab row: {col} | {branch}")
            continue

        gkey = (inst_id, col, course_id, branch, quota_obj['id'])
        if gkey not in pb_grouped:
            pb_grouped[gkey] = []
        pb_grouped[gkey].append((cat_str, vacant))

pb_seat_matrix_r2 = []
pb_new_options_count = 0

for (inst_id, col, course_id, branch, quota_id), cat_list in pb_grouped.items():
    quota_obj = PB_QUOTA_OBJS[quota_id]
    category_seats = {}
    categories_to_ensure = []

    for cat_str, vacant in cat_list:
        if vacant <= 0:
            continue
        cat_info = PB_CAT_MAP.get(cat_str)
        if cat_info:
            cid_str, raw_cat = cat_info
            category_seats[cid_str] = category_seats.get(cid_str, 0) + vacant
            categories_to_ensure.append(raw_cat)

    total_seats = sum(category_seats.values())
    if total_seats <= 0:
        continue

    triplet = f"{inst_id}_{course_id}_{quota_id}"
    opt_id = pb_option_map.get(triplet)

    sample = next((x for x in pb_raw if x.get('institute', {}).get('id') == inst_id), None)
    inst_obj = pb_inst_map.get(inst_id) or {
        "id": inst_id,
        "name": PB_NEW_COLLEGES_META.get(inst_id, {}).get("name", col),
        "short_name": PB_NEW_COLLEGES_META.get(inst_id, {}).get("short_name", col),
        "logo_url": None,
        "district": None
    }
    crs_obj = pb_course_map.get(course_id) or {
        "id": course_id,
        "name": branch,
        "short_name": branch
    }

    for cat_name in set(categories_to_ensure):
        choice_key = f"{triplet}_{cat_name}"
        if choice_key not in pb_existing_keys:
            this_opt_id = next_opt_id
            next_opt_id += 1
            if not opt_id:
                opt_id = this_opt_id
            pb_option_map[triplet] = this_opt_id
            pb_existing_keys.add(choice_key)

            new_choice = {
                "id": this_opt_id,
                "state": "Punjab",
                "institute": inst_obj,
                "course": crs_obj,
                "quota": quota_obj,
                "category": cat_name,
                "counselling": {"id": 24, "name": "Punjab - PG Medical", "short_name": "Punjab PG"},
                "fee_id": sample.get('fee_id') if sample else None,
                "fee": sample.get('fee') if sample else None,
                "stipend_year_1": sample.get('stipend_year_1') if sample else None,
                "bond_years": sample.get('bond_years') if sample else None,
                "bond_penalty": sample.get('bond_penalty') if sample else None,
                "beds": sample.get('beds') if sample else "-",
                "choice_list_count": 0
            }
            pb_raw.append(new_choice)
            pb_new_options_count += 1

    if not opt_id:
        opt_id = next_opt_id
        next_opt_id += 1
        pb_option_map[triplet] = opt_id

    pb_seat_matrix_r2.append({
        "optionId": opt_id,
        "instituteId": inst_id,
        "courseId": course_id,
        "quotaId": quota_id,
        "instituteCode": "",
        "instituteName": col,
        "programRaw": branch,
        "totalSeats": total_seats,
        "categorySeats": category_seats,
        "year": 2026,
        "round": 2,
        "sourceType": quota_obj['name'],
        "source": "Punjab State Counselling"
    })

print(f"Punjab: Created {len(pb_seat_matrix_r2)} seat matrix entries (R2). Added {pb_new_options_count} new choices.")
with open(pb_raw_path, 'w', encoding='utf-8') as f:
    json.dump(pb_raw, f, indent=2, ensure_ascii=False)


# ==============================================================================
# STATE 4: HARYANA
# ==============================================================================
print("\n=== [4/5] Processing Haryana Round 2 ===")
hr_raw_path = os.path.join(RAW_DIR, 'harayana.json')
with open(hr_raw_path, 'r', encoding='utf-8') as f:
    hr_raw = json.load(f)

# Update Haryana categories.json with 11 granular categories (37 to 47)
hr_cats_path = os.path.join(PROCESSED_DIR, 'harayana/categories.json')
with open(hr_cats_path, 'r', encoding='utf-8') as f:
    hr_cats = json.load(f)

HR_ADDITIONAL_CATS = [
    {"id": 37, "name": "BCA-PH"},
    {"id": 38, "name": "IP-SC ESM FF"},
    {"id": 39, "name": "BCA-PH Service"},
    {"id": 40, "name": "BCB ESM FF Service"},
    {"id": 41, "name": "EWS ESM FF"},
    {"id": 42, "name": "SC ESM FF"},
    {"id": 43, "name": "SC-PH Service"},
    {"id": 44, "name": "SC-PH"},
    {"id": 45, "name": "SCD-PH Service"},
    {"id": 46, "name": "SCD-PH"},
    {"id": 47, "name": "UR Service ESM FF"}
]

for ac in HR_ADDITIONAL_CATS:
    if not any(c['id'] == ac['id'] for c in hr_cats):
        hr_cats.append(ac)

with open(hr_cats_path, 'w', encoding='utf-8') as f:
    json.dump(hr_cats, f, indent=2, ensure_ascii=False)
print("Updated data/processed/harayana/categories.json with categories 37 to 47")

HR_COLLEGE_MAP = {
    'AL-FALAH UNIVERSITY FARIDABAD': 3420,
    'Adesh Medical College, Kurukshetra': 1331,
    'Al-Aafia Civil Hospital, Mandikhera Distrt Nuh(Mewat) Haryana': 3159,
    'Bhagat Phool Singh GMC': 93,
    'Civil Hospital Ambala Cantt, Ambala, Haryana': 1388,
    'Civil Hospital Faridabad Haryana': 589,
    'Civil Hospital, Bahadurgarh, Jhajjar, Haryana': 588,
    'Civil Hospital, Gurugram, Haryana': 3062,
    'Civil Hospital, Palwal, Haryana': 3061,
    'Civil Hospital, Rohtak, Haryana': 590,
    'District Civil Hospital Ambala City, Ambala': 612,
    'District Civil Hospital Maharaja Agarsen Hisar, Haryana': 611,
    'District Civil Hospital Rewari, Haryana': 610,
    'ESIC, Faridabad': 1937,
    'General Hospital, Panchkula, Haryana': 715,
    'General Hospital, Panipat, Haryana': 1392,
    'KCGMC, Karnal': 1330,
    'MAHARISHI MARKANDESHWAR COLLEGE OF MEDICAL SCIENCES & RESEARCH, SADOPUR, AMBALA UNDER MAHARISHI MARKANDESHWAR UNIVERSITY SADOPUR, AMBALA (PRIVATE UNIVERSITY)': 6352,
    'Maharaja Agrasen Medical College': 92,
    'N.C. Medical College, Israna Panipat': 1332,
    'Pandit Bhagwat Dayal Sharma PGIMS': 88,
    'SGT Medical College & Research Institute Budhera, Gurugram': 91,
    'SHKM, GMC, NALHAR, NUH': 90,
    'World College of Med Sci.& Res, Jhajjar': 3436
}

HR_COURSE_MAP = {
    'MD - Anaesthesiology': 32,
    'MD - Anatomy': 34,
    'MD - Biochemistry': 37,
    'MD - Community Medicine': 63,
    'MD - Dermatology, Venereology & Leprosy': 42,
    'MD - Emergency Medicine': 43,
    'MD - Forensic Medicine': 45,
    'MD - General Medicine': 46,
    'MD - Hospital Administration': 48,
    'MD - Immuno Haematology & Blood Transfusion': 49,
    'MD - Microbiology': 51,
    'MD - Paediatric Medicine': 53,
    'MD - Pathology': 55,
    'MD - Pharmacology': 57,
    'MD - Physical Medicine Rehabilitation': 58,
    'MD - Physiology': 59,
    'MD - Psychiatry': 60,
    'MD - Radiation Oncology': 61,
    'MD - Radio Diagnosis': 62,
    'MD - Respiratory Medicine': 67,
    'MD - Sports Medicine': 64,
    'MS - General Surgery': 69,
    'MS - Obstetrics & Gynecology': 70,
    'MS - Ophthalmology': 71,
    'MS - Orthopaedics': 72,
    'MS - Otorhinolaryngology': 68,
    'Post MBBS DNB - Anaesthesiology': 77,
    'Post MBBS DNB - General Medicine': 85,
    'Post MBBS DNB - General Surgery': 86,
    'Post MBBS DNB - Obstetrics & Gynecology': 92,
    'Post MBBS DNB - Ophthalmology': 93,
    'Post MBBS DNB - Orthopaedics': 94,
    'Post MBBS DNB - Otorhinolarynglogy (ENT)': 95,
    'Post MBBS DNB - Paediatric': 97,
    'Post MBBS DNB - Pathology': 98,
    'Post MBBS DNB - Radio-diagnosis': 104,
    'Post MBBS DNB - Respiratory Medicine': 106,
    'Post MBBS DNB- Dermatology, Venereology & Leprosy': 81,
    'Post MBBS DNB- Hospital Administration': 87,
    'Post MBBS Diploma - Anaesthesiology': 146,
    'Post MBBS Diploma - Family Medicine': 148,
    'Post MBBS Diploma - Obstetrics and Gynaecology': 149,
    'Post MBBS Diploma - Ophthalmology': 150,
    'Post MBBS Diploma - Otorhinolaryngology': 147,
    'Post MBBS Diploma - Paediatrics': 151,
    'Post MBBS Diploma - Radiodiagnosis': 152,
    'Post MBBS Diploma - Tuberculosis & Chest Disease': 153
}

HR_QUOTA_OBJS = {
    52: {"id": 52, "name": "Haryana State Quota - Institutional Preference", "short_name": "HAR Govt-IP", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Haryana State Quota"},
    53: {"id": 53, "name": "Haryana State Quota", "short_name": "HAR Govt-All", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Haryana State Quota"},
    54: {"id": 54, "name": "Haryana Private Seats - State Quota", "short_name": "HAR Priv-State Quota", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Haryana Private Seats"},
    55: {"id": 55, "name": "Haryana Private Seats - Management Quota", "short_name": "HAR Priv-Mgmt Quota", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Haryana Private Seats"},
    171: {"id": 171, "name": "Haryana DNB Inservice Seats", "short_name": "HAR DNB Serv", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Haryana DNB Inservice Seats"},
    173: {"id": 173, "name": "Haryana Private Seats - NRI Quota", "short_name": "HAR Priv-NRI Quota", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Haryana Private Seats"},
    341: {"id": 341, "name": "Haryana Private Seats - Minority Quota", "short_name": "HAR Priv-Min Quota", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Haryana Private Seats"}
}

# Column to (catId, catName)
HR_COL_TO_CAT = {
    'mgmt': ('8', 'MNG'),
    'ur': ('1', 'UR'),
    'nri': ('20', 'NRI'),
    'ur_is': ('2', 'UR Service'),
    'bca': ('6', 'BCA'),
    'minority': ('26', 'MINORITY'),
    'scd': ('15', 'SCD'),
    'ur_ip': ('4', 'IP-UR'),
    'sc': ('11', 'SC'),
    'ur_pwd': ('27', 'UR-PH'),
    'bca_is': ('10', 'BCA Service'),
    'bcb_is': ('18', 'BCB Service'),
    'bcb': ('5', 'BCB'),
    'ur_ip_is': ('7', 'IP-UR Service'),
    'scd_is': ('22', 'SCD Service'),
    'ews': ('3', 'EWS'),
    'bca_ip_is': ('13', 'IP-BCA Service'),
    'bcb_ip': ('21', 'IP-BCB'),
    'scd_ip': ('12', 'IP-SCD'),
    'bca_ip': ('9', 'IP-BCA'),
    'bcb_pwd': ('36', 'BCB-PH'),
    'sc_is': ('16', 'SC Service'),
    'scd_ip_is': ('30', 'IP-SCD Service'),
    'ur_esm_ff': ('17', 'UR ESM FF'),
    'ur_is_pwd': ('25', 'UR-PH Service'),
    'bca_pwd': ('37', 'BCA-PH'),
    'sc_ip': ('14', 'IP-SC'),
    'sc_ip_esm_ff': ('38', 'IP-SC ESM FF'),
    'bca_esm_ff': ('23', 'BCA ESM FF'),
    'bca_is_pwd': ('39', 'BCA-PH Service'),
    'bcb_ip_is': ('28', 'IP-BCB Service'),
    'bcb_is_esm_ff': ('40', 'BCB ESM FF Service'),
    'ews_esm_ff': ('41', 'EWS ESM FF'),
    'sc_esm_ff': ('42', 'SC ESM FF'),
    'sc_ip_is': ('19', 'IP-SC Service'),
    'sc_is_pwd': ('43', 'SC-PH Service'),
    'sc_pwd': ('44', 'SC-PH'),
    'scd_is_pwd': ('45', 'SCD-PH Service'),
    'scd_pwd': ('46', 'SCD-PH'),
    'ur_ip_is_esm_ff': ('29', 'IP-UR Service ESM FF'),
    'ur_is_esm_ff': ('47', 'UR Service ESM FF')
}

hr_inst_map = {}
hr_course_map = {}
hr_existing_keys = set()
hr_option_map = {}

for r in hr_raw:
    if r.get('institute'):
        hr_inst_map[r['institute']['id']] = r['institute']
    if r.get('course'):
        hr_course_map[r['course']['id']] = r['course']
    key = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}_{r.get('category')}"
    hr_existing_keys.add(key)
    triplet = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}"
    if triplet not in hr_option_map or r.get('category') in ['UR', 'MNG']:
        hr_option_map[triplet] = r['id']

hr_seat_matrix_r2 = []
hr_new_options_count = 0

with open(os.path.join(RAW_DIR, 'haryana_seat_matrix_wide_round_2_2026.csv'), 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        col = row['college'].strip()
        col_type = row['college_type'].strip()
        crs = row['course'].strip()
        inst_id = HR_COLLEGE_MAP.get(col)
        course_id = HR_COURSE_MAP.get(crs)

        if not inst_id or not course_id:
            print(f"[WARN] Skipping unmatched Haryana row: {col} | {crs}")
            continue

        # Split categories into quota buckets
        # Private: mgmt -> 55, minority -> 341, nri -> 173, others -> 54
        # Civil Hospital: all -> 171
        # Govt / Govt Aided: *_ip, *_ip_* -> 52, others -> 53
        quota_buckets = {}  # quota_id -> { cat_id_str: seats, ... }

        for col_name, (cat_id_str, raw_cat) in HR_COL_TO_CAT.items():
            seats = int(row.get(col_name, 0) or 0)
            if seats <= 0:
                continue

            if col_type == 'Civil Hospital':
                qid = 171
            elif col_type == 'Private':
                if col_name == 'mgmt':
                    qid = 55
                elif col_name == 'minority':
                    qid = 341
                elif col_name == 'nri':
                    qid = 173
                else:
                    qid = 54
            else:  # Government / Govt. Aided
                if '_ip' in col_name:
                    qid = 52
                else:
                    qid = 53

            if qid not in quota_buckets:
                quota_buckets[qid] = {}
            quota_buckets[qid][(cat_id_str, raw_cat)] = seats

        sample = next((x for x in hr_raw if x.get('institute', {}).get('id') == inst_id), None)
        inst_obj = hr_inst_map.get(inst_id) or {
            "id": inst_id,
            "name": col,
            "short_name": col,
            "logo_url": None,
            "district": None
        }
        crs_obj = hr_course_map.get(course_id) or {
            "id": course_id,
            "name": crs,
            "short_name": crs
        }

        for qid, cat_dict in quota_buckets.items():
            quota_obj = HR_QUOTA_OBJS[qid]
            triplet = f"{inst_id}_{course_id}_{qid}"
            opt_id = hr_option_map.get(triplet)

            category_seats = {}
            for (cat_id_str, raw_cat), seats in cat_dict.items():
                category_seats[cat_id_str] = seats

                choice_key = f"{triplet}_{raw_cat}"
                if choice_key not in hr_existing_keys:
                    this_opt_id = next_opt_id
                    next_opt_id += 1
                    if not opt_id:
                        opt_id = this_opt_id
                    hr_option_map[triplet] = this_opt_id
                    hr_existing_keys.add(choice_key)

                    new_choice = {
                        "id": this_opt_id,
                        "state": "Haryana",
                        "institute": inst_obj,
                        "course": crs_obj,
                        "quota": quota_obj,
                        "category": raw_cat,
                        "counselling": {"id": 11, "name": "Haryana - PG Medical", "short_name": "Haryana PG"},
                        "fee_id": sample.get('fee_id') if sample else None,
                        "fee": sample.get('fee') if sample else None,
                        "stipend_year_1": sample.get('stipend_year_1') if sample else None,
                        "bond_years": sample.get('bond_years') if sample else None,
                        "bond_penalty": sample.get('bond_penalty') if sample else None,
                        "beds": sample.get('beds') if sample else "-",
                        "choice_list_count": 0
                    }
                    hr_raw.append(new_choice)
                    hr_new_options_count += 1

            if not opt_id:
                opt_id = next_opt_id
                next_opt_id += 1
                hr_option_map[triplet] = opt_id

            hr_seat_matrix_r2.append({
                "optionId": opt_id,
                "instituteId": inst_id,
                "courseId": course_id,
                "quotaId": qid,
                "instituteCode": "",
                "instituteName": col,
                "programRaw": crs,
                "totalSeats": sum(category_seats.values()),
                "categorySeats": category_seats,
                "year": 2026,
                "round": 2,
                "sourceType": quota_obj['name'],
                "source": "Haryana State Counselling"
            })

print(f"Haryana: Created {len(hr_seat_matrix_r2)} seat matrix entries (R2). Added {hr_new_options_count} new choices.")
with open(hr_raw_path, 'w', encoding='utf-8') as f:
    json.dump(hr_raw, f, indent=2, ensure_ascii=False)


# ==============================================================================
# STATE 5: UTTARAKHAND
# ==============================================================================
print("\n=== [5/5] Processing Uttarakhand Round 2 ===")
uk_raw_path = os.path.join(RAW_DIR, 'Uttarakhand.json')
with open(uk_raw_path, 'r', encoding='utf-8') as f:
    uk_raw = json.load(f)

# Update UK categories with new sub-categories: SC-Orphan (20), OBC-Orphan (21), OBC-PwD (22), OBC-FF (23)
uk_cats_path = os.path.join(PROCESSED_DIR, 'Uttarakhand/categories.json')
with open(uk_cats_path, 'r', encoding='utf-8') as f:
    uk_cats = json.load(f)

UK_ADDITIONAL_CATS = [
    {"id": 20, "name": "SC-Orphan"},
    {"id": 21, "name": "OBC-Orphan"},
    {"id": 22, "name": "OBC-PwD"},
    {"id": 23, "name": "OBC-FF"}
]
for ac in UK_ADDITIONAL_CATS:
    if not any(c['id'] == ac['id'] for c in uk_cats):
        uk_cats.append(ac)

with open(uk_cats_path, 'w', encoding='utf-8') as f:
    json.dump(uk_cats, f, indent=2, ensure_ascii=False)
print("Updated data/processed/Uttarakhand/categories.json with categories 20 to 23")

UK_COLLEGE_MAP = {
    clean("GAUTAM BUDDHA CHIKITSA MAHAVIDYALAYA, DEHRADUN"): 6371,
    clean("GOVERNMENT DOON MEDICAL COLLEGE, DEHRADUN"): 365,
    clean("GOVERNMENT MEDICAL COLLEGE, HALDWANI"): 366,
    clean("HIMALAYAN INSTITUTE OF MEDICAL SCIENCES, DEHRADUN"): 364,
    clean("HIMALAYAN INSTITUTE OF MEDICAL SCIENCES, JOLLY GRANT, DEHRADUN"): 364,
    clean("SHRI GURU RAM RAI INSTITUTE OF MEDICAL & HEALTH SCIENCES, DEHRADUN"): 367,
    clean("SOBHAN SINGH JEENA GOVT. INSTITUTE OF MEDICAL SCIENCE & RESEARCH, ALMORA"): 6066,
    clean("VEER CHANDRA SINGH GARHWALI GOVT. INSTITUTE OF MEDICAL SCIENCE & RESEARCH, SRINAGAR (GARHWAL)"): 368
}

UK_COURSE_MAP = {
    clean("Anaesthesiology"): 32,
    clean("Anatomy"): 34,
    clean("Anesthesia"): 32,
    clean("Anesthesiology"): 32,
    clean("Biochemistry"): 37,
    clean("Biochemisty"): 37,
    clean("Biochemsitry"): 37,
    clean("Community Medicine"): 63,
    clean("Dermatolgy"): 42,
    clean("Dermatology"): 42,
    clean("Dermatology, Venereology & Leprosy"): 42,
    clean("ENT"): 68,
    clean("Emergency Medicine"): 43,
    clean("Forensic Medicine"): 45,
    clean("General Medicine"): 46,
    clean("General Medicine-1I"): 46,
    clean("General Surgery"): 69,
    clean("GeneralMedicine"): 46,
    clean("Immuno Haematology & Blood Transfusion"): 49,
    clean("Immuno Hematology & Blood Transfusion"): 49,
    clean("Microbiology"): 51,
    clean("Obst. & Gyane"): 70,
    clean("Obst.& Gynae."): 70,
    clean("Ophthalmology"): 71,
    clean("Orthopaedics"): 72,
    clean("Paediatrics"): 53,
    clean("Pathalogy"): 55,
    clean("Pathology"): 55,
    clean("Pediatrics"): 53,
    clean("Pharmacology"): 57,
    clean("Physiology"): 59,
    clean("Psychiatry"): 60,
    clean("Radiation Oncology"): 61,
    clean("Radidtion Oncology"): 61,
    clean("Radio-diagnosis"): 62,
    clean("Radiodiagnosis"): 62,
    clean("Respiratory Medicine"): 67,
    clean("TB & Respiratory Medicine/Pulmonary Medicine"): 67
}

UK_CAT_MAP = {
    'OBC (OPEN)': ('1', 'OBC-OPEN'),
    'OBC (OPRN)': ('1', 'OBC-OPEN'),
    'OBC (UK OPEN)': ('1', 'OBC-OPEN'),
    'OBC (OPEN))': ('1', 'OBC-OPEN'),
    'OBC OPEN)': ('1', 'OBC-OPEN'),
    'UR (UK WOMEN)': ('2', 'UR-WOMEN'),
    'UR ( UK WOMEN)': ('2', 'UR-WOMEN'),
    'UR( UK WOMEN)': ('2', 'UR-WOMEN'),
    'Open Quota': ('3', 'UR-MNG'),
    'OBC (UK WOMEN)': ('4', 'OBC-WOMEN'),
    'UR (DPW)': ('5', 'UR-DPW'),
    'SC (OPEN)': ('6', 'SC-OPEN'),
    'EWS (UK WOMEN)': ('7', 'EWS-WOMEN'),
    'EWS (OPEN)': ('8', 'EWS-OPEN'),
    'SC (UK WOMEN)': ('9', 'SC-WOMEN'),
    'SC(UK WOMEN)': ('9', 'SC-WOMEN'),
    'OBC (DPW)': ('10', 'OBC-DPW'),
    'UR (ORPHAN)': ('12', 'UR-Orphan'),
    'UR (PWD)': ('13', 'UR-PwD'),
    'UR (OPEN)': ('14', 'UR-OPEN'),
    'UR (OEPN)': ('14', 'UR-OPEN'),
    'UR(OPEN)': ('14', 'UR-OPEN'),
    'ST (OPEN)': ('15', 'ST-OPEN'),
    'ST (UK WOMEN)': ('16', 'ST-WOMEN'),
    'SC (DPW)': ('17', 'SC-DPW'),
    'SC (PWD)': ('18', 'SC-PwD'),
    'UR (F.F)': ('19', 'UR-FF'),
    'UR (FF)': ('19', 'UR-FF'),
    'SC (ORPHAN)': ('20', 'SC-Orphan'),
    'OBC (ORPHAN)': ('21', 'OBC-Orphan'),
    'OBC (PWD)': ('22', 'OBC-PwD'),
    'OBC (F.F)': ('23', 'OBC-FF')
}

UK_QUOTA_OBJS = {
    118: {"id": 118, "name": "Uttarakhand Govt Quota", "short_name": "UK-Govt Quota", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Uttarakhand Govt Quota"},
    119: {"id": 119, "name": "Uttarakhand Private Seats - All India / Management", "short_name": "UK Priv-Open Quota", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Uttarakhand Private Seats"},
    120: {"id": 120, "name": "Uttarakhand Private Seats - Govt Quota", "short_name": "UK Priv-Govt Quota", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Uttarakhand Private Seats"}
}

def clean_uk_subject(s):
    s = s.strip()
    s = re.sub(r'[\r\n]+', ' ', s)
    s = re.sub(r'-\s*\d+$', '', s)
    s = re.sub(r'-\s*[I|V|X]+$', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

uk_inst_map = {}
uk_course_map = {}
uk_existing_keys = set()
uk_option_map = {}

for r in uk_raw:
    if r.get('institute'):
        uk_inst_map[r['institute']['id']] = r['institute']
    if r.get('course'):
        uk_course_map[r['course']['id']] = r['course']
    key = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}_{r.get('category')}"
    uk_existing_keys.add(key)
    triplet = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}"
    if triplet not in uk_option_map or r.get('category') in ['UR-OPEN', 'UR-MNG']:
        uk_option_map[triplet] = r['id']

# Group UK rows: Open Quota + State Quota
uk_grouped = {}

# 1. Open Quota
with open(os.path.join(RAW_DIR, 'uttarakhand_seat_matrix_open_quota_round_2_2026.csv'), 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        col = row['college'].strip()
        subj = clean_uk_subject(row['subject'])
        cat = row['category'].strip()
        vacant = int(row['vacant_seats'])
        if vacant <= 0:
            continue

        inst_id = UK_COLLEGE_MAP.get(clean(col))
        course_id = UK_COURSE_MAP.get(clean(subj))
        quota_id = 119  # Private All India / Open

        if not inst_id or not course_id:
            print(f"[WARN] Skipping unmatched UK Open Quota row: {col} | {subj}")
            continue

        gkey = (inst_id, col, course_id, subj, quota_id)
        if gkey not in uk_grouped:
            uk_grouped[gkey] = []
        uk_grouped[gkey].append((cat, vacant))

# 2. State Quota
with open(os.path.join(RAW_DIR, 'uttarakhand_seat_matrix_state_quota_round_2_2026.csv'), 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        col = row['college'].strip()
        col_type = row['college_type'].strip()
        subj = clean_uk_subject(row['subject'])
        cat = row['category'].strip()
        vacant = int(row['vacant_seats'])
        if vacant <= 0:
            continue

        inst_id = UK_COLLEGE_MAP.get(clean(col))
        course_id = UK_COURSE_MAP.get(clean(subj))
        quota_id = 118 if col_type == 'Government' else 120

        if not inst_id or not course_id:
            print(f"[WARN] Skipping unmatched UK State Quota row: {col} | {subj}")
            continue

        gkey = (inst_id, col, course_id, subj, quota_id)
        if gkey not in uk_grouped:
            uk_grouped[gkey] = []
        uk_grouped[gkey].append((cat, vacant))

uk_seat_matrix_r2 = []
uk_new_options_count = 0

for (inst_id, col, course_id, subj, quota_id), cat_list in uk_grouped.items():
    quota_obj = UK_QUOTA_OBJS[quota_id]
    category_seats = {}
    categories_to_ensure = []

    for cat_str, vacant in cat_list:
        cat_info = UK_CAT_MAP.get(cat_str)
        if cat_info:
            cid_str, raw_cat = cat_info
            category_seats[cid_str] = category_seats.get(cid_str, 0) + vacant
            categories_to_ensure.append(raw_cat)

    total_seats = sum(category_seats.values())
    if total_seats <= 0:
        continue

    triplet = f"{inst_id}_{course_id}_{quota_id}"
    opt_id = uk_option_map.get(triplet)

    sample = next((x for x in uk_raw if x.get('institute', {}).get('id') == inst_id), None)
    inst_obj = uk_inst_map.get(inst_id) or {
        "id": inst_id,
        "name": col,
        "short_name": col,
        "logo_url": None,
        "district": None
    }
    crs_obj = uk_course_map.get(course_id) or {
        "id": course_id,
        "name": subj,
        "short_name": subj
    }

    for cat_name in set(categories_to_ensure):
        choice_key = f"{triplet}_{cat_name}"
        if choice_key not in uk_existing_keys:
            this_opt_id = next_opt_id
            next_opt_id += 1
            if not opt_id:
                opt_id = this_opt_id
            uk_option_map[triplet] = this_opt_id
            uk_existing_keys.add(choice_key)

            new_choice = {
                "id": this_opt_id,
                "state": "Uttarakhand",
                "institute": inst_obj,
                "course": crs_obj,
                "quota": quota_obj,
                "category": cat_name,
                "counselling": {"id": 33, "name": "Uttarakhand - PG Medical", "short_name": "UK PG"},
                "fee_id": sample.get('fee_id') if sample else None,
                "fee": sample.get('fee') if sample else None,
                "stipend_year_1": sample.get('stipend_year_1') if sample else None,
                "bond_years": sample.get('bond_years') if sample else None,
                "bond_penalty": sample.get('bond_penalty') if sample else None,
                "beds": sample.get('beds') if sample else "-",
                "choice_list_count": 0
            }
            uk_raw.append(new_choice)
            uk_new_options_count += 1

    if not opt_id:
        opt_id = next_opt_id
        next_opt_id += 1
        uk_option_map[triplet] = opt_id

    uk_seat_matrix_r2.append({
        "optionId": opt_id,
        "instituteId": inst_id,
        "courseId": course_id,
        "quotaId": quota_id,
        "instituteCode": "",
        "instituteName": col,
        "programRaw": subj,
        "totalSeats": total_seats,
        "categorySeats": category_seats,
        "year": 2026,
        "round": 2,
        "sourceType": quota_obj['name'],
        "source": "Uttarakhand State Counselling"
    })

print(f"Uttarakhand: Created {len(uk_seat_matrix_r2)} seat matrix entries (R2). Added {uk_new_options_count} new choices.")
with open(uk_raw_path, 'w', encoding='utf-8') as f:
    json.dump(uk_raw, f, indent=2, ensure_ascii=False)


# ==============================================================================
# SAVE PROCESSED SEAT MATRICES
# ==============================================================================
print("\n=== Saving State Seat Matrices & Master Seat Matrix ===")

def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# Rajasthan: Load existing R1 and append R2
raj_proc_path = os.path.join(PROCESSED_DIR, 'Rajasthan/seat-matrix-2026.json')
with open(raj_proc_path, 'r', encoding='utf-8') as f:
    raj_all_sm = json.load(f)
raj_all_sm = [r for r in raj_all_sm if r.get('round') != 2] + raj_seat_matrix_r2
save_json(raj_proc_path, raj_all_sm)
print(f"Saved Rajasthan: {len(raj_all_sm)} entries (R1: {len(raj_all_sm) - len(raj_seat_matrix_r2)}, R2: {len(raj_seat_matrix_r2)})")

# UP: Load existing R1 and append R2
up_proc_path = os.path.join(PROCESSED_DIR, 'Uttar pradesh/seat-matrix-2026.json')
with open(up_proc_path, 'r', encoding='utf-8') as f:
    up_all_sm = json.load(f)
up_all_sm = [r for r in up_all_sm if r.get('round') != 2] + up_seat_matrix_r2
save_json(up_proc_path, up_all_sm)
print(f"Saved Uttar Pradesh: {len(up_all_sm)} entries (R1: {len(up_all_sm) - len(up_seat_matrix_r2)}, R2: {len(up_seat_matrix_r2)})")

# Punjab: R2
pb_proc_path = os.path.join(PROCESSED_DIR, 'Punjab/seat-matrix-2026.json')
save_json(pb_proc_path, pb_seat_matrix_r2)
print(f"Saved Punjab: {len(pb_seat_matrix_r2)} entries (R2)")

# Haryana: R2
hr_proc_path = os.path.join(PROCESSED_DIR, 'harayana/seat-matrix-2026.json')
save_json(hr_proc_path, hr_seat_matrix_r2)
print(f"Saved Haryana: {len(hr_seat_matrix_r2)} entries (R2)")

# Uttarakhand: R2
uk_proc_path = os.path.join(PROCESSED_DIR, 'Uttarakhand/seat-matrix-2026.json')
save_json(uk_proc_path, uk_seat_matrix_r2)
print(f"Saved Uttarakhand: {len(uk_seat_matrix_r2)} entries (R2)")

# Master seat matrix: Load R1, remove any old R2, append new R2
master_path = os.path.join(PROCESSED_DIR, 'seat-matrix-2026.json')
with open(master_path, 'r', encoding='utf-8') as f:
    master_sm = json.load(f)

# Keep R1 from master
master_r1 = [r for r in master_sm if r.get('round') != 2]
master_r2 = raj_seat_matrix_r2 + up_seat_matrix_r2 + pb_seat_matrix_r2 + hr_seat_matrix_r2 + uk_seat_matrix_r2
master_all = master_r1 + master_r2
save_json(master_path, master_all)
print(f"\nMaster seat-matrix-2026.json updated: Total {len(master_all)} records (R1: {len(master_r1)}, R2: {len(master_r2)})")
print(f"  Rajasthan R2: {len(raj_seat_matrix_r2)}")
print(f"  Uttar Pradesh R2: {len(up_seat_matrix_r2)}")
print(f"  Punjab R2: {len(pb_seat_matrix_r2)}")
print(f"  Haryana R2: {len(hr_seat_matrix_r2)}")
print(f"  Uttarakhand R2: {len(uk_seat_matrix_r2)}")
print("\nDone!")
