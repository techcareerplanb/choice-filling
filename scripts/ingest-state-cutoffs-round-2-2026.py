#!/usr/bin/env python3
"""
Ingest 2026 Round 2 cutoffs for 12 states from `data/raw/round_2_cutoffs/`
into their respective `data/raw/<State>.json` databases.
"""

import csv
import glob
import json
import os
import re
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
DATA_RAW = os.path.join(DATA_DIR, 'raw')
R2_DIR = os.path.join(DATA_RAW, 'round_2_cutoffs')
PROCESSED_DIR = os.path.join(DATA_DIR, 'processed')


def norm_ws(s):
    return re.sub(r'\s+', ' ', str(s or '')).strip()


def clean_key(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


with open(os.path.join(PROCESSED_DIR, 'courses.json'), 'r', encoding='utf-8') as f:
    ALL_COURSES = {c['id']: c for c in json.load(f)}

ALL_INSTS = {}
with open(os.path.join(PROCESSED_DIR, 'institutes.json'), 'r', encoding='utf-8') as f:
    for i in json.load(f):
        ALL_INSTS[i['id']] = i
for p in glob.glob(os.path.join(PROCESSED_DIR, '*', 'institutes.json')):
    with open(p, 'r', encoding='utf-8') as f:
        for i in json.load(f):
            if i['id'] not in ALL_INSTS:
                ALL_INSTS[i['id']] = i

# Add the 4 new institutes approved for R2
NEW_INSTS = {
    6796: {
        'id': 6796,
        'name': 'BGS Medical College and Hospital, Nagaruru, Bangalore',
        'short_name': 'BGS Med Coll, Nagaruru',
        'logo_url': None,
        'district': 'Bangalore'
    },
    6797: {
        'id': 6797,
        'name': 'PES University Institute of Medical Sciences and Research, Bangalore',
        'short_name': 'PES IMSR, Bangalore',
        'logo_url': None,
        'district': 'Bangalore'
    },
    6798: {
        'id': 6798,
        'name': 'S R Patil Medical College and Hospital, Bagalkot',
        'short_name': 'S R Patil Med Coll, Bagalkot',
        'logo_url': None,
        'district': 'Bagalkot'
    },
    6799: {
        'id': 6799,
        'name': 'Arundathi Institute of Medical Sciences, Dundigal',
        'short_name': 'Arundathi IMS, Dundigal',
        'logo_url': None,
        'district': 'Medchal'
    },
}
ALL_INSTS.update(NEW_INSTS)

# Compute global max option ID across All-India and all states
max_option_id = 0
for p in [os.path.join(DATA_DIR, 'All-India.json')] + glob.glob(os.path.join(DATA_RAW, '*.json')):
    with open(p, 'r', encoding='utf-8') as f:
        d = json.load(f)
    if isinstance(d, list) and d and isinstance(d[0], dict) and 'id' in d[0]:
        m = max(x['id'] for x in d)
        if m > max_option_id:
            max_option_id = m

print(f"Global max option ID before R2 ingestion: {max_option_id}")


def allocate_id():
    global max_option_id
    max_option_id += 1
    return max_option_id


def apply_cutoffs(state_label, state_json_name, csv_rows_grouped, quota_templates, default_state_name=None):
    """
    csv_rows_grouped: dict[(inst_id, course_id, q_id, cat, is_inservice)] -> list of (state_rank, ai_rank)
    rank_mode handled cleanly per tuple:
      - If state_rank exists, closing_rank = max(state_ranks), counselling_rank = max(state_ranks), ai_rank = max(ai_ranks) if ai_ranks else None
      - Else (only ai_rank exists, e.g. KA/HR/TS/WB), closing_rank = counselling_rank = ai_rank = max(ai_ranks)
    """
    json_path = os.path.join(DATA_RAW, f'{state_json_name}.json')
    with open(json_path, 'r', encoding='utf-8') as f:
        raw_data = json.load(f)

    counselling_obj = next((x['counselling'] for x in raw_data if x.get('counselling')), None)
    state_val = default_state_name or next((x.get('state') for x in raw_data if x.get('state')), state_json_name)

    lookup = {}
    inst_samples = {}
    inst_quota_samples = {}
    for item in raw_data:
        iid = item['institute']['id']
        cid = item['course']['id']
        qid = item['quota']['id']
        cat = item['category']
        lookup[(iid, cid, qid, cat)] = item
        if iid not in inst_samples:
            inst_samples[iid] = item
        if (iid, qid) not in inst_quota_samples:
            inst_quota_samples[(iid, qid)] = item
        if qid not in quota_templates:
            quota_templates[qid] = item['quota']

    matched = 0
    created = 0

    for (inst_id, course_id, q_id, cat, is_inservice), ranks in sorted(csv_rows_grouped.items()):
        s_ranks = [sr for sr, _ in ranks if sr is not None]
        a_ranks = [ar for _, ar in ranks if ar is not None]

        if s_ranks:
            closing_rank = max(s_ranks)
            counselling_rank = closing_rank
            ai_rank = max(a_ranks) if a_ranks else None
            allot_cnt = len(s_ranks)
        elif a_ranks:
            closing_rank = max(a_ranks)
            counselling_rank = closing_rank
            ai_rank = closing_rank
            allot_cnt = len(a_ranks)
        else:
            continue

        cr_2026_2 = {
            'value': f"{closing_rank}({allot_cnt})",
            'session': '2026',
            'round': '2',
            'closing_rank': closing_rank,
            'counselling_rank': counselling_rank,
            'ai_rank': ai_rank,
            'allotments_count': allot_cnt,
            'inservice_candidate': bool(is_inservice),
            'candidate_flag': 'inservice_candidate' if is_inservice else None
        }

        key = (inst_id, course_id, q_id, cat)
        if key in lookup:
            lookup[key]['cr_2026_2'] = cr_2026_2
            matched += 1
        else:
            sample = inst_quota_samples.get((inst_id, q_id)) or inst_samples.get(inst_id)
            inst_src = (sample['institute'] if sample else ALL_INSTS[inst_id])
            inst_obj = {
                'id': inst_src['id'],
                'name': inst_src['name'],
                'short_name': inst_src.get('short_name') or inst_src['name'][:35],
                'logo_url': inst_src.get('logo_url'),
                'district': inst_src.get('district')
            }
            c_src = ALL_COURSES[course_id]
            course_obj = {
                'id': c_src['id'],
                'name': c_src['name'],
                'short_name': c_src.get('short_name') or c_src['name'][:25]
            }
            quota_obj = quota_templates[q_id]

            new_opt = {
                'id': allocate_id(),
                'state': state_val,
                'institute': inst_obj,
                'course': course_obj,
                'quota': quota_obj,
                'category': cat,
                'counselling': counselling_obj,
                'cr_2026_2': cr_2026_2,
                'fee_id': sample.get('fee_id') if sample else None,
                'fee': sample.get('fee') if sample else None,
                'stipend_year_1': sample.get('stipend_year_1') if sample else None,
                'bond_years': sample.get('bond_years') if sample else None,
                'bond_penalty': sample.get('bond_penalty') if sample else None,
                'beds': sample.get('beds') if sample else None,
                'choice_list_count': 0
            }
            raw_data.append(new_opt)
            lookup[key] = new_opt
            created += 1

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(raw_data, f, ensure_ascii=False, indent=2)

    print(f"[{state_label}] Matched existing: {matched}, Created new: {created}, Total options: {len(raw_data)}")


def read_csv(filename):
    with open(os.path.join(R2_DIR, filename), 'r', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def parse_ranks(r):
    sr = int(r['state_closing_rank']) if r.get('state_closing_rank') and r['state_closing_rank'].strip() else None
    ar = int(r['ai_closing_rank']) if r.get('ai_closing_rank') and r['ai_closing_rank'].strip() else None
    return sr, ar


# ==============================================================================
# 1. BIHAR
# ==============================================================================
def process_bihar():
    DEG_COLLEGES = {
        'A.N.M.M.C. GAYA': 41,
        'B.M.I.M.S,PAWAPURI, NALANDA': 39,
        'D.M.C.LAHERIASARAI': 37,
        'G.M.C., BETTIAH': 1326,
        'I.G.I.M.S. PATNA': 40,
        'J.L.N.M.C. BHAGALPUR': 42,
        'N.M.C. PATNA': 35,
        'P.M.C.PATNA': 36,
        'S.K.M.C. MUZAFFARPUR': 38,
        # Private medical colleges
        'K.M.C. KATIHAR': 33,
        'MGMMC & LSK HOS, KISHANGANJ': 34,
        'N.M.C &.H, SASARAM': 43,
        'LORD BUDHA KOSHI MEDICAL COLLEGE & HOSPITAL, SAHARSA': 3429,
        'MADHUBANI MEDICAL COLLEGE , MADHUBANI': 5343,
        'NETAJI SUBHAS MEDICAL COLLEGE & HOSPITAL': 5342,
        'RDJM MEDICAL COLLEGE & HOSPITAL, MUZAFFARPUR': 6347,
        'SHREE NARAYAN MEDICAL INSTITUTE AND HOSPITAL SAHARSA': 6348,
    }
    PRIVATE_IDS = {33, 34, 43, 3429, 5342, 5343, 6347, 6348}
    DNB_COLLEGES = {
        'A.N.M.M.C. GAYA': 6148,
        'B.M.I.M.S,PAWAPURI, NALANDA': 6149,
        'BIMHAS KOILWAR BHOJPUR': 5165,
        'D.M.C.LAHERIASARAI': 1375,
        'G.M.C., BETTIAH': 6151,
        'GMC PURNEA': 6150,
        'GURU GOVIND SINGH SADAR HOSPITAL, PATNA': 6595,
        'I.G.I.M.S. PATNA': 808,
        'J.L.N.M.C. BHAGALPUR': 6153,
        'JKTMC MADHEPURA': 6152,
        'LNJP HOSPITAL PATNA': 5226,
        'S.K.M.C. MUZAFFARPUR': 1174,
        'SADAR HOSPITAL ARARIA': 6166,
        'SADAR HOSPITAL BANKA': 6160,
        'SADAR HOSPITAL CHAPRA,SARAN': 6164,
        'SADAR HOSPITAL GOPALGANJ': 5273,
        'SADAR HOSPITAL HAJIPUR VAISHALI': 6157,
        'SADAR HOSPITAL JEHANABAD': 6147,
        'SADAR HOSPITAL KHAGARIA': 6158,
        'SADAR HOSPITAL LAKHISARAI': 6159,
        'SADAR HOSPITAL MOTIHARI': 6309,
        'SADAR HOSPITAL MUZAFFARPUR': 6162,
        'SADAR HOSPITAL NALANDA BIHAR SHARIF': 5272,
        'SADAR HOSPITAL NAWADA': 6155,
        'SADAR HOSPITAL SAMASTIPUR': 5277,
        'SADAR HOSPITAL SASARAM': 5275,
        'SADAR HOSPITAL SITAMARHI': 5274,
        'SADAR HOSPITAL SIWAN': 6156,
        'SADAR HOSPITAL, BHAGALPUR': 6161,
    }
    COURSES = {
        'DEGREE - Anaesthesiology': 32,
        'DEGREE - Anatomy': 34,
        'DEGREE - Biochemistry': 37,
        'DEGREE - COMMUNITY MEDICINE': 63,
        'DEGREE - DERMATOLOGY': 42,
        'DEGREE - E.N.T.': 68,
        'DEGREE - EMERGENCY MEDICINE': 43,
        'DEGREE - F.M.T.': 45,
        'DEGREE - General Medicine': 46,
        'DEGREE - General Surgery': 69,
        'DEGREE - Microbiology': 51,
        'DEGREE - OBS & GYNAE': 70,
        'DEGREE - OPHTHALMOLOGY': 71,
        'DEGREE - Orthopaedics': 72,
        'DEGREE - PHY.MED.& REHAB.': 58,
        'DEGREE - Paediatrics': 53,
        'DEGREE - Pathology': 55,
        'DEGREE - Pharmacology': 57,
        'DEGREE - Physiology': 59,
        'DEGREE - Psychiatry': 60,
        'DEGREE - RADIATION ONCOLOGY': 61,
        'DEGREE - RESPIRATORY MEDICINE': 67,
        'DEGREE - Radiodiagnosis': 62,
        'DIPLOMA OPEN - D.A.': 1,
        'DIPLOMA OPEN - D.M.R.D.': 27,
        'DIPLOMA OPEN - DIP. P.M.R.': 22,
        'DIPLOMA OPEN - Diploma in Tuborculosis and Chest Disease': 30,
        'DNB DEGREE - Anaesthesiology': 77,
        'DNB DEGREE - DERMATOLOGY': 81,
        'DNB DEGREE - EMERGENCY MEDICINE': 82,
        'DNB DEGREE - General Medicine': 85,
        'DNB DEGREE - General Surgery': 86,
        'DNB DEGREE - OPHTHALMOLOGY': 93,
        'DNB DEGREE - Orthopaedics': 94,
        'DNB DEGREE - Paediatrics': 97,
        'DNB DEGREE - Psychiatry': 103,
        'DNB DIPLOMA - D.C.H.': 151,
        'DNB DIPLOMA - D.G.O.': 149,
        'DNB DIPLOMA - D.M.R.D.': 152,
    }
    QUOTAS = {}
    grouped = defaultdict(list)
    for r in read_csv('cutoffs_bihar_round_2_2026.csv'):
        spec = r['specialization'].strip()
        col = r['college'].strip()
        is_dnb = spec.startswith('DNB')
        inst_id = DNB_COLLEGES[col] if is_dnb else DEG_COLLEGES[col]
        course_id = COURSES[spec]
        cat_raw = r['category'].strip()
        q_raw = r['quota'].strip()

        if cat_raw in ('MM', 'SM'):
            q_id = 486
            cat = cat_raw
        elif cat_raw == 'RCG':
            q_id = 485 if is_dnb else 488
            cat = 'RCG'
        else:
            if is_dnb:
                q_id = 485
            elif inst_id in PRIVATE_IDS:
                q_id = 487
            else:
                q_id = 488
            suffix = '-FEM' if q_raw == 'FEMALE SEAT' else '-GEN'
            cat = f"{cat_raw}{suffix}"

        grouped[(inst_id, course_id, q_id, cat, False)].append(parse_ranks(r))

    apply_cutoffs('Bihar', 'bihar', grouped, QUOTAS, default_state_name='Bihar')


# ==============================================================================
# 2. CHHATTISGARH
# ==============================================================================
def process_chhattisgarh():
    COLLEGES = {
        clean_key('BHARAT RATNA LATE SHRI ATAL BIHARI VAJPAYEE MEMORIAL MEDICAL COLLEGE, RAJNANDGAON'): 1327,
        clean_key('CHHATTISGARH INSTITUTE OF MEDICAL SCIENCES, BILASPUR'): 47,
        clean_key('LATE BALIRAM KASHYAP SMRITI. MEDICAL COLLEGE, JAGDALPUR'): 49,
        clean_key('LATE SHRI LAKHIRAM AGRAWAL MEMORIAL MEDICAL COLLEGE, RAIGARH'): 50,
        clean_key('Late Bisahu Das Mahant Memorial Medical College, Korba'): 6112,
        clean_key('PT.JAWAHAR LAL NEHRU MEMORIAL MEDICAL COLLEGE, RAIPUR'): 46,
        clean_key('RAIPUR INSTITUTE OF MEDICAL SCIENCES,RAIPUR'): 1328,
        clean_key('RAJMATA SMT. DEVENDRA KUMARI SINGHDEO GOVERNMENT MEDICAL COLLEGE , AMBIKAPUR'): 3025,
        clean_key('SHRI SHANKARACHARYA INSTITUTE OF MEDICAL SCIENCE BHILAI'): 48,
        clean_key('Shri Balaji Institute Of Medical Science,Raipur'): 5341,
    }
    COURSES = {
        'M.D. (ANAESTHESIOLOGY)': 32,
        'M.D. (BIOCHEMISTRY)': 37,
        'M.D. (DERM.,VENE. and LEPROSY)/ (DERMATOLOGY)/(SKIN and VENEREAL DISEASES)/(VENEREOLO GY)': 42,
        'M.D. (FORENSIC MEDICINE)': 45,
        'M.D. (GENERAL MEDICINE)': 46,
        'M.D. (MICROBIOLOGY)': 51,
        'M.D. (Obst. and Gynae)/MS (Obstetrics and Gynaecology)': 70,
        'M.D. (PAEDIATRICS)': 53,
        'M.D. (PATHOLOGY)': 55,
        'M.D. (PHARMACOLOGY)': 57,
        'M.D. (PREVENTIVE and SOCIAL MEDICINE)/ COMMUNITY MEDICINE': 63,
        'M.D. (PSYCHIATRY)': 60,
        'M.D. (RADIO- DIAGNOSIS)': 62,
        'M.D. (Radiotherapy/ Radiation Oncology)': 61,
        'M.D. (Tuberculosis and Respiratory diseases)/Pulmonary Medicine /M.D. (Respiratory Medicine)': 67,
        'M.S. (E.N.T.)': 68,
        'M.S. (GENERAL SURGERY)': 69,
        'M.S. (OPHTHALMOLOGY)': 71,
        'M.S. (ORTHOPAEDICS)': 72,
        'MD (Emergency Medicine)': 43,
        'MD Palliative Medicine': 54,
    }
    CAT_MAP = {
        'UR-NC': 'UR',
        'OBC-NC': 'OBC',
        'SC-NC': 'SC',
        'ST-NC': 'ST',
        'EWS-NC': 'EWS',
        'UR-Female': 'UR-Female',
        'OBC-Female': 'OBC-Female',
        'SC-Female': 'SC-Female',
        'ST-Female': 'ST-Female',
    }
    QUOTAS = {}
    grouped = defaultdict(list)
    for r in read_csv('cutoffs_chhattisgarh_round_2_2026.csv'):
        inst_id = COLLEGES[clean_key(r['college'])]
        course_id = COURSES[norm_ws(r['specialization'])]
        q_raw = r['quota'].strip()
        if q_raw == 'State Institutional Quota':
            q_id = 492
            is_inservice = True
        elif q_raw == 'NRI Open Quota':
            q_id = 496
            is_inservice = False
        else:  # State Open Quota
            q_id = 493
            is_inservice = False
        cat = CAT_MAP[r['category'].strip()]
        grouped[(inst_id, course_id, q_id, cat, is_inservice)].append(parse_ranks(r))

    apply_cutoffs('Chhattisgarh', 'Chattisgharh', grouped, QUOTAS, default_state_name='Chhattisgarh')


# ==============================================================================
# 3. HARYANA
# ==============================================================================
def process_haryana():
    COLLEGES = {
        'AL-FALAH UNIVERSITY FARIDABAD': 3420,
        'Adesh Medical College, Kurukshetra': 1331,
        'Bhagat Phool Singh GMC': 93,
        'Civil Hospital Faridabad Haryana': 589,
        'Civil Hospital, Palwal, Haryana': 3061,
        'Civil Hospital, Rohtak, Haryana': 590,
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
        'World College of Med Sci.& Res, Jhajjar': 3436,
    }
    PRIVATE_IDS = {3420, 1331, 6352, 92, 1332, 91, 3436}
    DNB_HOSPITALS = {589, 3061, 590, 610, 715, 1392}
    COURSES = {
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
        'Post MBBS DNB - Ophthalmology': 93,
        'Post MBBS Diploma - Family Medicine': 148,
        'Post MBBS Diploma - Obstetrics and Gynaecology': 149,
        'Post MBBS Diploma - Ophthalmology': 150,
        'Post MBBS Diploma - Otorhinolaryngology': 147,
        'Post MBBS Diploma - Paediatrics': 151,
        'Post MBBS Diploma - Tuberculosis & Chest Disease': 153,
    }
    CAT_MAP = {
        'BCA': 'BCA',
        'BCA ESM FF': 'BCA ESM FF',
        'BCA IP': 'IP-BCA',
        'BCA IS': 'BCA Service',
        'BCB': 'BCB',
        'BCB IP': 'IP-BCB',
        'BCB IS': 'BCB Service',
        'EWS': 'EWS',
        'Mgmt': 'MNG',
        'Minority': 'MINORITY',
        'SC': 'SC',
        'SC IP': 'IP-SC',
        'SC IP IS': 'IP-SC Service',
        'SCD': 'SCD',
        'SCD IP': 'IP-SCD',
        'UR': 'UR',
        'UR ESM FF': 'UR ESM FF',
        'UR IP': 'IP-UR',
        'UR IP IS': 'IP-UR Service',
        'UR IS': 'UR Service',
    }
    QUOTAS = {}
    grouped = defaultdict(list)
    for r in read_csv('cutoffs_haryana_round_2_2026.csv'):
        inst_id = COLLEGES[r['college'].strip()]
        course_id = COURSES[r['specialization'].strip()]
        q_raw = r['quota'].strip()
        c_raw = norm_ws(r['category'])

        if inst_id in DNB_HOSPITALS:
            q_id = 171
            cat = CAT_MAP[c_raw]
            is_inservice = True
        elif q_raw == 'Management Quota':
            q_id = 55
            cat = 'MNG'
            is_inservice = False
        elif q_raw == 'Minority Quota':
            q_id = 341
            cat = 'MINORITY'
            is_inservice = False
        elif q_raw == 'NRI Quota':
            q_id = 173
            cat = 'NRI'
            is_inservice = False
        else:  # State Quota
            cat = CAT_MAP[c_raw]
            is_ip = cat.startswith('IP-')
            is_inservice = 'Service' in cat
            if inst_id in PRIVATE_IDS:
                q_id = 172 if is_ip else 54
            else:
                q_id = 52 if is_ip else 53

        grouped[(inst_id, course_id, q_id, cat, is_inservice)].append(parse_ranks(r))

    apply_cutoffs('Haryana', 'harayana', grouped, QUOTAS, default_state_name='Haryana')


# ==============================================================================
# 4. HIMACHAL PRADESH
# ==============================================================================
def process_hp():
    MD_COLLEGES = {
        'Dr RadhaKrishanan Govt Medical College Hamirpur': 6119,
        'Dr Rajendra Prasad Govt Medical College Tanda Kangra': 96,
        'Dr Yashwant Parmar Govt Medical College Nahan Sirmour': 3422,
        'Indira Gandhi Medical College Shimla': 95,
        'Maharishi Markandeshwar Medical College kumarhatti District Solan': 97,
        'Pt Jawahar Lal Nehru Govt Medical College and Hospital Chamba': 6120,
        'Shri Lal Bahadur Shastri Govt Medical College and Hospital Nerchowk Mandi': 1333,
    }
    DNB_COLLEGES = {
        'Dr RadhaKrishanan Govt Medical College Hamirpur': 656,
        'Dr Yashwant Parmar Govt Medical College Nahan Sirmour': 5198,
        'Shri Lal Bahadur Shastri Govt Medical College and Hospital Nerchowk Mandi': 1146,
    }
    COURSES = {
        'DNB Anaesthesiology': 77,
        'DNB General Medicine': 85,
        'DNB General Surgery': 86,
        'DNB Obstetrics and Gynaecology': 92,
        'DNB Paediatrics': 97,
        'MD Anaesthesiology': 32,
        'MD Community Medicine': 63,
        'MD Dermatology, Venereology & Leprosy': 42,
        'MD Forensic Medicine': 45,
        'MD General Medicine': 46,
        'MD Hematology & Blood': 49,
        'MD Microbiology': 51,
        'MD Paediatrics': 53,
        'MD Pathology': 55,
        'MD Pharmacology': 57,
        'MD Physiology': 59,
        'MD Psychiatry': 60,
        'MD Pulmonary Medicine': 67,
        'MD Radiation Oncology / Radiotherapy': 61,
        'MD Radio Diagnosis': 62,
        'MD Radiotherapy': 61,
        'MS General Surgery': 69,
        'MS Obstetrics and Gynaecology': 70,
        'MS Ophthalmology': 71,
        'MS Orthopaedics': 72,
        'MS Otorhinolaryngology': 68,
    }
    QUOTAS = {}
    grouped = defaultdict(list)
    for r in read_csv('cutoffs_hp_round_2_2026.csv'):
        spec = r['specialization'].strip()
        col = r['college'].strip()
        is_dnb = spec.startswith('DNB')
        inst_id = DNB_COLLEGES[col] if is_dnb else MD_COLLEGES[col]
        course_id = COURSES[spec]
        q_raw = r['quota'].strip()
        c_raw = r['category'].strip()

        base_cat = {'Economically Weaker Sections': 'EWS', 'General': 'GEN', 'SC': 'SC', 'ST': 'ST'}[c_raw]
        if q_raw == 'Management Quota':
            q_id = 57
            cat = base_cat
            is_inservice = False
        elif q_raw == 'HP Quota In-Service':
            is_inservice = True
            cat = f"{base_cat}-GDO"
            q_id = 238 if is_dnb else 8056
        else:  # HP Quota - Direct
            is_inservice = False
            cat = base_cat
            q_id = 207 if inst_id == 97 else 56

        grouped[(inst_id, course_id, q_id, cat, is_inservice)].append(parse_ranks(r))

    apply_cutoffs('Himachal Pradesh', 'Himachal Pradesh', grouped, QUOTAS, default_state_name='Himachal Pradesh')


# ==============================================================================
# 5. JHARKHAND
# ==============================================================================
def process_jharkhand():
    COLLEGES = {
        'Mahatma Gandhi Memorial Medical College, Jamshedpur': 102,
        'Rajendra Institute of Medical Sciences, Ranchi': 103,
        'SNMMCH, Dhanbad': 5328,
    }
    COURSES = {
        'M.D. (Anesthesiology)': 32,
        'M.D. (Community Medicine)': 63,
        'M.D. (Derm., Ven. & Leprosy)': 42,
        'M.D. (Forensic Medicine)': 45,
        'M.D. (General Medicine)': 46,
        'M.D. (Microbiology)': 51,
        'M.D. (Obs. & Gynae.)': 70,
        'M.D. (Paediatrics)': 53,
        'M.D. (Pathology)': 55,
        'M.D. (Pharmacology)': 57,
        'M.D./ M.S. (Obs. & Gynae.)': 70,
        'M.S. (ENT)': 68,
        'M.S. (General Surgery)': 69,
        'M.S. (Ophthalmology) EYE': 71,
        'M.S. (Orthopedics)': 72,
        'M.S. (Otorhinolaryngology) E NT': 68,
    }
    QUOTAS = {}
    grouped = defaultdict(list)
    for r in read_csv('cutoffs_jharkhand_round_2_2026.csv'):
        inst_id = COLLEGES[r['college'].strip()]
        course_id = COURSES[r['specialization'].strip()]
        cat = r['category'].strip()
        grouped[(inst_id, course_id, 63, cat, False)].append(parse_ranks(r))

    apply_cutoffs('Jharkhand', 'jharkhand', grouped, QUOTAS, default_state_name='Jharkhand')


# ==============================================================================
# 6. KARNATAKA
# ==============================================================================
def process_karnataka():
    COLLEGES = {
        'A J Institute of Medical Sciences & Research Centre, Mangalore': 137,
        'Adichunchanagiri Institute of Medical Sciences, Bellur': 128,
        'Akash Institute of Medical Sciences & Research Centre, Devanhalli, Bangalore, Karnataka': 173,
        'Al-Ameen Medical College, Bijapur': 129,
        'BGS Global Institute of Medical Sciences, Bangalore': 183,
        'BGS Medical College and Hospital, Nagaruru, Bangalore': 6796,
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
        'PES University Institute Of Medical Sciences and Research, Bangalore': 6797,
        'Raichur Institute of Medical Sciences, Raichur': 130,
        'S R Patil Medical College and Hospital District Bagalkot': 6798,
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
    COURSES = {
        'Diploma in Clinical Pathology': 4,
        'Diploma in Public Health': 24,
        'Diploma in TB and Chest Diseases': 30,
        'M.D Emergency Medicine': 43,
        'M.D Geritrics': 47,
        'M.D Hospital Administration': 48,
        'M.D Immuno Haemotology': 49,
        'M.D. Anaesthesia': 32,
        'M.D. Anatomy': 34,
        'M.D. Biochemistry': 37,
        'M.D. Community Medicine': 63,
        'M.D. Dermatology': 42,
        'M.D. Family Medicine': 44,
        'M.D. Forensic Medicine': 45,
        'M.D. General Medicine': 46,
        'M.D. Laboratory Medicine': 50,
        'M.D. Microbiology': 51,
        'M.D. Nuclear Medicine': 52,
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
        'M.S. Orthopedics': 72,
        'Palliative Medicine': 54,
    }
    QUOTAS = {}
    grouped = defaultdict(list)
    for r in read_csv('cutoffs_karnataka_round_2_2026.csv'):
        inst_id = COLLEGES[r['college'].strip()]
        course_id = COURSES[r['specialization'].strip()]
        cat = r['category'].strip()
        q_raw = r['quota'].strip()

        if cat == 'MC': cat = 'MC1'
        elif cat == 'MM': cat = 'MM1'
        elif cat == 'MMH': cat = 'MMH1'

        if q_raw == 'Management Quota':
            q_id = 32 if cat == 'MNG' else 33
        elif q_raw == 'Private Quota':
            if cat == 'OPN': q_id = 29
            elif cat in ('GMP', 'GMPH'): q_id = 31
            elif cat in ('PGM', 'PGMH'): q_id = 188
            else: q_id = 30
        else:  # Government Quota
            q_id = 189 if cat in ('RC1', 'RC2', 'RC3') else 28

        grouped[(inst_id, course_id, q_id, cat, False)].append(parse_ranks(r))

    apply_cutoffs('Karnataka', 'Karnataka', grouped, QUOTAS, default_state_name='Karnataka')


# ==============================================================================
# 7. MAHARASHTRA
# ==============================================================================
def process_maharashtra():
    COLLEGES = {
        'ACPM DHULE': 234, 'AIIPMR MUMBAI': 253, 'ASHWINI ME SOLAPUR': 245, 'B Hire DHULE': 238, 'BARC MUMBAI': 224,
        'BHMS MUMBAI': 217, 'BJMC PUNE': 200, 'BK WALAWAL RATNAGIRI': 241, 'CGMC CHANDRAPUR': 3151, 'DNY TASGAO KARJAT': 6360,
        'DR R GODE AMARAVATI': 6417, 'GGMC GONDIA': 3023, 'GMC AKOLA': 237, 'GMC BARAMATI': 3423, 'GMC JALGAON': 3022,
        'GMC KOLHAPUR': 1363, 'GMC LATUR': 229, 'GMC MIRAJ': 199, 'GMC MUMBAI': 206, 'GMC NAGPUR': 207,
        'GMC NANDED': 204, 'GMC NANDURBAR': 6131, 'GMC SAMBHAJINA': 220, 'GSMC MUMBAI': 205, 'HBT & COOP JUHU, MUMB': 243,
        'IGMC NAGPUR': 225, 'IIMSR JALNA': 239, 'KJMC MUMBAI': 235, 'LTMC MUMBAI': 210, 'MGIMS SEVAGRAM,W': 208,
        'MIMER TALEGAON P': 250, 'MIMSR LATUR': 231, 'MPGIMER NASHIK': 3020, 'NKP Salve NAGPUR': 219, 'PCMC PGM I PIMPARI, P': 242,
        'PDMC AMRAVATI': 252, 'PGIMS NEW MUMBAI': 5352, 'PIMS ISLAMPUR,S': 5350, 'Rajeev Gan THANE': 246, 'SANCHETI PUNE': 233,
        'SANJEEVAN MIRAJ': 227, 'SKN PUNE': 232, 'SMBT NANDIHILLS': 244, 'SRTR AMBAJOGAI': 222, 'SWASTHIYOG MIRAJ': 216,
        'TATA MUMBAI': 230, 'TERNA NEW MUMBAI': 249, 'TNMC MUMBAI': 212, 'UPMC JALGAON': 240, 'VEDANTA MC PALGHAR': 3034,
        'VMMC SOLAPUR': 209, 'VNMC YEOTMAL': 198, 'VPS NASIK': 248, 'VVPF AHMEDNAGAR': 228
    }
    COURSES = {
        'ANAESTHESIA': 32, 'ANATOMY': 34, 'BIOCHEMISTRY': 37, 'CHEST & TB': 67, 'D.A.': 1,
        'D.C.H.': 3, 'D.G.O.': 18, 'D.M.R.D.': 27, 'D.O.R.L.': 21, 'D.P.M.': 23,
        'E.N.T.': 68, 'EMERGENCY & CRITICAL': 43, 'FORENSIC MEDICINE': 45, 'GERIATRIC': 47, 'IMMUNOLOGY HAEMATOLO': 49,
        'MEDICINE': 46, 'MICROBIOLOGY': 51, 'NUCLEAR MEDICINE': 52, 'OBGY': 70, 'OPTHALMOLOGY': 71,
        'ORTHOPEDICS': 72, 'P.S.M.': 63, 'PAEDIATRIC': 53, 'PALLIATIVE MEDICINE': 54, 'PATHOLOGY': 55,
        'PHARMACOLOGY': 57, 'PHYSICAL MEDICINE &': 58, 'PHYSIOLOGY': 59, 'PSYCHIATRY': 60, 'RADIOLOGY': 62,
        'RADIOTHERAPY': 61, 'SKIN & VD': 42, 'SURGERY': 69
    }
    CAT_MAP = {
        'OPEN': 'OPEN', 'OBC': 'OBC', 'SC': 'SC', 'ST': 'ST', 'SEBC': 'SEBC', 'EWS': 'EWS',
        'VJA': 'VJ', 'NTB': 'NT1', 'NTC': 'NT2', 'NTD': 'NT3',
        'PH OPEN PH': 'OPEN-PH', 'PH OBC PH-OBC': 'OBC-PH', 'PH SC PH-SC': 'SC-PH', 'PH EWS PH-EWS': 'EWS-PH',
        'ORPHAN Orphan': 'OPEN-Orphan', 'ORPHAN-C O OrphanC-OBC': 'OBC-Orphan',
        'EMOBC': 'EMOBC', 'EMSEBC': 'EMSEBC', 'EMSC': 'EMSC', 'EMVJA': 'EMVJA', 'EMNTC': 'EMNTC'
    }
    QUOTAS = {}
    grouped = defaultdict(list)
    for r in read_csv('cutoffs_maharashtra_round_2_2026.csv'):
        inst_id = COLLEGES[r['college'].strip()]
        course_id = COURSES[r['specialization'].strip()]
        q_raw = r['quota'].strip()
        c_raw = r['category'].strip()
        if q_raw == 'Institutional Quota':
            q_id = 69
            cat = 'MGT'  # Per user decision: match Round 1 cutoff ingestion
        elif q_raw == 'NRI Quota':
            q_id = 70
            cat = 'NRI'
        else:
            if c_raw == 'MINORITY (Minority)':
                q_id = 68
                cat = 'Minority'
            else:
                q_id = 67
                cat = CAT_MAP.get(c_raw, c_raw)
        grouped[(inst_id, course_id, q_id, cat, False)].append(parse_ranks(r))

    apply_cutoffs('Maharashtra', 'Maharashtra', grouped, QUOTAS, default_state_name='Maharashtra')


# ==============================================================================
# 8. PUNJAB
# ==============================================================================
def process_punjab():
    COLLEGES = {
        clean_key('Adesh Institute of Medical Sciences & Research, Bathinda'): 280,
        clean_key('CIVIL HOSPITAL GURDASPUR NEAR BY PASS JEEVANWAL BABRI, GURDASPUR PUNJAB-143521'): 3506,
        clean_key('CIVIL HOSPITAL, WATER WORKS ROAD, MANSA, PUNJAB'): 6236,
        clean_key('Christian Medical College, Ludhiana'): 277,
        clean_key('DISTRICT HOSPITAL FARIDKOT, CIVIL HOSPITAL FARIDKOT, PUNJAB-151203'): 3109,
        clean_key('DISTRICT HOSPITAL NAWANSHAHAR VPO BARNALA KALAN, CHANDIGARH ROAD, SBS NAGAR, PUNJAB'): 3515,
        clean_key('DISTRICT HOSPITAL, PHASE- 6, SAS NAGAR, MOHALI, PUNJAB'): 3514,
        clean_key('Dayanand Medical College and Hospital Ludhiana'): 275,
        clean_key('Dr.B.R Ambedkar State Institute of Medical Sciences S.A.S Nagar,Mohali'): 3517,
        clean_key('Gian Sagar Medical College & Hospital, Banur'): 281,
        clean_key('Government Medical College, Amritsar'): 273,
        clean_key('Government Medical College, Patiala'): 278,
        clean_key('Guru Gobind Singh Medical College Faridkot'): 276,
        clean_key('Homi Bhabha Cancer Hospital,Sangrur'): 1941,
        clean_key('JBMM DISTRICT HOSPITAL RAM BAGH PHATAK, NANDARI CINEMA CHOWK, AMRITSAR'): 836,
        clean_key('LORD MAHAVIR CIVIL HOSPITAL, OLD JAIL ROAD, LUDHIANA'): 902,
        clean_key('MATA KAUSHALYA GOVT. HOSPITAL, NEAR COURT COMPLEX LAHORI GATE, PATIALA'): 938,
        clean_key('Netaji Subhas National Institute of Sports, Patiala'): 279,
        clean_key('SBLS CIVIL HOSPITAL, JAIL ROAD, NEAR JYOTI CHOWK, JALANDHAR'): 1120,
        clean_key('SHAHEED BHAI MANI SINGH DISTRICT HOSPITAL, OPP. POLICE LINE, MANSA ROAD, BATHINDA'): 1125,
        clean_key('Sri Guru Ram Das Institute of Medical Sciences and Research Amritsar'): 274,
    }
    DNB_HOSPITALS = {3506, 6236, 3109, 3515, 3514, 836, 902, 938, 1120, 1125}
    COURSES = {
        'MD/MS Anaesthesia': 32,
        'MD/MS Biochemistry': 37,
        'MD/MS DA': 1,
        'MD/MS DCH': 3,
        'MD/MS Dermatology Venerology & Leprosy': 42,
        'MD/MS ENT': 68,
        'MD/MS Emergency Medicine': 43,
        'MD/MS Family Medicine': 44,
        'MD/MS Forensic Medicine': 45,
        'MD/MS General Medicine': 46,
        'MD/MS General Surgery': 69,
        'MD/MS Immuno Haematology & Blood Transfusion': 49,
        'MD/MS Microbiology': 51,
        'MD/MS Obst. & Gynae': 70,
        'MD/MS Opthalmology': 71,
        'MD/MS Orthopaedics': 72,
        'MD/MS Otorhinolaryngology (ENT)': 68,
        'MD/MS Paediatrics': 53,
        'MD/MS Pathology': 55,
        'MD/MS Pharmacology': 57,
        'MD/MS Physiology': 59,
        'MD/MS PostGraduation Diploma in Sports Medicine': 28,
        'MD/MS Psychiatry': 60,
        'MD/MS Radiation Oncology': 61,
        'MD/MS Radio-diagnosis': 62,
        'MD/MS Radiotherapy': 61,
        'MD/MS Tuberculosis & Respiratory Medicine': 67,
        'Post MBBS DNB Family Medicine': 83,
        'Post MBBS DNB GeneralMedicine': 85,
        'Post MBBS DNB GeneralSurgery': 86,
        'Post MBBS DNB Opthalmology': 93,
        'Post MBBS DNB Orthopaedics': 94,
        'Post MBBS DNB Paediatrics': 97,
        'Post MBBS DNB RespiratoryMedicine': 106,
        'Post MBBS Diploma Anaesthesiology': 146,
        'Post MBBS Diploma Obst. &Gynae': 149,
        'Post MBBS Diploma Paediatrics': 151,
        'Post MBBS Diploma Tuberculosis and chest Disease': 153,
    }
    QUOTAS = {}
    grouped = defaultdict(list)
    skipped_ultra = 0
    for r in read_csv('cutoffs_punjab_round_2_2026.csv'):
        spec = r['specialization'].strip()
        if 'Ultrasonograph' in spec:
            skipped_ultra += 1
            continue
        inst_id = COLLEGES[clean_key(r['college'])]
        course_id = COURSES[spec]
        q_raw = r['quota'].strip()
        c_raw = r['category'].strip()

        is_inservice = False
        if inst_id in DNB_HOSPITALS:
            q_id = 177
            is_inservice = True
            cat = {'General Category': 'GEN', 'Backward Classes': 'BC', 'Scheduled Caste': 'SC'}[c_raw]
        elif q_raw == 'Minority Quota':
            q_id = 555
            cat = 'GEN'
        elif q_raw in ('Sikh Minority Management Seats', 'Sikh Minority Seats'):
            q_id = 556
            cat = 'GEN'
        elif q_raw == 'NRI Quota' or (q_raw == 'Management Quota' and c_raw == 'NRI'):
            q_id = 557
            cat = 'NRI-I'
        elif q_raw == 'Open Merit (All India Basis)' or (q_raw == 'Management Quota' and c_raw != 'NRI'):
            q_id = 559
            cat = {'General Category': 'GEN', 'Backward Classes': 'BC', 'Scheduled Caste': 'SC'}[c_raw]
        elif c_raw in ('IP', 'EWS (IP)'):
            cat = 'EWS-IP' if c_raw == 'EWS (IP)' else 'GEN-IP'
            if inst_id == 280:
                q_id = 552
            elif inst_id == 274:
                q_id = 554
            else:
                q_id = 553
        else:  # Domicile / Govt / General Merit / A / State Quota (50%)
            q_id = 551
            cat = {'General Category': 'GEN', 'Backward Classes': 'BC', 'Scheduled Caste': 'SC'}[c_raw]

        grouped[(inst_id, course_id, q_id, cat, is_inservice)].append(parse_ranks(r))

    print(f"[Punjab] Excluded {skipped_ultra} Ultrasonography training rows as confirmed.")
    apply_cutoffs('Punjab', 'Punjab', grouped, QUOTAS, default_state_name='Punjab')


# ==============================================================================
# 9. RAJASTHAN
# ==============================================================================
def process_rajasthan():
    def rj_clean(s):
        return s.lower().replace('.', '').replace(',', '').replace('&', 'and').replace(' ', '').replace('government', 'govt').strip()

    COLLEGES = {
        rj_clean('American International Institute of Medical Sciences, Bedwas'): 1345,
        rj_clean('Ananta Institute of Medical Sciences & Research Centre, Rajsamand'): 1346,
        rj_clean('DH Pratapgarh'): 630,
        rj_clean('District Hospital Dholpur'): 622,
        rj_clean('Dr S S Tantia Medical College Hospital & Research Centre, Sri Ganganagar'): 5749,
        rj_clean('Dr SN Medical College, Jodhpur'): 287,
        rj_clean('Employees State Insurance Corporation Medical College, Alwar'): 6136,
        rj_clean('GH Barmer'): 754,
        rj_clean('GH Sawai Madhopur'): 742,
        rj_clean('GH Sirohi'): 629,
        rj_clean('GMC & Assoc. Hosp. Dungarpur'): 761,
        rj_clean('GMC Bharatpur'): 3424,
        rj_clean('Geetanjali Medical College & Hospital, Udaipur'): 294,
        rj_clean('Government Medical College, Alwar'): 6734,
        rj_clean('Government Medical College, Bharatpur'): 3424,
        rj_clean('Government Medical College, Bhilwara'): 3445,
        rj_clean('Government Medical College, Churu'): 3425,
        rj_clean('Government Medical College, Dungarpur'): 3426,
        rj_clean('Government Medical College, Kota'): 285,
        rj_clean('Government Medical College, Pali'): 3428,
        rj_clean('Government Medical College, Sikar'): 6733,
        rj_clean('Govt Amrit Kaur Hosp Beawar Dist Ajmer'): 769,
        rj_clean('Govt BDK Hosp Jhunjhunu'): 770,
        rj_clean('Govt DH Bundi'): 730,
        rj_clean('Govt DH Kekri'): 1437,
        rj_clean('Govt Dist Saadat Hosp. Tonk'): 1438,
        rj_clean('Govt Dist civil Hospital Sri Ganganagar'): 772,
        rj_clean('Govt Mahatma Gandhi DH Banswara'): 773,
        rj_clean('Govt. DB General DH Churu'): 771,
        rj_clean('Govt. RDBP Jaipuria Hospital, Jaipur'): 777,
        rj_clean('JIET Medical College and Hospital, Jodhpur'): 6735,
        rj_clean('JLN Govt Dist. Hosp. Nagaur'): 838,
        rj_clean('Jaipur National University Institute of Medical Sciences and Research Centre, Jaipur'): 292,
        rj_clean('Jawaharlal Nehru Medical College, Ajmer'): 288,
        rj_clean('Jhalawar Medical College, Jhalawar'): 286,
        rj_clean('MGH Govt DH Hanumangarh Town'): 964,
        rj_clean('Mahatma Gandhi Hospital, Bhilwara'): 922,
        rj_clean('Mahatma Gandhi Medical College and Hospital, Sitapura, Jaipur'): 289,
        rj_clean('National Institute of Medical Sciences & Research (NIMS), Jaipur'): 295,
        rj_clean('Pacific Institute of Medical Sciences, Umarda, Udaipur'): 290,
        rj_clean('Pacific Medical College & Hospital, Bhilo Ka Bedla, Udaipur'): 291,
        rj_clean('R N T Medical College, Udaipur'): 282,
        rj_clean('RK Govt District Hospital Rajsamand'): 1049,
        rj_clean('RUHS College of Medical Sciences, Jaipur'): 293,
        rj_clean('Rajiv Gandhi Govt. GH Alwar'): 1065,
        rj_clean('SK Hospital Sikar'): 1087,
        rj_clean('SMS Medical College, Jaipur'): 284,
        rj_clean('SSG Govt DH Chittorgarh'): 1186,
        rj_clean('Sardar Patel Medical College, Bikaner'): 283,
        rj_clean('Vyas Medical College, Jodhpur'): 6736,
    }
    COURSES = {
        'MD (Anaesthesiology)': 32, 'MD (Anatomy)': 34, 'MD (Biochemistry)': 37, 'MD (Emergency Medicine)': 43,
        'MD (Family Medicine)': 44, 'MD (Forensic Medicine)': 45, 'MD (General Medicine)': 46,
        'MD (Geriatrics/Geriatric Medicine)': 47, 'MD (Hospital Administration)': 48,
        'MD (Immunohaematology & Blood Transfusion/ Transfusion Medicine)': 49, 'MD (Microbiology)': 51,
        'MD (Nuclear Medicine)': 52, 'MD (Paediatrics)': 53, 'MD (Palliative Medicine)': 54,
        'MD (Pathology)': 55, 'MD (Pharmacology)': 57, 'MD (Physical Med. & Rehabilitation)': 58,
        'MD (Physiology)': 59, 'MD (Preventive & Social Medicine (PSM)/ Community Medicine)': 63,
        'MD (Psychiatry)': 60, 'MD (Radio-Diagnosis/ Radiology)': 62, 'MD (Radiotherapy/ Radiation Oncology)': 61,
        'MD (Respiratory Medicine/T.B. & Chest/Tuberculosis & Respiratory Diseases)': 67,
        'MD (Skin & V.D / Dermatology Ven. & Leprosy)': 42, 'MD (Tropical Medicine)': 66, 'MS (Anatomy)': 34,
        'MS (E.N.T./ Otorhinolaryngology)': 68, 'MS (General Surgery)': 69, 'MS (Obstetrics & Gynaecology)': 70,
        'MS (Ophthalmology)': 71, 'MS (Orthopaedics)': 72, 'Post MBBS DNB (Emergency Medicine)': 82,
        'Post MBBS Diploma (Anaesthesia)': 146, 'Post MBBS Diploma (ENT)': 147, 'Post MBBS Diploma (Family Medicine)': 148,
        'Post MBBS Diploma (Obs & Gyne)': 149, 'Post MBBS Diploma (Ophthalmology)': 150,
        'Post MBBS Diploma (Paediatrics)': 151, 'Post MBBS Diploma (TB & Chest)': 153
    }
    PRIVATE_INSTS = {1345, 1346, 289, 290, 291, 292, 294, 295, 5749, 6735, 6736}
    HOSPITALS = {622, 626, 629, 630, 710, 730, 742, 754, 761, 764, 769, 770, 771, 772, 773, 777, 838, 922, 964, 1049, 1065, 1087, 1122, 1147, 1186, 1436, 1437, 1438}
    CAT_MAP = {
        'General': 'GEN', 'General - PwBD': 'GEN-PwD', 'EWS': 'EWS', 'EWS - PwBD': 'EWS-PwD',
        'OBC NCL': 'OBC', 'OBC NCL - PwBD': 'OBC-PwD', 'MBC NCL': 'MBC', 'MBC NCL - PwBD': 'MBC-PwD',
        'SC': 'SC', 'SC - PwBD': 'SC-PwD', 'ST': 'ST', 'ST - STA': 'ST-STA'
    }
    QUOTAS = {}
    grouped = defaultdict(list)
    for r in read_csv('cutoffs_rajasthan_round_2_2026.csv'):
        inst_id = COLLEGES[rj_clean(r['college'])]
        course_id = COURSES[r['specialization'].strip()]
        q_raw = r['quota'].strip()
        c_raw = r['category'].strip()
        is_inservice = '(In-Service)' in c_raw
        clean_cat = c_raw.replace('(In-Service)', '').strip()
        cat = CAT_MAP.get(clean_cat, clean_cat)

        if inst_id in HOSPITALS:
            q_id = 178
        elif inst_id in PRIVATE_INSTS:
            if q_raw == 'AI':
                q_id = 8107 if is_inservice else 107
            elif q_raw == 'Management':
                q_id = 8109 if is_inservice else 109
            else:
                q_id = 8108 if is_inservice else 108
        else:
            if q_raw == 'Management':
                q_id = 8506 if is_inservice else 506
            else:
                q_id = 8106 if is_inservice else 106

        grouped[(inst_id, course_id, q_id, cat, is_inservice)].append(parse_ranks(r))

    apply_cutoffs('Rajasthan', 'Rajasthan', grouped, QUOTAS, default_state_name='Rajasthan')


# ==============================================================================
# 10. TELANGANA (MANAGEMENT QUOTA)
# ==============================================================================
def process_telangana():
    COLLEGES = {
        'AIMD(076) - ARUNDATHI INSTITUTE OF MEDICAL SCIENCES, DUNDIGAL': 6799,
        'APLO(063) - APOLLO MEDICAL COLLEGE, HYDERABAD': 351,
        'AYAN(072) - AYAAN INSTITUTE OF MEDICAL SCIENCES': 6367,
        'BASK(057) - BHASKAR MEDICAL COLLEGE, MOINABAD': 358,
        'CARK(052) - CHALMEDA ANAND RAO INSTITUTE OF MEDICAL SCIENCES, KARIMNAGAR': 341,
        'CMRM(074) - CMR INSTITUTE OF MEDICAL SCIENCES, KANDALKOYA, MEDCHAL': 6365,
        'DCMS(061) - DECCAN COLLEGE OF MEDICAL SCIENCES': 346,
        'DPMR(069) - DR PATNAM MAHENDER REDDY INST OF MED SCI, CHEVELLA': 3377,
        'KMHD(059) - KAMINENI ACADEMY OF MEDICAL SCI AND RESEARCH, HYD': 350,
        'KMNI(056) - KAMINENI INSTITUTE OF MEDICAL SCIENCES, NARKETPALLY': 340,
        'MAHE(068) - MAHESHWARA MEDICAL COLLEGE, PATANCHERU, MEDAK': 1940,
        'MAMS(070) - MAMATA ACADEMY OF MED SCI, BACHUPALLY': 3430,
        'MEDI(058) - MEDICITI INSTITUTE OF MEDICAL SCIENCES, GHANPUR': 360,
        'MHVR(066) - MAHAVIR INST OF MED SCI, VIKARABAD': 1939,
        'MMTA(051) - MAMATHA MEDICAL COLLEGE, KHAMMAM': 344,
        'MNRS(055) - MNR MEDICAL COLLEGE AND HOSPITAL, SANGAREDDY': 349,
        'NIMG(075) - NEELIMA INSTITUTE OF MEDICAL SCIENCES, GHATKESAR': 6366,
        'PRTM(053) - PRATHIMA INSTITUTE OF MEDICAL SCIENCES, KARIMNAGAR': 361,
        'RVMC(064) - RVM INSTITUTE OF MEDICAL SCIENCES AND RESEARCH CENTER, MEDAK': 355,
        'SHDN(060) - SHADAN INSTITUTE OF MEDICAL SCIENCES, HYD': 359,
        'SURB(071) - SURABHI INST OF MED SCI, SIDDIPET': 3434,
        'SVSM(054) - SRI VENKATA SAI MEDICAL COLLEGE, MAHABUBNAGAR': 347,
        'TRRM(073) - TRR INSTITUTE OF MEDICAL SCIENCES, INOLE, PATANCHERU': 6368,
        'VRKW(067) - DR V R K WOMENS MEDICAL COLLEGE': 1352,
    }
    COURSES = {
        'ANES(003) - MD(ANAESTHESIA)': 32,
        'DVL (005) - MD(DVL)': 42,
        'EM (035) - MD(EMERGENCY MEDICINE)': 43,
        'ENT (017) - MS(OTO-RHINO-LARYNGOLOGY)': 68,
        'FAM (037) - MD(FAMILY MEDICINE)': 44,
        'GM (001) - MD(GENERAL MEDICINE)': 46,
        'GS (014) - MS(GENERAL SURGERY)': 69,
        'HA (034) - MD(HOSPITAL ADMINISTRATION)': 48,
        'OBG (021) - MS(OBSTETRICS AND GYNAECOLOGY)': 70,
        'OPTHAL(016) - MS(OPTHALMOLOGY)': 71,
        'ORTHO(015) - MS(ORTHOPAEDICS)': 72,
        'PAED(002) - MD(PAEDIATRICS)': 53,
        'PALIAT(042) - MD (PALLIATIVE MEDICINE)': 54,
        'PATH(026) - MD(PATHOLOGY)': 55,
        'PM (004) - MD(RESPIRATORY_MEDICINE)': 67,
        'PSY (007) - MD(PSYCHIATRY)': 60,
        'RD (006) - MD(RADIODIAGNOSIS)': 62,
        'SPM (030) - MD(COMMUNITY MEDICINE)': 63,
    }
    QUOTAS = {}
    grouped = defaultdict(list)
    for r in read_csv('cutoffs_telangana_round_2_2026.csv'):
        inst_id = COLLEGES[r['college'].strip()]
        course_id = COURSES[r['specialization'].strip()]
        q_raw = r['quota'].strip()
        c_raw = r['category'].strip()

        if q_raw == 'Management Quota (MQ1) - Local':
            q_id = 573
            prefix = 'MQ1'
        elif q_raw == 'Management Quota (MQ1) - Unreserved':
            q_id = 23
            prefix = 'MQ1'
        else:  # NRI Quota (MQ2) - Unreserved
            q_id = 24
            prefix = 'MQ2'

        # Per user decision: create new sub-categories MQ1-OC, MQ1-BC, MQ1-OBC, MQ1-SC, MQ1-OC-MSM, etc.
        is_mm = '(Muslim Minority)' in c_raw
        base_cat = c_raw.replace('(Muslim Minority)', '').strip()
        cat = f"{prefix}-{base_cat}-MSM" if is_mm else f"{prefix}-{base_cat}"

        grouped[(inst_id, course_id, q_id, cat, False)].append(parse_ranks(r))

    apply_cutoffs('Telangana', 'Telangana mng quota', grouped, QUOTAS, default_state_name='Telangana')


# ==============================================================================
# 11. UTTARAKHAND
# ==============================================================================
def process_uttarakhand():
    COLLEGES = {
        'GOVERNMENT DOON MEDICAL COLLEGE, DEHRADUN': 365,
        'GOVERNMENT MEDICAL COLLEGE, HALDWANI': 366,
        'SOBHAN SINGH JEENA GOVT, INSTITUTE OF MEDICAL SCIENNCE & RESEARCH ALMORA': 6066,
        'VEER CHANDRA SINGH GARHWALI GOVT. INSTITUTE OF MEDICAL SCIENCE & RESEARCH, SRINAGAR (GARHWAL)': 368,
        'HIMALAYAN INSTITUTE OF MEDICAL SCIENCE, DEHRADUN': 364,
        'SHRI GURU RAM RAI INSTITUE OF MEDICAL & HEALTH SCIENCES, DEHRADUN': 367,
        'Gautam Buddha Chikitsa Mahavidyalaya': 6371,
    }
    COURSES = {
        'Anaesthesiology': 32, 'Anatomy': 34, 'Biochemistry': 37, 'Community Medicine': 63,
        'Dermatology': 42, 'Dermatology,Venereology & Leprosy': 42,
        'Diploma in ENT (Post MBBS DIPLOMA Seats)': 147, 'ENT': 68, 'Emergency Medicine': 43,
        'Forensic Medicine': 45, 'General Medicine': 46, 'General Surgery': 69,
        'General Surgery (Post MBBS DNB Seats)': 86, 'Immuno Hematology & Blood Transfusion': 49,
        'Microbiology': 51, 'Obst. & Gyane': 70, 'Ophthalmology': 71, 'Orthopaedics': 72,
        'Orthopaedics (Post MBBS DNB Seats)': 94, 'Paediatrics': 53, 'Pathology': 55,
        'Pharmacology': 57, 'Psychiatry': 60, 'Radiation Oncology': 61, 'Radiodiagnosis': 62,
        'Respiratory Medicine': 67, 'TB & Respiratory Medicine/Pulmonary Medicine': 67,
        'Tb & chest DA (NAEMS) (Post MBBS DIPLOMA Seats)': 153
    }
    CAT_MAP = {
        'EWS(OPEN)': 'EWS-OPEN', 'EWS(WOMEN)': 'EWS-WOMEN',
        'OBC(NCL)(OPEN)': 'OBC-OPEN', 'OBC(NCL)(WOMEN)': 'OBC-WOMEN',
        'SC(OPEN)': 'SC-OPEN', 'SC(WOMEN)': 'SC-WOMEN', 'SC(Women)': 'SC-WOMEN',
        'ST(OPEN)': 'ST-OPEN', 'ST(WOMEN)': 'ST-WOMEN',
        'UR(DPW)': 'UR-DPW', 'UR(FF)': 'UR-FF',
        'UR(OPEN)': 'UR-OPEN', 'UR(Open)': 'UR-OPEN', 'UR': 'UR-OPEN',
        'UR(WOMEN)': 'UR-WOMEN', 'UR(Women)': 'UR-WOMEN'
    }
    QUOTAS = {}
    grouped = defaultdict(list)
    for r in read_csv('cutoffs_uk_round_2_2026.csv'):
        inst_id = COLLEGES[r['college'].strip()]
        course_id = COURSES[r['specialization'].strip()]
        q_raw = r['quota'].strip()
        is_govt = inst_id in (365, 366, 6066, 368)
        if is_govt:
            q_id = 118
        else:
            q_id = 119 if q_raw == 'All India quota' else 120
        cat = CAT_MAP[r['category'].strip()]
        grouped[(inst_id, course_id, q_id, cat, False)].append(parse_ranks(r))

    apply_cutoffs('Uttarakhand', 'Uttarakhand', grouped, QUOTAS, default_state_name='Uttarakhand')


# ==============================================================================
# 12. WEST BENGAL
# ==============================================================================
def process_wb():
    COLLEGES = {
        clean_key('ALL INDIA INSTITUTE OF HYGIENE AND PUBLIC HEALTH'): 414,
        clean_key('ASANSOL DISTRICT HOSPITAL'): 495,
        clean_key('BANKURA SAMMILANI MEDICAL COLLEGE'): 417,
        clean_key('BARASAT GOVERNMENT MEDICAL COLLEGE AND HOSPITAL'): 6748,
        clean_key('BURDWAN MEDICAL COLLEGE'): 410,
        clean_key('CALCUTTA NATIONAL MEDICAL COLLEGE KOLKATA'): 405,
        clean_key('CHITTARANJAN SEVA SADAN COLLEGE OF OBS. GYNAE AND CHILD HEALTH,KOLKATA'): 578,
        clean_key('COLLEGE OF MEDICINE AND JNM HOSPITAL KALYANI'): 421,
        clean_key('COLLEGE OF MEDICINE AND SAGORE DUTTA HOSPITAL'): 420,
        clean_key('COMMAND HOSPITAL EC, ALIPORE, KOLKATA'): 429,
        clean_key('DEBEN MAHATO GOVERNMENT MEDICAL COLLEGE AND HOSPITAL (DEBEN MAHATO SADAR HOSPITAL, PURULIA)'): 602,
        clean_key('DIAMOND HARBOUR GOVERNMENT MEDICAL COLLEGE AND HOSPITAL'): 608,
        clean_key('DISTRICT HOSPITAL HOWRAH'): 615,
        clean_key('DR. B C ROY POST GRADUATE INSTITUTE OF PAEDIATRIC SCIENCES'): 427,
        clean_key('ESI PGIMSR AND ESIC MEDICAL COLLEGE JOKA KOLKATA'): 426,
        clean_key('GOURI DEVI INSTITUTE OF MEDICAL SCIENCES AND HOSPITAL'): 3033,
        clean_key('ICARE INSTITUTE OF MEDICAL SCIENCES AND RESEARCH HALDIA'): 424,
        clean_key('IMAMBARA DISTRICT HOSPITAL'): 802,
        clean_key('INSTITUTE OF CHILD HEALTH'): 415,
        clean_key('INSTITUTE OF POST GRADUATE MEDICAL EDUCATION AND RESEARCH KOLKATA'): 406,
        clean_key('IQ CITY MEDICAL COLLEGE, DURGAPUR'): 423,
        clean_key('JAGANNATH GUPTA INSTITUTE OF MEDICAL SCIENCES AND HOSPITAL'): 3028,
        clean_key('JHARGRAM GOVERNMENT MEDICAL COLLEGE & HOSPITAL'): 6749,
        clean_key('JIS SCHOOL OF MEDICAL SCIENCE & RESEARCH'): 6372,
        clean_key('Jalpaiguri Government Medical College and Hospital (Formerly DISTRICT HOSPITAL) JALPAIGURI'): 623,
        clean_key('KPC MEDICAL COLLEGE'): 419,
        clean_key('MAHARAJA JITENDRA NARAYAN MEDICAL COLLEGE AND HOSPITAL'): 3140,
        clean_key('MALDA MEDICAL COLLEGE AND HOSPITAL'): 422,
        clean_key('MEDICAL COLLEGE KOLKATA'): 5236,
        clean_key('MIDNAPORE MEDICAL COLLEGE'): 409,
        clean_key('MURSHIDABAD MEDICAL COLLEGE AND HOSPITAL'): 418,
        clean_key('NIL RATAN SIRCAR MEDICAL COLLEGE'): 413,
        clean_key('NORTH BENGAL MEDICAL COLLEGE AND HOSPITAL'): 411,
        clean_key('PRAFULLA CHANDRA SEN GOVT. MEDICAL COLLEGE AND HOSPITAL'): 482,
        clean_key('R G KAR MEDICAL COLLEGE'): 412,
        clean_key('RAIGANJ GOVERNMENT MEDICAL COLLEGE AND HOSPITAL'): 1502,
        clean_key('RAMAKRISHNA MISSION SEVA PRATISHTHAN VIVEKANANDA INSTITUTE OF MEDICAL SCIENCES, KOLKATA'): 408,
        clean_key('RAMPURHAT GOVT. MEDICAL COLLEGE AND HOSPITAL'): 1503,
        clean_key('SARAT CHANDRA CHATTOPADHYAY GOVERNMENT MEDICAL COLLEGE AND HOSPITAL'): 6750,
        clean_key('SCHOOL OF TROPICAL MEDICINE, KOLKATA'): 416,
        clean_key('SHRI RAMKRISHNA INSTITUTE OF MEDICAL SCIENCES & SANAKA HOSPITALS'): 3433,
        clean_key('TAMRALIPTO GOVERNMENT MEDICAL COLLEGE'): 1042,
    }
    COURSES = {
        clean_key('(NBEMS) GENERAL MEDICINE'): 85,
        clean_key('(NBEMS) OBSTETRICS AND GYNAECOLOGY'): 92,
        clean_key('(NBEMS) PAEDIATRICS'): 97,
        clean_key('(NBEMS-DIPLOMA) TUBERCULOSIS AND CHEST DISEASES'): 153,
        clean_key('DIP.IN GYNAE. AND OBST.'): 18,
        clean_key('DIPLOMA IN ANAESTHESIOLOGY'): 1,
        clean_key('DIPLOMA IN CLINICAL PATHOLOGY'): 4,
        clean_key('DIPLOMA IN OPHTHALMOLOGY/DO MS'): 19,
        clean_key('DIPLOMA IN ORTHOPAEDICS'): 20,
        clean_key('DIPLOMA IN OTO- RHINO- LARYNGOLOGY'): 21,
        clean_key('M.D. (ANAESTHESIOLOGY)'): 32,
        clean_key('M.D. (BIOCHEMISTRY)'): 37,
        clean_key('M.D. (DERM.,VENE. AND LEPROSY)/ (DERMATOLOGY)/ (SKIN AND VENEREAL DISEASES)/ (VENEREOLOGY)'): 42,
        clean_key('M.D. (EMERGENCY AND CRITICAL CARE)/M.D. (EMERGENCY MEDICINE)'): 43,
        clean_key('M.D. (FORENSIC MEDICINE)'): 45,
        clean_key('M.D. (GENERAL MEDICINE)'): 46,
        clean_key('M.D. (MICROBIOLOGY)'): 51,
        clean_key('M.D. (OBST. AND GYNAE)/MS (OBSTETRICS AND GYNAECOLOGY)'): 70,
        clean_key('M.D. (PAEDIATRICS)'): 53,
        clean_key('M.D. (PATHOLOGY)'): 55,
        clean_key('M.D. (PHARMACOLOGY)'): 57,
        clean_key('M.D. (PHYSICAL MED. AND REHABILITATION)'): 58,
        clean_key('M.D. (PHYSIOLOGY)'): 59,
        clean_key('M.D. (PREVENTIVE AND SOCIAL MEDICINE)/ COMMUNITY MEDICINE'): 63,
        clean_key('M.D. (PSYCHIATRY)'): 60,
        clean_key('M.D. (RADIO- DIAGNOSIS)'): 62,
        clean_key('M.D. (RADIOTHERAPY/ RADIATION ONCOLOGY)'): 61,
        clean_key('M.D. (TROPICAL MEDICINE)'): 66,
        clean_key('M.D. (TUBERCULOSIS AND RESPIRATORY DISEASES)/PULMONA RY MEDICINE /M.D. (RESPIRATORY MEDICINE)'): 67,
        clean_key('M.D. GERIATRICS'): 47,
        clean_key('M.D. IN NUCLEAR MEDICINE'): 52,
        clean_key('M.P.H. (EPIDEMIOLOGY)'): 31,
        clean_key('M.S. (E.N.T.)'): 68,
        clean_key('M.S. (GENERAL SURGERY)'): 69,
        clean_key('M.S. (OPHTHALMOLOGY)'): 71,
        clean_key('M.S. (ORTHOPAEDICS)'): 72,
    }
    QUOTAS = {}
    grouped = defaultdict(list)
    for r in read_csv('cutoffs_wb_round_2_2026.csv'):
        inst_id = COLLEGES[clean_key(r['college'])]
        course_id = COURSES[clean_key(r['specialization'])]
        q_raw = r['quota'].strip()
        c_raw = r['category'].strip()

        base = {
            'UR': 'UR',
            'EWS': 'EWS',
            'OBC (Non-Creamy Layer)': 'OBC',
            'SC': 'SC',
            'ST': 'ST',
            'UR PwD': 'UR-PH',
        }[c_raw]

        if q_raw == 'Private Management Quota':
            q_id = 20
            cat = 'MQ'
            is_inservice = False
        elif q_raw == 'In-Service DNB':
            q_id = 208
            cat = f"{base} Service"
            is_inservice = True
        elif q_raw == 'In-Service':
            q_id = 19
            cat = f"{base} Service"
            is_inservice = True
        else:  # Open Quota
            q_id = 19
            cat = f"{base} Open"
            is_inservice = False

        grouped[(inst_id, course_id, q_id, cat, is_inservice)].append(parse_ranks(r))

    apply_cutoffs('West Bengal', 'West Bengal', grouped, QUOTAS, default_state_name='West Bengal')


def main():
    process_bihar()
    process_chhattisgarh()
    process_haryana()
    process_hp()
    process_jharkhand()
    process_karnataka()
    process_maharashtra()
    process_punjab()
    process_rajasthan()
    process_telangana()
    process_uttarakhand()
    process_wb()
    print("\nAll 12 states processed cleanly!")


if __name__ == '__main__':
    main()
