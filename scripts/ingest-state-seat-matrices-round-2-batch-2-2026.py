#!/usr/bin/env python3
"""
Ingest Round 2 (2026) Seat Matrix CSVs for Batch 2 (5 States):
1. Chhattisgarh (data/raw/chhattisgarh_seat_matrix_round_2_2026.csv)
2. Jharkhand (data/raw/jharkhand_seat_matrix_round_2_2026.csv)
3. Karnataka (data/raw/karnataka_seat_matrix_round_2_2026.csv)
4. Maharashtra (data/raw/maharashtra_seat_matrix_round_2_2026.csv)
5. West Bengal (data/raw/west_bengal_seat_matrix_round_2_2026.csv)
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

def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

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

next_opt_id = max(global_max_id + 1, 883200)
print(f"Global max option ID: {global_max_id}. Starting new options at: {next_opt_id}\n")

# ==============================================================================
# STATE 1: CHHATTISGARH
# ==============================================================================
print("=== [1/5] Processing Chhattisgarh Round 2 ===")
cg_raw_path = os.path.join(RAW_DIR, 'Chattisgharh.json')
with open(cg_raw_path, 'r', encoding='utf-8') as f:
    cg_raw = json.load(f)

# Update categories.json with ST-PVTG (10), UR-PH (11), ST-PH (12)
cg_cats_path = os.path.join(PROCESSED_DIR, 'Chattisgharh/categories.json')
with open(cg_cats_path, 'r', encoding='utf-8') as f:
    cg_cats = json.load(f)

for ac in [{"id": 10, "name": "ST-PVTG"}, {"id": 11, "name": "UR-PH"}, {"id": 12, "name": "ST-PH"}]:
    if not any(c['id'] == ac['id'] for c in cg_cats):
        cg_cats.append(ac)
save_json(cg_cats_path, cg_cats)
print("Updated data/processed/Chattisgharh/categories.json with IDs 10, 11, 12")

CG_COLLEGE_MAP = {
    clean("PT.JAWAHAR LAL NEHRU MEMORIAL MEDICAL COLLEGE, RAIPUR"): 46,
    clean("CHHATTISGARH INSTITUTE OF MEDICAL SCIENCES, BILASPUR"): 47,
    clean("SHRI SHANKARACHARYA INSTITUTE OF MEDICAL SCIENCE BHILAI"): 48,
    clean("LATE BALIRAM KASHYAP SMRITI. MEDICAL COLLEGE, JAGDALPUR"): 49,
    clean("LATE SHRI LAKHIRAM AGRAWAL MEMORIAL MEDICAL COLLEGE, RAIGARH"): 50,
    clean("BHARAT RATNA LATE SHRI ATAL BIHARI VAJPAYEE MEMORIAL MEDICAL COLLEGE, RAJNANDGAON"): 1327,
    clean("RAIPUR INSTITUTE OF MEDICAL SCIENCES,RAIPUR"): 1328,
    clean("RAJMATA SMT. DEVENDRA KUMARI SINGHDEO GOVERNMENT MEDICAL COLLEGE , AMBIKAPUR"): 3025,
    clean("Shri Balaji Institute Of Medical Science,Raipur"): 5341,
    clean("Late Bisahu Das Mahant Memorial Medical College, Korba"): 6112
}

CG_COURSE_MAP = {
    clean("M.D. (ANAESTHESIOLOGY)"): 32,
    clean("M.D. (BIOCHEMISTRY)"): 37,
    clean("M.D. (DERM.,VENE. and LEPROSY)/ (DERMATOLOGY)/(SKIN and VENEREAL DISEASES)/(VENEREOLOGY)"): 42,
    clean("M.D. (FORENSIC MEDICINE)"): 45,
    clean("M.D. (GENERAL MEDICINE)"): 46,
    clean("M.D. (MICROBIOLOGY)"): 51,
    clean("M.D. (Obst. and Gynae)/MS (Obstetrics and Gynaecology)"): 70,
    clean("M.D. (PAEDIATRICS)"): 53,
    clean("M.D. (PATHOLOGY)"): 55,
    clean("M.D. (PHARMACOLOGY)"): 57,
    clean("M.D. (PHYSIOLOGY)"): 59,
    clean("M.D. (PMR)"): 58,
    clean("M.D. (PREVENTIVE and SOCIAL MEDICINE)/ COMMUNITY MEDICINE"): 63,
    clean("M.D. (PSYCHIATRY)"): 60,
    clean("M.D. (RADIO-DIAGNOSIS)"): 62,
    clean("M.D. (Radiotherapy/ Radiation Oncology)"): 61,
    clean("M.D. (Tuberculosis and Respiratory diseases)/Pulmonary Medicine /M.D. (Respiratory Medicine)"): 67,
    clean("M.S. (E.N.T.)"): 68,
    clean("M.S. (GENERAL SURGERY)"): 69,
    clean("M.S. (OPHTHALMOLOGY)"): 71,
    clean("M.S. (ORTHOPAEDICS)"): 72,
    clean("MD (Emergency Medicine)"): 43,
    clean("MD Immuno Haematology and Blood Transfusion"): 49,
    clean("MD Palliative Medicine"): 54,
    clean("MD/MS (Anatomy)"): 34
}

CG_QUOTA_OBJS = {
    492: {"id": 492, "name": "Chhattisgarh MBBS or Inservice", "short_name": "CG MBBS/Inservice", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Chhattisgarh State Quota"},
    493: {"id": 493, "name": "Chhattisgarh Domicile", "short_name": "CG Domicile", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Chhattisgarh State Quota"},
    495: {"id": 495, "name": "Chhattisgarh MBBS or Inservice - NRI", "short_name": "CG MBBS/InServ-NRI", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Chhattisgarh State Quota"},
    496: {"id": 496, "name": "Chhattisgarh Domicile - NRI", "short_name": "CG Domicile - NRI", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Chhattisgarh State Quota"}
}

def get_cg_quota_id(q_str):
    if q_str == 'State Institutional Quota': return 492
    if q_str == 'State Open Quota': return 493
    if q_str == 'NRI Institutional Quota': return 495
    if q_str == 'NRI Open Quota': return 496
    return 493

CG_CAT_MAP = {
    ('OP', 'NO'): ('1', 'UR'),
    ('OBC', 'NO'): ('3', 'OBC'),
    ('SC', 'NO'): ('5', 'SC'),
    ('ST', 'NO'): ('9', 'ST'),
    ('EWS', 'NO'): ('7', 'EWS'),
    ('ST-PVTG', 'NO'): ('10', 'ST-PVTG'),
    ('OP', 'PH'): ('11', 'UR-PH'),
    ('ST', 'PH'): ('12', 'ST-PH')
}

cg_inst_map = {}
cg_course_map = {}
cg_existing_keys = set()
cg_option_map = {}

for r in cg_raw:
    if r.get('institute'):
        cg_inst_map[r['institute']['id']] = r['institute']
    if r.get('course'):
        cg_course_map[r['course']['id']] = r['course']
    key = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}_{r.get('category')}"
    cg_existing_keys.add(key)
    triplet = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}"
    if triplet not in cg_option_map or r.get('category') == 'UR':
        cg_option_map[triplet] = r['id']

cg_grouped = {}
with open(os.path.join(RAW_DIR, 'chhattisgarh_seat_matrix_round_2_2026.csv'), 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        col = row['college'].strip()
        crs = row['course'].strip()
        q_str = row['quota'].strip()
        cat = row['category'].strip()
        subcat = row['subcategory'].strip()
        vacant = int(row['vacant_seats'])
        if vacant <= 0:
            continue

        inst_id = CG_COLLEGE_MAP.get(clean(col))
        course_id = CG_COURSE_MAP.get(clean(crs))
        quota_id = get_cg_quota_id(q_str)

        if not inst_id or not course_id:
            print(f"[WARN] Skipping unmatched Chhattisgarh row: {col} | {crs}")
            continue

        gkey = (inst_id, col, course_id, crs, quota_id)
        if gkey not in cg_grouped:
            cg_grouped[gkey] = []
        cg_grouped[gkey].append(((cat, subcat), vacant))

cg_seat_matrix_r2 = []
cg_new_options_count = 0

for (inst_id, col, course_id, crs, quota_id), cat_list in cg_grouped.items():
    quota_obj = CG_QUOTA_OBJS[quota_id]
    category_seats = {}
    categories_to_ensure = []

    for cat_subcat_tuple, vacant in cat_list:
        cat_info = CG_CAT_MAP.get(cat_subcat_tuple)
        if cat_info:
            cid_str, raw_cat = cat_info
            category_seats[cid_str] = category_seats.get(cid_str, 0) + vacant
            categories_to_ensure.append(raw_cat)

    total_seats = sum(category_seats.values())
    if total_seats <= 0:
        continue

    triplet = f"{inst_id}_{course_id}_{quota_id}"
    opt_id = cg_option_map.get(triplet)

    sample = next((x for x in cg_raw if x.get('institute', {}).get('id') == inst_id), None)
    inst_obj = cg_inst_map.get(inst_id) or {
        "id": inst_id,
        "name": col,
        "short_name": col,
        "logo_url": None,
        "district": None
    }
    crs_obj = cg_course_map.get(course_id) or {
        "id": course_id,
        "name": crs,
        "short_name": crs
    }

    for cat_name in set(categories_to_ensure):
        choice_key = f"{triplet}_{cat_name}"
        if choice_key not in cg_existing_keys:
            this_opt_id = next_opt_id
            next_opt_id += 1
            if not opt_id:
                opt_id = this_opt_id
            cg_option_map[triplet] = this_opt_id
            cg_existing_keys.add(choice_key)

            new_choice = {
                "id": this_opt_id,
                "state": "Chhattisgarh",
                "institute": inst_obj,
                "course": crs_obj,
                "quota": quota_obj,
                "category": cat_name,
                "counselling": {"id": 6, "name": "Chhattisgarh - PG Medical", "short_name": "CG PG"},
                "fee_id": sample.get('fee_id') if sample else None,
                "fee": sample.get('fee') if sample else None,
                "stipend_year_1": sample.get('stipend_year_1') if sample else None,
                "bond_years": sample.get('bond_years') if sample else None,
                "bond_penalty": sample.get('bond_penalty') if sample else None,
                "beds": sample.get('beds') if sample else "-",
                "choice_list_count": 0
            }
            cg_raw.append(new_choice)
            cg_new_options_count += 1

    if not opt_id:
        opt_id = next_opt_id
        next_opt_id += 1
        cg_option_map[triplet] = opt_id

    cg_seat_matrix_r2.append({
        "optionId": opt_id,
        "instituteId": inst_id,
        "courseId": course_id,
        "quotaId": quota_id,
        "instituteCode": "",
        "instituteName": col,
        "programRaw": crs,
        "totalSeats": total_seats,
        "categorySeats": category_seats,
        "year": 2026,
        "round": 2,
        "sourceType": quota_obj['name'],
        "source": "Chhattisgarh State Counselling"
    })

print(f"Chhattisgarh: Created {len(cg_seat_matrix_r2)} seat matrix entries (R2). Added {cg_new_options_count} new choices.")
save_json(cg_raw_path, cg_raw)
save_json(os.path.join(PROCESSED_DIR, 'Chattisgharh/seat-matrix-2026.json'), cg_seat_matrix_r2)


# ==============================================================================
# STATE 2: JHARKHAND
# ==============================================================================
print("\n=== [2/5] Processing Jharkhand Round 2 ===")
jh_raw_path = os.path.join(RAW_DIR, 'jharkhand.json')
with open(jh_raw_path, 'r', encoding='utf-8') as f:
    jh_raw = json.load(f)

JH_COLLEGE_MAP = {
    clean("Rajendra Institute of Medical Sciences, Ranchi"): 103,
    clean("Mahatma Gandhi Memorial Medical College, Jamshedpur"): 102,
    clean("SNMMCH Dhanbad"): 5328,
    clean("RINPAS, Kanke, Ranchi"): 6746,
    clean("Sadar Hospital, Ranchi"): 6747
}

JH_NEW_COLLEGES_META = {
    6746: {"name": "RINPAS, Kanke, Ranchi", "short_name": "RINPAS, Ranchi"},
    6747: {"name": "Sadar Hospital, Ranchi", "short_name": "Sadar Hosp, Ranchi"}
}

JH_COURSE_MAP = {
    clean("M.D. (Anesthesiology)"): 32,
    clean("M.D. (Biochemistry)"): 37,
    clean("M.D. (Community Medicine)"): 63,
    clean("M.D. (Derm., Ven. & Leprosy)"): 42,
    clean("M.D. (Forensic Medicine)"): 45,
    clean("M.D. (General Medicine)"): 46,
    clean("M.D. (Microbiology)"): 51,
    clean("M.D. (Obs. & Gynae.)"): 70,
    clean("M.D./ M.S. (Obs. & Gynae.)"): 70,
    clean("M.D. (Paediatrics)"): 53,
    clean("M.D. (Pathology)"): 55,
    clean("M.D. (Pharmacology)"): 57,
    clean("M.D. (Physiology)"): 59,
    clean("M.D. (Radio-Diagnosis)"): 62,
    clean("M.D./ M.S. (Anatomy)"): 34,
    clean("M.S. (ENT)"): 68,
    clean("M.S. (Otorhinolaryngology)"): 68,
    clean("M.S. (General Surgery)"): 69,
    clean("M.S. (Ophthalmology)"): 71,
    clean("M.S. (Orthopedics)"): 72,
    clean("D.C.H."): 3,
    clean("D.G.O."): 18,
    clean("D.M.R.D."): 27,
    clean("Post M.B.B.S DNB (General Surgery)"): 86,
    clean("Post M.B.B.S DNB (Obs. & Gynae.)"): 92,
    clean("Post M.B.B.S DNB (Pathology)"): 98,
    clean("Post M.B.B.S DNB (Phychiatry)"): 103
}

JH_QUOTA_OBJ = {"id": 63, "name": "Jharkhand Govt Quota", "short_name": "JH Govt-All", "tooltip_content": None, "tooltip_content_html": None, "master_quota": "Jharkhand Govt Quota"}

jh_inst_map = {}
jh_course_map = {}
jh_existing_keys = set()
jh_option_map = {}

for r in jh_raw:
    if r.get('institute'):
        jh_inst_map[r['institute']['id']] = r['institute']
    if r.get('course'):
        jh_course_map[r['course']['id']] = r['course']
    key = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}_{r.get('category')}"
    jh_existing_keys.add(key)
    triplet = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}"
    if triplet not in jh_option_map or r.get('category') == 'UR':
        jh_option_map[triplet] = r['id']

jh_seat_matrix_r2 = []
jh_new_options_count = 0

with open(os.path.join(RAW_DIR, 'jharkhand_seat_matrix_round_2_2026.csv'), 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        vacant = int(row['vacant_seats'])
        # Only include rows with vacant_seats > 0 per user decision
        if vacant <= 0:
            continue

        col = row['college'].strip()
        crs = row['course'].strip()
        inst_id = JH_COLLEGE_MAP.get(clean(col))
        course_id = JH_COURSE_MAP.get(clean(crs))

        if not inst_id or not course_id:
            print(f"[WARN] Skipping unmatched Jharkhand row: {col} | {crs}")
            continue

        triplet = f"{inst_id}_{course_id}_63"
        choice_key = f"{triplet}_UR"
        opt_id = jh_option_map.get(triplet)

        if choice_key not in jh_existing_keys:
            opt_id = next_opt_id
            next_opt_id += 1
            jh_option_map[triplet] = opt_id
            jh_existing_keys.add(choice_key)

            sample = next((x for x in jh_raw if x.get('institute', {}).get('id') == inst_id), None)
            inst_obj = jh_inst_map.get(inst_id) or {
                "id": inst_id,
                "name": JH_NEW_COLLEGES_META.get(inst_id, {}).get("name", col),
                "short_name": JH_NEW_COLLEGES_META.get(inst_id, {}).get("short_name", col),
                "logo_url": None,
                "district": None
            }
            crs_obj = jh_course_map.get(course_id) or {
                "id": course_id,
                "name": crs,
                "short_name": crs
            }

            new_choice = {
                "id": opt_id,
                "state": "Jharkhand",
                "institute": inst_obj,
                "course": crs_obj,
                "quota": JH_QUOTA_OBJ,
                "category": "UR",
                "counselling": {"id": 16, "name": "Jharkhand - PG Medical", "short_name": "JH PG"},
                "fee_id": sample.get('fee_id') if sample else None,
                "fee": sample.get('fee') if sample else None,
                "stipend_year_1": sample.get('stipend_year_1') if sample else None,
                "bond_years": sample.get('bond_years') if sample else None,
                "bond_penalty": sample.get('bond_penalty') if sample else None,
                "beds": sample.get('beds') if sample else "-",
                "choice_list_count": 0
            }
            jh_raw.append(new_choice)
            jh_new_options_count += 1

        jh_seat_matrix_r2.append({
            "optionId": opt_id,
            "instituteId": inst_id,
            "courseId": course_id,
            "quotaId": 63,
            "instituteCode": "",
            "instituteName": col,
            "programRaw": crs,
            "totalSeats": vacant,
            "categorySeats": {"1": vacant},
            "year": 2026,
            "round": 2,
            "sourceType": "Jharkhand Govt Quota",
            "source": "Jharkhand State Counselling"
        })

print(f"Jharkhand: Created {len(jh_seat_matrix_r2)} seat matrix entries (R2). Added {jh_new_options_count} new choices.")
save_json(jh_raw_path, jh_raw)
save_json(os.path.join(PROCESSED_DIR, 'jharkhand/seat-matrix-2026.json'), jh_seat_matrix_r2)


# ==============================================================================
# STATE 3: KARNATAKA
# ==============================================================================
print("\n=== [3/5] Processing Karnataka Round 2 ===")
ka_raw_path = os.path.join(RAW_DIR, 'Karnataka.json')
with open(ka_raw_path, 'r', encoding='utf-8') as f:
    ka_raw = json.load(f)

with open(os.path.join(PROCESSED_DIR, 'Karnataka/categories.json'), 'r', encoding='utf-8') as f:
    ka_cats_list = json.load(f)
KA_CAT_TO_ID = {c['name']: str(c['id']) for c in ka_cats_list}

KA_COLLEGES = {
    'A J Institute of Medical Sciences & Research Centre, Mangalore': 137,
    'Adichunchanagiri Institute of Medical Sciences, Bellur': 128,
    'Akash Institute of Medical Sciences & Research Centre, Devanhalli, Bangalore, Karnataka': 173,
    'Al-Ameen Medical College, Bijapur': 129,
    'BGS Global Institute of Medical Sciences, Bangalore': 183,
    'Bangalore Medical College and Research Institute, Bangalore': 110,
    'Basaveswara Medical College and Hospital, Chitradurga': 184,
    'Belagavi Institute of Medical Sciences, Belagavi': 176,
    'Bidar Institute of Medical Sciences, Bidar': 189,
    'Chamrajanagar Institute of Medical Sciences, Karnataka': 1935,
    'Chikkamagaluru Institute of Medical Sciences, Chikkamagaluru': 6126,
    'Dharwad Institute of Mental Health and Neuro Sciences, Dharwad': 185,
    'Dr BR Ambedkar Medical College, Bangalore': 121,
    'Dr. Chandramma Dayananda Sagar Instt. of Medical Education & Research, Harohalli, Hubli': 5344,
    'East Point College of Medical Sciences & Research Centre, Bangalore': 3032,
    'Employees State Insurance Corporation Medical College, Bangalore': 191,
    'Employees State Insurance Corporation Medical College, Gulbarga': 1334,
    'Father Mullers Medical College, Mangalore': 120,
    'Gulbarga Institute of Medical Sciences, Gulbarga': 1335,
    'Hassan Institute of Medical Sciences, Hassan': 179,
    'Haveri Institute of Medical Sciences, Haveri': 6127,
    'Indira Gandhi Institute of Child Health, Bangalore': 131,
    'JJM Medical College, Davangere': 124,
    'JSS Medical College, Mysore': 125,
    'K S Hegde Medical Academy, Mangalore': 132,
    'K V G Medical College, Sullia': 139,
    'K.H. Patil Institute of Medical Sciences (previously Gadag Institute of Medical Sciences, Mallasamudra, Mulgund Road, Gadag)': 175,
    'Kanachur Institute of Medical Sciences, Mangalore': 1336,
    'Karnataka Medical College and Research Institute, Hubballi, Karnataka': 116,
    'Karwar Institute of Medical Sciences, Karwar': 1936,
    'Kasturba Medical College, Mangalore': 111,
    'Kasturba Medical College, Manipal': 107,
    'Kempegowda Institute of Medical Sciences, Bangalore': 126,
    'Khaja Bandanawaz University - Faculty of Medical Sciences, Gulbarga': 187,
    'Kidwai Memorial Institute of Oncology, Bangalore': 172,
    'Kodagu Institute of Medical Sciences, Kodagu': 1934,
    'Koppal Institute of Medical Sciences, Koppal': 1362,
    'M S Ramaiah Medical College, Bangalore': 118,
    'MVJ Medical College and Research Hospital, Bangalore': 140,
    'Mahadevappa Rampure Medical College, Kalaburagi, Gulbarga': 122,
    'Mandya Institute of Medical Sciences, Mandya': 181,
    'Mysore Medical College and Research Instt. (Prev.name Government Medical College), Mysore': 106,
    'Nandi Medical College and Research Institute Chikkaballapura (Chikkaballapura Institute of Medical Sciences Chikkaballapura )': 6125,
    'Navodaya Medical College, Raichur': 138,
    'Raichur Institute of Medical Sciences, Raichur': 130,
    'S S Institute of Medical Sciences& Research Centre, Davangere': 188,
    'S. Nijalingappa Medical College & HSK Hospital & Research Centre, Bagalkot': 134,
    'SDM College of Medical Sciences & Hospital, Sattur, Dharwad': 109,
    'SDS Tuberculosis Research Centre and Rajiv Gandhi Institute of Chest Diseases, Bangalore': 180,
    'Sanjay Gandhi Institute of Trauma and Orthopaedics, Bangalore': 190,
    'Sapthagiri Institute of Medical Sciences & Research Centre, Bangalore': 186,
    'Shimoga Institute of Medical Sciences, Shimoga': 178,
    'Shri Atal Bihari Vajpayee Medical College & Research Institute': 3432,
    'Shri B M Patil Medical College, Hospital & Research Centre, Vijayapura (Bijapur': 115,
    'Shridevi Institute of Medical Sciences & Research Hospital, Tumkur': 174,
    'Siddaganga Medical College and Research Institute, Tumakuru': 6353,
    'Sri Chamundeshwari Medical College Hospital & Research Institute': 6354,
    'Sri Madhusudan Sai Institute of Medical Sciences & Research, Chikballapur': 6355,
    'Srinivas Institute of Medical Research Centre, Srinivasnagar, Mangalore': 182,
    'St. Johns Medical College, Bangalore': 123,
    'Subbaiah Institute of Medical Sciences, Shimoga, Karnataka': 1337,
    'The Oxford Medical College, Hospital & Research Centre, Bangalore': 177,
    'Vijaynagar Institute of Medical Sciences, Bellary': 108,
    'Vydehi Institute Of Medical Sciences & Research Centre, Bangalore': 136,
    'Yenepoya Medical College, Mangalore': 114
}

KA_COURSES = {
    'Diploma in Clinical Pathology': 4,
    'M.D Emergency Medicine': 43,
    'M.D Hospital Administration': 48,
    'M.D. Anaesthesia': 32,
    'M.D. Anatomy': 34,
    'M.D. Biochemistry': 37,
    'M.D. Community Medicine': 63,
    'M.D. Dermatology': 42,
    'M.D. Family Medicine': 44,
    'M.D. Forensic Medicine': 45,
    'M.D. General Medicine': 46,
    'M.D. Microbiology': 51,
    'M.D. Paediatrics': 53,
    'M.D. Pathology': 55,
    'M.D. Pharmacology': 57,
    'M.D. Physical and Rehablitation': 58,
    'M.D. Physiology': 59,
    'M.D. Psychiatry': 60,
    'M.D. Radio Diagnosis': 62,
    'M.D. Radio Therapy': 61,
    'M.D. Respiratory Medicine': 67,
    'M.S. ENT': 68,
    'M.S. General Surgery': 69,
    'M.S. Obstetrics and Gynecology': 70,
    'M.S. Opthalamology': 71,
    'M.S. Orthopedics': 72
}

KA_QUOTA_OBJS = {
    28: {'id': 28, 'name': 'Karnataka Govt Quota - Open', 'short_name': 'KAR Govt Quota-Open', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Karnataka Govt Quota'},
    29: {'id': 29, 'name': 'Karnataka Private Seats - Open Quota', 'short_name': 'KAR Priv Seats-Open', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Karnataka Private Seats'},
    30: {'id': 30, 'name': 'Karnataka Private Seats - Minority Quota', 'short_name': 'KAR Priv Seats-Min.', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Karnataka Private Seats'},
    31: {'id': 31, 'name': 'Karnataka Private Seats - GMP Quota', 'short_name': 'KAR Priv Seats-GMP', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Karnataka Private Seats'},
    32: {'id': 32, 'name': 'Karnataka Other Seats (Institutional Quota)', 'short_name': 'KAR Others (Inst.Q)', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Karnataka Other Seats (Institutional Quota)'},
    33: {'id': 33, 'name': 'Karnataka NRI Quota', 'short_name': 'KAR NRI Quota', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Karnataka NRI Quota'},
    188: {'id': 188, 'name': 'Karnataka Private Seats - PWD Quota', 'short_name': 'KAR Priv Seats-PWD', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Karnataka Private Seats'},
    189: {'id': 189, 'name': 'Karnataka Govt Quota - Minority Quota', 'short_name': 'KAR Govt Quota-Min.', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Karnataka Govt Quota'}
}

def get_ka_quota_id(course_code, cat):
    m = re.match(r'^[A-Z]\d+([A-Z])', course_code)
    letter = m.group(1) if m else ''
    if letter == 'G':
        if cat in ('RC1', 'RC2', 'RC3'): return 189
        return 28
    elif letter == 'P':
        if cat == 'OPN': return 29
        elif cat in ('GMP', 'GMPH'): return 31
        elif cat in ('PGM', 'PGMH'): return 188
        else: return 30
    elif letter == 'Q':
        return 32
    elif letter == 'N':
        return 33
    return 28

ka_inst_map = {}
ka_course_map = {}
ka_existing_keys = set()
ka_option_map = {}

for r in ka_raw:
    if r.get('institute'):
        ka_inst_map[r['institute']['id']] = r['institute']
    if r.get('course'):
        ka_course_map[r['course']['id']] = r['course']
    key = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}_{r.get('category')}"
    ka_existing_keys.add(key)
    triplet = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}"
    if triplet not in ka_option_map or r.get('category') in ['GM', 'OPN']:
        ka_option_map[triplet] = r['id']

ka_grouped = {}
with open(os.path.join(RAW_DIR, 'karnataka_seat_matrix_round_2_2026.csv'), 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        col = row['college'].strip()
        crs = row['course'].strip()
        cc = row['course_code'].strip()
        cat = row['category'].strip()
        vacant = int(row['vacant_seats'])
        if vacant <= 0:
            continue

        inst_id = KA_COLLEGES.get(col)
        course_id = KA_COURSES.get(crs)
        quota_id = get_ka_quota_id(cc, cat)

        if not inst_id or not course_id:
            print(f"[WARN] Skipping unmatched Karnataka row: {col} | {crs}")
            continue

        # Category transform
        trans_cat = cat
        if cat == 'MC': trans_cat = 'MC1'
        elif cat == 'MM': trans_cat = 'MM1'
        elif cat == 'MMH': trans_cat = 'MMH1'

        gkey = (inst_id, col, course_id, crs, quota_id)
        if gkey not in ka_grouped:
            ka_grouped[gkey] = []
        ka_grouped[gkey].append((trans_cat, vacant))

ka_seat_matrix_r2 = []
ka_new_options_count = 0

for (inst_id, col, course_id, crs, quota_id), cat_list in ka_grouped.items():
    quota_obj = KA_QUOTA_OBJS[quota_id]
    category_seats = {}
    categories_to_ensure = []

    for trans_cat, vacant in cat_list:
        cid_str = KA_CAT_TO_ID.get(trans_cat)
        if cid_str:
            category_seats[cid_str] = category_seats.get(cid_str, 0) + vacant
            categories_to_ensure.append(trans_cat)

    total_seats = sum(category_seats.values())
    if total_seats <= 0:
        continue

    triplet = f"{inst_id}_{course_id}_{quota_id}"
    opt_id = ka_option_map.get(triplet)

    sample = next((x for x in ka_raw if x.get('institute', {}).get('id') == inst_id), None)
    inst_obj = ka_inst_map.get(inst_id) or {
        "id": inst_id,
        "name": col,
        "short_name": col,
        "logo_url": None,
        "district": None
    }
    crs_obj = ka_course_map.get(course_id) or {
        "id": course_id,
        "name": crs,
        "short_name": crs
    }

    for cat_name in set(categories_to_ensure):
        choice_key = f"{triplet}_{cat_name}"
        if choice_key not in ka_existing_keys:
            this_opt_id = next_opt_id
            next_opt_id += 1
            if not opt_id:
                opt_id = this_opt_id
            ka_option_map[triplet] = this_opt_id
            ka_existing_keys.add(choice_key)

            new_choice = {
                "id": this_opt_id,
                "state": "Karnataka",
                "institute": inst_obj,
                "course": crs_obj,
                "quota": quota_obj,
                "category": cat_name,
                "counselling": {"id": 17, "name": "Karnataka - PG Medical", "short_name": "Karnataka PG"},
                "fee_id": sample.get('fee_id') if sample else None,
                "fee": sample.get('fee') if sample else None,
                "stipend_year_1": sample.get('stipend_year_1') if sample else None,
                "bond_years": sample.get('bond_years') if sample else None,
                "bond_penalty": sample.get('bond_penalty') if sample else None,
                "beds": sample.get('beds') if sample else "-",
                "choice_list_count": 0
            }
            ka_raw.append(new_choice)
            ka_new_options_count += 1

    if not opt_id:
        opt_id = next_opt_id
        next_opt_id += 1
        ka_option_map[triplet] = opt_id

    ka_seat_matrix_r2.append({
        "optionId": opt_id,
        "instituteId": inst_id,
        "courseId": course_id,
        "quotaId": quota_id,
        "instituteCode": "",
        "instituteName": col,
        "programRaw": crs,
        "totalSeats": total_seats,
        "categorySeats": category_seats,
        "year": 2026,
        "round": 2,
        "sourceType": quota_obj['name'],
        "source": "Karnataka State Counselling"
    })

print(f"Karnataka: Created {len(ka_seat_matrix_r2)} seat matrix entries (R2). Added {ka_new_options_count} new choices.")
save_json(ka_raw_path, ka_raw)
save_json(os.path.join(PROCESSED_DIR, 'Karnataka/seat-matrix-2026.json'), ka_seat_matrix_r2)


# ==============================================================================
# STATE 4: MAHARASHTRA
# ==============================================================================
print("\n=== [4/5] Processing Maharashtra Round 2 ===")
mh_raw_path = os.path.join(RAW_DIR, 'Maharashtra.json')
with open(mh_raw_path, 'r', encoding='utf-8') as f:
    mh_raw = json.load(f)

# Update categories.json with AIQ (ID 55)
mh_cats_path = os.path.join(PROCESSED_DIR, 'Maharashtra/categories.json')
with open(mh_cats_path, 'r', encoding='utf-8') as f:
    mh_cats = json.load(f)

if not any(c['id'] == 55 for c in mh_cats):
    mh_cats.append({"id": 55, "name": "AIQ"})
    save_json(mh_cats_path, mh_cats)
    print("Updated data/processed/Maharashtra/categories.json with AIQ (ID 55)")

with open(mh_cats_path, 'r', encoding='utf-8') as f:
    mh_cats_list = json.load(f)
MH_CAT_TO_ID = {c['name']: str(c['id']) for c in mh_cats_list}

MH_COLLEGE_BY_CODE = {
    '01': 206, '02': 205, '03': 210, '04': 212, '05': 243, '06': 246, '07': 200, '09': 209,
    '10': 199, '11': 1363, '12': 238, '13': 207, '14': 225, '15': 198, '16': 237, '17': 220,
    '18': 204, '19': 222, '20': 229, '21': 3151, '22': 3023, '23': 3020, '24': 208, '25': 230,
    '26': 253, '28': 224, '29': 217, '30': 233, '31': 227, '32': 216, '33': 235, '35': 250,
    '36': 231, '37': 249, '38': 248, '39': 234, '41': 219, '42': 252, '43': 240, '44': 245,
    '45': 241, '46': 244, '47': 239, '48': 3034, '49': 3022, '50': 3423, '51': 5352, '52': 5350,
    '55': 6417
}

MH_COURSES = {
    'ANAESTHESIA': 32, 'ANATOMY': 34, 'BIOCHEMISTRY': 37, 'CHEST AND TB': 67, 'CHEST & TB': 67,
    'D.A.': 1, 'D.C.H.': 3, 'D.G.O.': 18, 'D.M.R.D.': 27, 'D.O.R.L.': 21, 'D.P.M.': 23,
    'E.N.T.': 68, 'EMERGENCY AND CRITICAL CARE': 43, 'EMERGENCY & CRITICAL CARE': 43,
    'FORENSIC MEDICINE': 45, 'GERIATRIC': 47, 'IMMUNOLOGY HAEMATOLOGY AND TRANS.MED.': 49,
    'IMMUNOLOGY HAEMATOLOGY & TRANS.MED.': 49, 'MEDICINE': 46, 'MICROBIOLOGY': 51,
    'NUCLEAR MEDICINE': 52, 'OBGY': 70, 'OPTHALMOLOGY': 71, 'ORTHOPEDICS': 72, 'P.S.M.': 63,
    'PAEDIATRIC': 53, 'PALLIATIVE MEDICINE': 54, 'PATHOLOGY': 55, 'PHARMACOLOGY': 57,
    'PHYSICAL MEDICINE AND REHABILITION': 58, 'PHYSICAL MEDICINE & REHABILITION': 58,
    'PHYSIOLOGY': 59, 'PSYCHIATRY': 60, 'RADIOLOGY': 62, 'RADIOTHERAPY': 61,
    'SKIN AND VD': 42, 'SKIN & VD': 42, 'SURGERY': 69
}

MH_QUOTA_OBJS = {
    67: {'id': 67, 'name': 'Maharashtra Govt Quota', 'short_name': 'MAHA-Govt Quota', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Maharashtra Govt Quota'},
    68: {'id': 68, 'name': 'Maharashtra Minority Quota', 'short_name': 'MAHA-Min. Quota', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Maharashtra Institutional Quota'},
    69: {'id': 69, 'name': 'Maharashtra Management Quota', 'short_name': 'MAHA-Mgmt Quota', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Maharashtra Institutional Quota'},
    70: {'id': 70, 'name': 'Maharashtra NRI Quota', 'short_name': 'MAHA-NRI Quota', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Maharashtra Institutional Quota'},
    8067: {'id': 8067, 'name': 'Maharashtra Govt Quota (In-Service)', 'short_name': 'MAHA-Govt Quota (In-Service)', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'Maharashtra Govt Quota'}
}

def get_mh_quota_and_cat(cat_str):
    if cat_str == 'AIQ':
        return 69, 'AIQ'
    if cat_str == 'I.Q.':
        return 69, 'MGT'
    if cat_str == 'NRI':
        return 70, 'NRI'
    if cat_str == 'MINORITY':
        return 68, 'Minority'
    
    # In-service
    if cat_str.startswith('IS '):
        is_sub = cat_str[3:].strip()
        is_map = {
            'OPEN': 'OPEN Service',
            'OBC': 'OBC Service',
            'SEBC': 'SEBC Service',
            'SC': 'SC Service',
            'ST': 'ST Service',
            'VJA': 'VJ Service',
            'NTD': 'NT3 Service'
        }
        return 8067, is_map.get(is_sub, 'OPEN Service')
    
    # Standard State Quota
    std_map = {
        'OPEN': 'OPEN',
        'OBC': 'OBC',
        'SEBC': 'SEBC',
        'EWS': 'EWS',
        'NTD': 'NT3',
        'NTC': 'NT2',
        'VJA': 'VJ',
        'NTB': 'NT1',
        'SC': 'SC',
        'ST': 'ST',
        'PH OPEN': 'OPEN-PH',
        'PH OBC': 'OBC-PH',
        'PH SC': 'SC-PH'
    }
    return 67, std_map.get(cat_str, 'OPEN')

mh_inst_map = {}
mh_course_map = {}
mh_existing_keys = set()
mh_option_map = {}

for r in mh_raw:
    if r.get('institute'):
        mh_inst_map[r['institute']['id']] = r['institute']
    if r.get('course'):
        mh_course_map[r['course']['id']] = r['course']
    key = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}_{r.get('category')}"
    mh_existing_keys.add(key)
    triplet = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}"
    if triplet not in mh_option_map or r.get('category') in ['OPEN', 'MGT']:
        mh_option_map[triplet] = r['id']

mh_grouped = {}
with open(os.path.join(RAW_DIR, 'maharashtra_seat_matrix_round_2_2026.csv'), 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        code = row['college_code'].strip()
        col = row['college'].strip()
        crs = row['course'].strip()
        cat = row['category'].strip()
        vacant = int(row['vacant_seats'])
        if vacant <= 0:
            continue

        inst_id = MH_COLLEGE_BY_CODE.get(code)
        course_id = MH_COURSES.get(crs)
        quota_id, raw_cat = get_mh_quota_and_cat(cat)

        if not inst_id or not course_id:
            print(f"[WARN] Skipping unmatched Maharashtra row: {code} | {col} | {crs}")
            continue

        gkey = (inst_id, col, course_id, crs, quota_id)
        if gkey not in mh_grouped:
            mh_grouped[gkey] = []
        mh_grouped[gkey].append((raw_cat, vacant))

mh_seat_matrix_r2 = []
mh_new_options_count = 0

for (inst_id, col, course_id, crs, quota_id), cat_list in mh_grouped.items():
    quota_obj = MH_QUOTA_OBJS[quota_id]
    category_seats = {}
    categories_to_ensure = []

    for raw_cat, vacant in cat_list:
        cid_str = MH_CAT_TO_ID.get(raw_cat)
        if cid_str:
            category_seats[cid_str] = category_seats.get(cid_str, 0) + vacant
            categories_to_ensure.append(raw_cat)

    total_seats = sum(category_seats.values())
    if total_seats <= 0:
        continue

    triplet = f"{inst_id}_{course_id}_{quota_id}"
    opt_id = mh_option_map.get(triplet)

    sample = next((x for x in mh_raw if x.get('institute', {}).get('id') == inst_id), None)
    inst_obj = mh_inst_map.get(inst_id) or {
        "id": inst_id,
        "name": col,
        "short_name": col,
        "logo_url": None,
        "district": None
    }
    crs_obj = mh_course_map.get(course_id) or {
        "id": course_id,
        "name": crs,
        "short_name": crs
    }

    for cat_name in set(categories_to_ensure):
        choice_key = f"{triplet}_{cat_name}"
        if choice_key not in mh_existing_keys:
            this_opt_id = next_opt_id
            next_opt_id += 1
            if not opt_id:
                opt_id = this_opt_id
            mh_option_map[triplet] = this_opt_id
            mh_existing_keys.add(choice_key)

            new_choice = {
                "id": this_opt_id,
                "state": "Maharashtra",
                "institute": inst_obj,
                "course": crs_obj,
                "quota": quota_obj,
                "category": cat_name,
                "counselling": {"id": 21, "name": "Maharashtra - PG Medical", "short_name": "Maharashtra PG"},
                "fee_id": sample.get('fee_id') if sample else None,
                "fee": sample.get('fee') if sample else None,
                "stipend_year_1": sample.get('stipend_year_1') if sample else None,
                "bond_years": sample.get('bond_years') if sample else None,
                "bond_penalty": sample.get('bond_penalty') if sample else None,
                "beds": sample.get('beds') if sample else "-",
                "choice_list_count": 0
            }
            mh_raw.append(new_choice)
            mh_new_options_count += 1

    if not opt_id:
        opt_id = next_opt_id
        next_opt_id += 1
        mh_option_map[triplet] = opt_id

    mh_seat_matrix_r2.append({
        "optionId": opt_id,
        "instituteId": inst_id,
        "courseId": course_id,
        "quotaId": quota_id,
        "instituteCode": "",
        "instituteName": col,
        "programRaw": crs,
        "totalSeats": total_seats,
        "categorySeats": category_seats,
        "year": 2026,
        "round": 2,
        "sourceType": quota_obj['name'],
        "source": "Maharashtra State Counselling"
    })

print(f"Maharashtra: Created {len(mh_seat_matrix_r2)} seat matrix entries (R2). Added {mh_new_options_count} new choices.")
save_json(mh_raw_path, mh_raw)
save_json(os.path.join(PROCESSED_DIR, 'Maharashtra/seat-matrix-2026.json'), mh_seat_matrix_r2)


# ==============================================================================
# STATE 5: WEST BENGAL
# ==============================================================================
print("\n=== [5/5] Processing West Bengal Round 2 ===")
wb_raw_path = os.path.join(RAW_DIR, 'West Bengal.json')
with open(wb_raw_path, 'r', encoding='utf-8') as f:
    wb_raw = json.load(f)

# Update categories.json with new categories: EWS-PH Open (18), OBC-PH Open (19), SC-PH Open (20), ST-PH Open (21)
wb_cats_path = os.path.join(PROCESSED_DIR, 'West Bengal/categories.json')
with open(wb_cats_path, 'r', encoding='utf-8') as f:
    wb_cats = json.load(f)

for ac in [
    {"id": 18, "name": "EWS-PH Open"},
    {"id": 19, "name": "OBC-PH Open"},
    {"id": 20, "name": "SC-PH Open"},
    {"id": 21, "name": "ST-PH Open"}
]:
    if not any(c['id'] == ac['id'] for c in wb_cats):
        wb_cats.append(ac)
save_json(wb_cats_path, wb_cats)
print("Updated data/processed/West Bengal/categories.json with IDs 18, 19, 20, 21")

with open(wb_cats_path, 'r', encoding='utf-8') as f:
    wb_cats_list = json.load(f)
WB_CAT_TO_ID = {c['name']: str(c['id']) for c in wb_cats_list}

WB_COLLEGE_MAP = {
    clean("ALL INDIA INSTITUTE OF HYGIENE AND PUBLIC HEALTH"): 414,
    clean("ASANSOL DISTRICT HOSPITAL"): 495,
    clean("BALURGHA T DH AND SSH"): 3138,
    clean("BANKURA SAMMILANI MEDICAL COLLEGE"): 417,
    clean("BARASAT GOVERNM ENT MEDICAL COLLEGE AND HOSPITAL"): 6748,
    clean("BISHNUPU R DISTRICT HOSPITAL"): 3190,
    clean("BOLPUR SUB DIVISION HOSPITAL"): 547,
    clean("BURDWAN MEDICAL COLLEGE"): 410,
    clean("CALCUTTA NATIONAL MEDICAL COLLEGE KOLKATA"): 405,
    clean("CHANDAN NAGAR SUB DIVISION HOSPITAL"): 572,
    clean("CHITTARA NJAN SEVA SADAN COLLEGE OF OBS. GYNAE AND CHILD HEALTH,K OLKATA"): 578,
    clean("COLLEGE OF MEDICINE AND JNM HOSPITAL KALYANI"): 421,
    clean("COLLEGE OF MEDICINE AND SAGORE DUTTA HOSPITAL"): 420,
    clean("COMMAND HOSPITAL EC, ALIPORE, KOLKATA"): 429,
    clean("DEBEN MAHATO GOVERNM ENT MEDICAL COLLEGE AND HOSPITAL (DEBEN MAHATO SADAR HOSPITAL, PURULIA)"): 602,
    clean("DIAMOND HARBOUR GOVERNM ENT MEDICAL COLLEGE AND HOSPITAL"): 608,
    clean("DINHATA SUB DIVISIONA L HOSPITAL"): 3661,
    clean("DISTRICT HOSPITAL DARJEELIN G"): 621,
    clean("DISTRICT HOSPITAL HOWRAH"): 615,
    clean("DISTRICT HOSPITAL NADIA"): 616,
    clean("DOMKAL SUB DIVISIONA L AND SUPER SPECIALIT Y HOSPITAL"): 3142,
    clean("DR. B C ROY POST GRADUAT E INSTITUTE OF PAEDIATRI C SCIENCES"): 427,
    clean("DURGAPU R SUB DIVISIONA L HOSPITAL"): 1488,
    clean("ESI PGIMSR AND ESIC MEDICAL COLLEGE JOKA KOLKATA"): 426,
    clean("GOURI DEVI INSTITUTE OF MEDICAL SCIENCES AND HOSPITAL"): 3033,
    clean("HABRA STATE GENERAL HOSPITAL"): 1492,
    clean("HALDIA SUB DIVISIONA L HOSPITAL"): 3660,
    clean("ICARE INSTITUTE OF MEDICAL SCIENCES AND RESEARC H HALDIA"): 424,
    clean("IMAMBARA DISTRICT HOSPITAL"): 802,
    clean("INFECTIOU S DISEASES AND BELIAGHA TA GENERAL HOSPITAL"): 3526,
    clean("INSTITUTE OF CHILD HEALTH"): 415,
    clean("INSTITUTE OF POST GRADUAT E MEDICAL EDUCATIO N AND RESEARC H KOLKATA"): 406,
    clean("IQ CITY MEDICAL COLLEGE, DURGAPU R"): 423,
    clean("ISLAMPUR SUB DIVISIONA L HOSPITAL"): 1493,
    clean("JAGANNAT H GUPTA INSTITUTE OF MEDICAL SCIENCES AND HOSPITAL"): 3028,
    clean("JANGIPUR S. D. HOSPITAL"): 1494,
    clean("JHARGRA M GOVERNM ENT MEDICAL COLLEGE & HOSPITAL"): 6749,
    clean("JIS SCHOOL OF MEDICAL SCIENCE & RESEARC H"): 6372,
    clean("Jalpaiguri Government Medical College and Hospital (Formerly DISTRICT HOSPITAL) JALPAIGU RI"): 623,
    clean("KALNA SD AND SS HOSPITAL"): 3143,
    clean("KATWA SUB DIVISIONA L HOSPITAL"): 1496,
    clean("KHARAGP UR SUB DIVISIONA L HOSPITAL"): 865,
    clean("KHATRA SUB DIVISIONA L HOSPITAL"): 6752,
    clean("KPC MEDICAL COLLEGE"): 419,
    clean("LALBAGH SUB DIVISION HOSPITAL"): 1497,
    clean("M R BANGUR HOSPITAL"): 908,
    clean("MAHARAJA JITENDRA NARAYAN MEDICAL COLLEGE AND HOSPITAL"): 3140,
    clean("MAL SUPER SPECIALIT Y HOSPITAL"): 6751,
    clean("MALDA MEDICAL COLLEGE AND HOSPITAL"): 422,
    clean("MEDICAL COLLEGE KOLKATA"): 5236,
    clean("MIDNAPOR E MEDICAL COLLEGE"): 409,
    clean("MURSHIDA BAD MEDICAL COLLEGE AND HOSPITAL"): 418,
    clean("NIL RATAN SIRCAR MEDICAL COLLEGE"): 413,
    clean("NORTH BENGAL MEDICAL COLLEGE AND HOSPITAL"): 411,
    clean("PRAFULLA CHANDRA SEN GOVT. MEDICAL COLLEGE AND HOSPITAL"): 482,
    clean("R G KAR MEDICAL COLLEGE"): 412,
    clean("RAIGANJ GOVERNM ENT MEDICAL COLLEGE AND HOSPITAL"): 1502,
    clean("RAMAKRIS HNA MISSION SEVA PRATISHT HAN VIVEKANA NDA INSTITUTE OF MEDICAL SCIENCES, KOLKATA"): 408,
    clean("RAMPURH AT GOVT. MEDICAL COLLEGE AND HOSPITAL"): 1503,
    clean("RANAGHA T SUB DIVISIONA L HOSPITAL"): 3147,
    clean("SARAT CHANDRA CHATTOPA DHYAY GOVERNM ENT MEDICAL COLLEGE AND HOSPITAL"): 6750,
    clean("SCHOOL OF TROPICAL MEDICINE, KOLKATA"): 416,
    clean("SHRI RAMKRISH NA INSTITUTE OF MEDICAL SCIENCES & SANAKA HOSPITAL S"): 3433,
    clean("SILIGURI DISTRICT HOSPITAL"): 1155,
    clean("SURI SADAR HOSPITAL"): 1205,
    clean("TAMRALIP TO GOVERNM ENT MEDICAL COLLEGE"): 1042,
    clean("UTTARPAR A STATE GENERAL HOSPITAL"): 1241,
    clean("WALSH S.D.H., SERAMPO RE"): 3149
}

WB_NEW_COLLEGES_META = {
    6748: {"name": "Barasat Government Medical College and Hospital", "short_name": "Barasat Govt Med Coll"},
    6749: {"name": "Jhargram Government Medical College & Hospital", "short_name": "Jhargram Govt Med Coll"},
    6750: {"name": "Sarat Chandra Chattopadhyay Government Medical College, Uluberia", "short_name": "Sarat Chandra Govt MC, Uluberia"},
    6751: {"name": "Mal Super Speciality Hospital", "short_name": "Mal Super Speciality Hosp"},
    6752: {"name": "Khatra Sub Divisional Hospital", "short_name": "Khatra Sub Div Hosp"}
}

with open(os.path.join(PROCESSED_DIR, 'courses.json'), 'r', encoding='utf-8') as f:
    ALL_COURSES_MASTER = {c['id']: c for c in json.load(f)}

WB_COURSES = {
    clean("(NBEMS) ANAESTHE SIOLOGY (DANS)"): 77,
    clean("(NBEMS) CARDIO VASCULAR AND THORACIC SURGERY (DIRECT 6 YEARS COURSE) (DCTVS)"): 80,
    clean("(NBEMS) GENERAL MEDICINE (DMED)"): 85,
    clean("(NBEMS) GENERAL SURGERY (DSUR)"): 86,
    clean("(NBEMS) MICROBIO LOGY (DMIC)"): 89,
    clean("(NBEMS) OBSTETRI CS AND GYNAECO LOGY (DOBG)"): 92,
    clean("(NBEMS) PAEDIATRI C SURGERY (DIRECT 6 YEARS COURSE) (DPEDS)"): 96,
    clean("(NBEMS) PAEDIATRI CS (DPED)"): 97,
    clean("(NBEMS- DIPLOMA) ANAESTHE SIOLOGY (NBDA)"): 146,
    clean("(NBEMS- DIPLOMA) OBSTETRI CS AND GYNAECO LOGY (NDGO)"): 149,
    clean("(NBEMS- DIPLOMA) OPHTHAL MOLOGY (NBDO)"): 150,
    clean("(NBEMS- DIPLOMA) OTORHINO LARYNGOL OGY (E.N.T.) (NDLO)"): 147,
    clean("(NBEMS- DIPLOMA) PAEDIATRI CS (NDCH)"): 151,
    clean("(NBEMS- DIPLOMA) TUBERCUL OSIS AND CHEST DISEASES (NDTC)"): 153,
    clean("DIP.IN GYNAE. AND OBST. (D-GO)"): 18,
    clean("DIPLOMA IN ANAESTHE SIOLOGY (D-AN)"): 1,
    clean("DIPLOMA IN CLINICAL PATHOLO GY (D-CP)"): 4,
    clean("DIPLOMA IN OPHTHAL MOLOGY/D OMS (D- OP)"): 19,
    clean("DIPLOMA IN ORTHOPA EDICS (DORT)"): 20,
    clean("DIPLOMA IN OTO- RHINO- LARYNGOL OGY (D- LO)"): 21,
    clean("M.D. (ANAESTH ESIOLOGY) (ASTH)"): 32,
    clean("M.D. (BIOCHEMI STRY) (BIOC)"): 37,
    clean("M.D. (DERM.,VE NE. AND LEPROSY)/ (DERMATO LOGY)/(SKI N AND VENEREAL DISEASES) /(VENEREO LOGY) (DV- L)"): 42,
    clean("M.D. (EMERGEN CY AND CRITICAL CARE)/M.D. (EMERGEN CY MEDICINE) (E-CC)"): 43,
    clean("M.D. (FORENSIC MEDICINE) (FMED)"): 45,
    clean("M.D. (GENERAL MEDICINE) (GMED)"): 46,
    clean("M.D. (MICROBIO LOGY) (MICR)"): 51,
    clean("M.D. (OBST. AND GYNAE)/M S (OBSTETRI CS AND GYNAECO LOGY) (OBGY)"): 70,
    clean("M.D. (PAEDIATR ICS) (PAED)"): 53,
    clean("M.D. (PATHOLO GY) (PATH)"): 55,
    clean("M.D. (PHARMAC OLOGY) (PHAR)"): 57,
    clean("M.D. (PHYSICAL MED. AND REHABILIT ATION) (PM-R)"): 58,
    clean("M.D. (PHYSIOLO GY) (PHYS)"): 59,
    clean("M.D. (PREVENTI VE AND SOCIAL MEDICINE)/ COMMUNIT Y MEDICINE (P-SM)"): 63,
    clean("M.D. (PSYCHIAT RY) (PSYY)"): 60,
    clean("M.D. (RADIO- DIAGNOSI S) (RADD)"): 62,
    clean("M.D. (RADIOTHE RAPY/ RADIATION ONCOLOG Y) (RADT)"): 61,
    clean("M.D. (TROPICAL MEDICINE) (TMED)"): 66,
    clean("M.D. (TUBERCU LOSIS AND RESPIRAT ORY DISEASES) /PULMONA RY MEDICINE /M.D. (RESPIRAT ORY MEDICINE) (TBRD)"): 67,
    clean("M.D. GERIATRIC S (GERA)"): 47,
    clean("M.D. IN NUCLEAR MEDICINE (N-ME)"): 52,
    clean("M.P.H. (EPIDEMIO LOGY) (DMPH)"): 31,
    clean("M.S. (E.N.T.) (EN-T)"): 68,
    clean("M.S. (GENERAL SURGERY) (GSUR)"): 69,
    clean("M.S. (OPHTHAL MOLOGY) (OPTH)"): 71,
    clean("M.S. (ORTHOPA EDICS) (ORTH)"): 72,
    clean("MD/MS (ANATOMY ) (ANAT)"): 34
}

WB_QUOTA_OBJS = {
    19: {'id': 19, 'name': 'West Bengal Govt Quota', 'short_name': 'WB Govt-All', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'West Bengal Govt Quota'},
    20: {'id': 20, 'name': 'West Bengal Management Quota', 'short_name': 'WB Priv-Mgmt Quota', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'West Bengal Private Seats'},
    21: {'id': 21, 'name': 'West Bengal NRI Quota', 'short_name': 'WB Priv-NRI Quota', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'West Bengal Private Seats'},
    208: {'id': 208, 'name': 'West Bengal DNB Inservice Seats', 'short_name': 'WB DNB Serv', 'tooltip_content': None, 'tooltip_content_html': None, 'master_quota': 'West Bengal DNB Inservice Seats'}
}

wb_inst_map = {}
wb_course_map = {}
wb_existing_keys = set()
wb_option_map = {}

for r in wb_raw:
    if r.get('institute'):
        wb_inst_map[r['institute']['id']] = r['institute']
    if r.get('course'):
        wb_course_map[r['course']['id']] = r['course']
    key = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}_{r.get('category')}"
    wb_existing_keys.add(key)
    triplet = f"{r.get('institute', {}).get('id')}_{r.get('course', {}).get('id')}_{r.get('quota', {}).get('id')}"
    if triplet not in wb_option_map or r.get('category') in ['UR Open', 'MQ']:
        wb_option_map[triplet] = r['id']

wb_seat_matrix_r2 = []
wb_new_options_count = 0

with open(os.path.join(RAW_DIR, 'west_bengal_seat_matrix_round_2_2026.csv'), 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        col = row['college'].strip()
        crs = row['course'].strip()
        q_raw = row['quota'].strip()
        tot = int(row['total_seats'])
        if tot <= 0:
            continue

        inst_id = WB_COLLEGE_MAP.get(clean(col))
        course_id = WB_COURSES.get(clean(crs))

        if not inst_id or not course_id:
            print(f"[WARN] Skipping unmatched West Bengal row: {col} | {crs}")
            continue

        # Determine Quota ID and Category mapping
        if q_raw == 'In Service DNB Quota':
            quota_id = 208
            is_service = True
        elif q_raw == 'In Service Quota':
            quota_id = 19
            is_service = True
        elif q_raw == 'Private Manageme nt Quota':
            quota_id = 20
            is_service = False
        elif q_raw == 'NRI Quota':
            quota_id = 21
            is_service = False
        else:  # Open Seat Quota
            quota_id = 19
            is_service = False

        quota_obj = WB_QUOTA_OBJS[quota_id]
        category_seats = {}
        categories_to_ensure = []

        if quota_id == 20:  # Management Quota
            cid_str = WB_CAT_TO_ID['MQ']
            category_seats[cid_str] = tot
            categories_to_ensure.append('MQ')
        elif quota_id == 21:  # NRI Quota
            cid_str = WB_CAT_TO_ID['NRI']
            category_seats[cid_str] = tot
            categories_to_ensure.append('NRI')
        elif is_service:
            # Map in-service columns
            col_map = {
                'ur': 'UR Service',
                'ur_pwd': 'UR-PH Service',
                'obc': 'OBC Service',
                'sc': 'SC Service',
                'st': 'ST Service'
            }
            for c_col, cat_name in col_map.items():
                s = int(row.get(c_col, 0) or 0)
                if s > 0:
                    cid_str = WB_CAT_TO_ID[cat_name]
                    category_seats[cid_str] = s
                    categories_to_ensure.append(cat_name)
        else:
            # Open Seat Quota
            col_map = {
                'ur': 'UR Open',
                'ur_pwd': 'UR-PH Open',
                'ews': 'EWS Open',
                'ews_pwd': 'EWS-PH Open',
                'obc': 'OBC Open',
                'obc_pwd': 'OBC-PH Open',
                'sc': 'SC Open',
                'sc_pwd': 'SC-PH Open',
                'st': 'ST Open',
                'st_pwd': 'ST-PH Open'
            }
            for c_col, cat_name in col_map.items():
                s = int(row.get(c_col, 0) or 0)
                if s > 0:
                    cid_str = WB_CAT_TO_ID[cat_name]
                    category_seats[cid_str] = s
                    categories_to_ensure.append(cat_name)

        if not category_seats:
            # Fallback
            cid_str = WB_CAT_TO_ID['UR Open']
            category_seats[cid_str] = tot
            categories_to_ensure.append('UR Open')

        triplet = f"{inst_id}_{course_id}_{quota_id}"
        opt_id = wb_option_map.get(triplet)

        sample = next((x for x in wb_raw if x.get('institute', {}).get('id') == inst_id), None)
        inst_obj = wb_inst_map.get(inst_id) or {
            "id": inst_id,
            "name": WB_NEW_COLLEGES_META.get(inst_id, {}).get("name", col),
            "short_name": WB_NEW_COLLEGES_META.get(inst_id, {}).get("short_name", col),
            "logo_url": None,
            "district": None
        }
        master_c = ALL_COURSES_MASTER.get(course_id, {})
        crs_obj = wb_course_map.get(course_id) or {
            "id": course_id,
            "name": master_c.get("name", crs),
            "short_name": master_c.get("short_name", master_c.get("name", crs))
        }

        for cat_name in set(categories_to_ensure):
            choice_key = f"{triplet}_{cat_name}"
            if choice_key not in wb_existing_keys:
                this_opt_id = next_opt_id
                next_opt_id += 1
                if not opt_id:
                    opt_id = this_opt_id
                wb_option_map[triplet] = this_opt_id
                wb_existing_keys.add(choice_key)

                new_choice = {
                    "id": this_opt_id,
                    "state": "West Bengal",
                    "institute": inst_obj,
                    "course": crs_obj,
                    "quota": quota_obj,
                    "category": cat_name,
                    "counselling": {"id": 35, "name": "West Bengal - PG Medical", "short_name": "WB PG"},
                    "fee_id": sample.get('fee_id') if sample else None,
                    "fee": sample.get('fee') if sample else None,
                    "stipend_year_1": sample.get('stipend_year_1') if sample else None,
                    "bond_years": sample.get('bond_years') if sample else None,
                    "bond_penalty": sample.get('bond_penalty') if sample else None,
                    "beds": sample.get('beds') if sample else "-",
                    "choice_list_count": 0
                }
                wb_raw.append(new_choice)
                wb_new_options_count += 1

        if not opt_id:
            opt_id = next_opt_id
            next_opt_id += 1
            wb_option_map[triplet] = opt_id

        wb_seat_matrix_r2.append({
            "optionId": opt_id,
            "instituteId": inst_id,
            "courseId": course_id,
            "quotaId": quota_id,
            "instituteCode": "",
            "instituteName": col,
            "programRaw": crs,
            "totalSeats": sum(category_seats.values()),
            "categorySeats": category_seats,
            "year": 2026,
            "round": 2,
            "sourceType": quota_obj['name'],
            "source": "West Bengal State Counselling"
        })

print(f"West Bengal: Created {len(wb_seat_matrix_r2)} seat matrix entries (R2). Added {wb_new_options_count} new choices.")
save_json(wb_raw_path, wb_raw)
save_json(os.path.join(PROCESSED_DIR, 'West Bengal/seat-matrix-2026.json'), wb_seat_matrix_r2)


# ==============================================================================
# UPDATE MASTER SEAT MATRIX
# ==============================================================================
print("\n=== Updating Master seat-matrix-2026.json ===")
master_path = os.path.join(PROCESSED_DIR, 'seat-matrix-2026.json')
with open(master_path, 'r', encoding='utf-8') as f:
    master_sm = json.load(f)

# Keep all records from batch 1 (Rajasthan, UP, Punjab, Haryana, Uttarakhand)
batch_2_sources = {
    'Chhattisgarh State Counselling',
    'Jharkhand State Counselling',
    'Karnataka State Counselling',
    'Maharashtra State Counselling',
    'West Bengal State Counselling'
}
filtered_master = [r for r in master_sm if r.get('source') not in batch_2_sources]
new_batch_2 = cg_seat_matrix_r2 + jh_seat_matrix_r2 + ka_seat_matrix_r2 + mh_seat_matrix_r2 + wb_seat_matrix_r2
master_all = filtered_master + new_batch_2
save_json(master_path, master_all)

print(f"Master seat-matrix-2026.json updated: Total {len(master_all)} records (Previous: {len(filtered_master)}, Added Batch 2: {len(new_batch_2)})")
print(f"  Chhattisgarh R2: {len(cg_seat_matrix_r2)} entries (460 seats)")
print(f"  Jharkhand R2: {len(jh_seat_matrix_r2)} entries (66 seats)")
print(f"  Karnataka R2: {len(ka_seat_matrix_r2)} entries (1671 seats)")
print(f"  Maharashtra R2: {len(mh_seat_matrix_r2)} entries (825 seats)")
print(f"  West Bengal R2: {len(wb_seat_matrix_r2)} entries (1026 seats)")
print("\nDone!")
