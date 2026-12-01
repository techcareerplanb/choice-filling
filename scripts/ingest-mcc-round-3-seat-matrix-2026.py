#!/usr/bin/env python3
"""
Ingest MCC All-India Round 3 (2026) Seat Matrix CSV (`data/raw/mcc_seat_matrix_round_3_2026.csv`):
- Maps all 7,329 rows across 1,351 colleges, 96 courses, 11 quotas, and 10 categories.
- Creates Course ID 403 ('Diploma in Bacteriology') for 'DIPLOMA IN BACTERIOLOGY (DBCT)'.
- Adds newly introduced colleges/choices to `data/All-India.json` & `data/raw/All-India.json`.
- Writes `data/processed/All-India/seat-matrix-2026.json` and updates master `data/processed/seat-matrix-2026.json`.
"""

import csv
import glob
import json
import os
import re
from collections import defaultdict
from difflib import SequenceMatcher

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT_DIR, 'data')
RAW_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DIR = os.path.join(DATA_DIR, 'processed')

CSV_PATH = os.path.join(RAW_DIR, 'mcc_seat_matrix_round_3_2026.csv')
ALL_INDIA_PATH = os.path.join(DATA_DIR, 'All-India.json')
RAW_ALL_INDIA_PATH = os.path.join(RAW_DIR, 'All-India.json')
MASTER_SM_PATH = os.path.join(PROCESSED_DIR, 'seat-matrix-2026.json')
AI_SM_PATH = os.path.join(PROCESSED_DIR, 'All-India', 'seat-matrix-2026.json')


def save_json(path, data, indent=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=indent)


def norm_state(s):
    s = (s or '').lower().replace('&', 'and').replace(' ', '')
    if 'jammu' in s:
        return 'jammukashmir'
    if 'delhi' in s:
        return 'delhi'
    if 'pondicherry' in s or 'puducherry' in s:
        return 'puducherry'
    if 'orissa' in s or 'odisha' in s:
        return 'odisha'
    if 'dadra' in s or 'daman' in s:
        return 'dadra'
    if 'andaman' in s:
        return 'andaman'
    return s


def title_state(s):
    s = (s or '').strip()
    if not s:
        return None
    return ' '.join(w[0].upper() + w[1:].lower() for w in s.split())


def norm_str(s):
    s = (s or '').lower()
    s = re.sub(r'\([0-9]{6}\)', ' ', s)
    s = re.sub(r'\b[1-9][0-9]{5}\b', ' ', s)
    s = s.replace('&', ' and ')
    s = re.sub(r'\bgovt\.?\b', 'government', s)
    s = re.sub(r'\binstt\.?\b', 'institute', s)
    s = re.sub(r'\bmed\.?\b', 'medical', s)
    s = re.sub(r'\bhosp\.?\b', 'hospital', s)
    s = re.sub(r'\bcoll\.?\b', 'college', s)
    s = re.sub(r'\bsc\.?\b', 'sciences', s)
    s = re.sub(r'\bres\.?\b', 'research', s)
    s = re.sub(r'\bpvt\.?\b', 'private', s)
    s = re.sub(r'\bltd\.?\b', 'limited', s)
    s = s.replace('medial', 'medical')
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


STOP_WORDS = {
    'medical', 'college', 'hospital', 'hospitals', 'institute', 'sciences', 'science',
    'research', 'centre', 'center', 'university', 'general', 'memorial', 'government',
    'and', 'the', 'for', 'limited', 'private', 'dr', 'shri', 'sri', 'state',
    'autonomous', 'society', 'allied', 'postgraduate', 'education', 'district',
    'dist', 'road', 'near', 'na', 'india', 'of', 'in', 'at', 'by', 'to', 'a', 'an',
    'unit', 'trust', 'foundation', 'campus', 'sector', 'plot', 'no', 'block', 'phase',
    'opp', 'opposite', 'behind', 'main', 'village', 'post', 'taluk', 'taluka', 'city',
    'super', 'speciality', 'specialty', 'multispeciality', 'multispecialty', 'care',
    'national', 'board', 'services', 'health', 'healthcare', 'teaching', 'area',
    'sub', 'divisional', 'civil', 'combined', 'headquarters', 'headquarter', 'quarters',
    'quarter', 'woman', 'women', 'child', 'children', 'eye', 'cancer', 'clinic'
}

GENERIC_BASE_NAMES = {
    'government medical college', 'medical college', 'government medical college and hospital',
    'district hospital', 'district headquarter hospital', 'district headquarters hospital',
    'district head quarters hospital', 'general hospital', 'civil hospital',
    'area hospital', 'sub divisional hospital', 'autonomous state medical college',
    'autonomous state medical college society', 'government hospital',
    'esic hospital', 'esi hospital', 'esic medical college and hospital',
    'institute of medical sciences', 'government institute of medical sciences',
    'district combined hospital', 'district male hospital', 'district general hospital',
    'government district general hospital', 'government general hospital',
    'combined hospital', 'sadar hospital'
}


def sig_tokens(s):
    ns = norm_str(s)
    return {t for t in ns.split() if len(t) >= 2 and t not in STOP_WORDS}


def map_course_id(spec):
    s = re.sub(r'\s+', ' ', (spec or '').upper()).strip()
    if s.startswith('(NBEMS-DIPLOMA)'):
        if 'ANAESTHESIOLOGY' in s: return 146
        if 'ENT' in s: return 147
        if 'FAMILY MEDICINE' in s: return 148
        if 'OBSTETRICS' in s: return 149
        if 'OPHTHALMOLOGY' in s: return 150
        if 'PAEDIATRICS' in s: return 151
        if 'RADIO DIAGNOSIS' in s or 'RADIODIAGNOSIS' in s: return 152
        if 'TUBERCULOSIS' in s: return 153
        if 'EMERGENCY MEDICINE' in s: return 402
    if s.startswith('(NBEMS)'):
        if 'ANAESTHESIOLOGY' in s: return 77
        if 'ANATOMY' in s: return 78
        if 'BIOCHEMISTRY' in s: return 79
        if 'CARDIOVASCULAR' in s or 'CARDIO VASCULAR' in s: return 80
        if 'DERMATOLOGY' in s: return 81
        if 'EMERGENCY' in s: return 82
        if 'FAMILY' in s: return 83
        if 'FORENSIC' in s: return 84
        if 'GENERAL MEDICINE' in s or 'GENERALMEDICINE' in s: return 85
        if 'GENERAL SURGERY' in s or 'GENERALSURGERY' in s: return 86
        if 'HOSPITAL ADMINISTRATION' in s: return 87
        if 'IMMUNOHEMATOLOGY' in s or 'IMMUNO' in s: return 88
        if 'MICROBIOLOGY' in s: return 89
        if 'NEURO SURGERY' in s or 'NEUROSURGERY' in s: return 90
        if 'NUCLEAR' in s: return 91
        if 'OBSTETRICS' in s: return 92
        if 'OPHTHALMOLOGY' in s: return 93
        if 'ORTHOPAEDICS' in s or 'ORTHOPEDICS' in s: return 94
        if 'OTORHINOLARYNGOLOGY' in s or 'ENT' in s: return 95
        if 'PAEDIATRIC SURGERY' in s: return 96
        if 'PAEDIATRICS' in s or 'PEDIATRICS' in s: return 97
        if 'PATHOLOGY' in s: return 98
        if 'PHARMACOLOGY' in s: return 99
        if 'PHYSICAL MEDICINE' in s: return 100
        if 'PHYSIOLOGY' in s: return 101
        if 'PLASTIC' in s: return 102
        if 'PSYCHIATRY' in s: return 103
        if 'RADIO DIAGNOSIS' in s or 'RADIODIAGNOSIS' in s or 'RADIO-DIAGNOSIS' in s: return 104
        if 'RADIATION ONCOLOGY' in s or 'RADIOTHERAPY' in s: return 105
        if 'RESPIRATORY' in s: return 106
        if 'COMMUNITY MEDICINE' in s: return 108
        if 'GERIATRIC' in s: return 259
        if 'PALLIATIVE' in s: return 155
    if '(D.A.)' in s or 'DIPLOMA IN ANAESTHESIOLOGY' in s: return 1
    if '(D.C.H.)' in s: return 3
    if '(D.C.P.)' in s: return 4
    if '(D.D.V.L.)' in s: return 6
    if 'DIABETOLOGY' in s: return 7
    if '(D.F.M.)' in s: return 9
    if '(D.H.A.)' in s: return 10
    if '(D.I.H.B.T.)' in s: return 13
    if 'BACTERIOLOGY' in s: return 403
    if '(D.G.O.)' in s: return 18
    if '(D.O.)' in s: return 19
    if '(D.ORTH.)' in s: return 20
    if '(D.L.O.)' in s: return 21
    if '(D.P.M.)' in s: return 23
    if '(D.P.H.)' in s: return 24
    if '(D.R.M.)' in s: return 25
    if '(D.M.R.D.)' in s: return 27
    if '(D.S.M.)' in s: return 28
    if '(D.T.C.D.)' in s: return 30
    if 'EPIDEMIOLOGY' in s: return 31
    if 'M.CH. (NEURO SURGERY)' in s: return 75
    if 'AVIATION MEDICINE' in s or 'AEROSPACE MEDICINE' in s: return 35
    if 'ANAESTHESIOLOGY' in s: return 32
    if 'ANATOMY' in s: return 34
    if 'BIO-CHEMISTRY' in s or 'BIOCHEMISTRY' in s: return 37
    if 'COMMUNITY HEALTH ADMN' in s: return 41
    if 'COMMUNITY MEDICINE' in s or 'SOCIAL AND PREVENTIVE' in s: return 63
    if 'DERMATOLOGY' in s: return 42
    if 'EMERGENCY MEDICINE' in s: return 43
    if 'FAMILY MEDICINE' in s: return 44
    if 'FORENSIC' in s: return 45
    if 'GENERAL MEDICINE' in s: return 46
    if 'GERIATRICS' in s: return 47
    if 'HOSPITAL ADMINISTRATION' in s: return 48
    if 'IMMUNO HAEMATOLOGY' in s or 'IMMUNOHAEMATOLOGY' in s: return 49
    if 'LABORATORY MEDICINE' in s: return 50
    if 'MICROBIOLOGY' in s: return 51
    if 'NUCLEAR MEDICINE' in s: return 52
    if 'PAEDIATRICS' in s: return 53
    if 'PALLIATIVE' in s: return 54
    if 'PATHOLOGY' in s: return 55
    if 'PHARMACOLOGY' in s: return 57
    if 'PHYSICAL MEDICINE' in s: return 58
    if 'PHYSIOLOGY' in s: return 59
    if 'PSYCHIATRY' in s: return 60
    if 'RADIATION ONCOLOGY' in s or 'RADIOTHERAPY' in s: return 61
    if 'RADIO-DIAGNOSIS' in s or 'RADIODIAGNOSIS' in s or 'RADIOLOGY' in s: return 62
    if 'SPORTS MEDICINE' in s: return 64
    if 'TROPICAL MEDICINE' in s: return 66
    if 'RESPIRATORY' in s or 'TUBERCULOSIS' in s: return 67
    if 'OTORHINOLARYNGOLOGY' in s or 'ENT' in s: return 68
    if 'GENERAL SURGERY' in s: return 69
    if 'OBSTETRICS' in s: return 70
    if 'OPHTHALMOLOGY' in s: return 71
    if 'ORTHOPAEDICS' in s: return 72
    if 'TRAUMATOLOGY' in s: return 73
    return None


EXPLICIT_ALIASES = [
    ('westbengal', 'govt. medical college, kolkata', 407),
    ('westbengal', 'medical college kolkata, 88', 5236),
    ('himachalpradesh', 'government medical college, nahan', 3422),
    ('himachalpradesh', 'dr. rajendar prasad government medical college', 96),
    ('himachalpradesh', 'dr. rajendra prasad govt. medical college', 96),
    ('assam', 'esic medical college and hospital pir ajan fakir', 6475),
    ('delhi', 'esic medical college & hospital, basaidarapur', 68),
    ('haryana', 'bps government medical college for women, sonepat', 93),
    ('karnataka', 'aarthi scans pvt ltd, no.156, 9th main road', 6310),
    ('karnataka', 'district hospital, killa road, dharwad', 625),
    ('karnataka', 'institute of aerospace medicine iaf', 135),
    ('karnataka', 'k.h. patil institute of medical sciences', 175),
    ('karnataka', 'koppal institute of medical sciences', 1362),
    ('karnataka', 'general hospital, 4th t block', 707),
    ('karnataka', 'karnataka medical college and research institute, hubballi', 116),
    ('karnataka', 'mysore medical college and research instt', 106),
    ('karnataka', 'jayadev memorial rashtrotthana hospital', 6611),
    ('madhyapradesh', 'government medical college, khandwa', 3427),
    ('madhyapradesh', 'government medical college, shahdol', 5335),
    ('madhyapradesh', 'government medical college, vidisha', 3421),
    ('madhyapradesh', 'bhopal memorial hospital & research centre', 1360),
    ('maharashtra', 'b. j. govt. medical college, pune', 200),
    ('maharashtra', 'esic medical college and hospital central road, chakala', 6472),
    ('maharashtra', 'government medical college, new bulding,civil hospital compound marwad galli ,osmanabad', 5209),
    ('maharashtra', 'shri vasant rao naik govt. medical college', 198),
    ('maharashtra', 'government medical college, 467, sadar bazar, camp, satara', 5208),
    ('maharashtra', 'government medical college, dean office, civil hospital campus, beach road, limaye wadi, alibag', 5206),
    ('maharashtra', 'jawaharlal nehru medical college, sawangi', 226),
    ('punjab', 'dr rajan eyecare hospital, guru hargobind nagar, phagwara', 5196),
    ('punjab', 'civil hospital malerkotla', 6233),
    ('punjab', 'homi bhabha cancer hospital and research centre new chandigarh', 6413),
    ('punjab', 'civil hospital gurdaspur', 3506),
    ('punjab', 'civil hospital kapurthala', 3507),
    ('punjab', 'district hospital faridkot', 3109),
    ('rajasthan', 'government medical college, 3- jail circle dhobi gatta road, alwar', 6734),
    ('rajasthan', 'jawaharlal nehru medical college, ajmer', 288),
    ('tamilnadu', 'government medical college & hospital cuddalore', 308),
    ('tamilnadu', 'karpaga vinayaga institute of medical sciences', 6625),
    ('telangana', 'government medical college, opp. town police station, netaji nagar, sangareddy', 613),
    ('telangana', 'government medical college khammam', 3127),
    ('telangana', 'rainbow childrens medicare pvt ltd', 1467),
    ('telangana', 'little stars and she women and children hospital', 1296),
    ('telangana', 'kims hospitals, gachibowli', 867),
    ('uttarpradesh', 'greenland hospital and research centre pvt ltd', 6486),
    ('uttarpradesh', 'government medical college, shahjahanpur', 1472),
    ('uttarpradesh', 'kalyan singh government medical college', 6273),
    ('uttarpradesh', 'rajkiya allopathic medical college, bahraich', 3136),
    ('uttarpradesh', 'svbp hospital and llrm medical college', 373),
    ('uttarpradesh', 'institute of medical sciences, bhu', 371),
    ('uttarpradesh', 'combined district hospital kannauj', 6343),
    ('uttarpradesh', 'government medical college, rampur, basti', 5330),
    ('uttarpradesh', 'uma nath singh autonomous state medical college society jaunpur', 5337),
    ('uttarpradesh', 'vardhman trauma and laproscopycentre', 3185),
    ('uttarpradesh', 'jawaharlal nehru medical college, aligarh', 368),
    ('uttarpradesh', 'district hospital male budaun', 6268),
    ('uttarakhand', 'government medical college (prev.uttarakhand forest hospital trust med.col.), haldwani', 366),
    ('uttarakhand', 'veer chandra singh garhwali govt', 367),
    ('westbengal', 'coochbehar government medical college & hospital', 3140),
    ('westbengal', 'deben mahata government medical college and hospital', 602),
    ('westbengal', 'prafulla chandra sen govt. medical college & hospital', 482),
    ('westbengal', 'rampurhat government medical college & hospital', 1503),
    ('westbengal', 'barasat government medical college', 6748),
    ('westbengal', 'jhargram government medical college', 6749),
    ('westbengal', 'sarat chandra chattopadhyay government medical college', 6750),
    ('westbengal', 'neotia getwel', 1500),
    ('westbengal', 'amri hospitals, mukundapur', 3493),
    ('westbengal', 'apollo multispecialty hospitals limited, 58, canal circular road', 465),
    ('westbengal', 'jalpaiguri government medical college', 623),
    ('westbengal', 'nabadwip state general hospital', 984),
    ('maharashtra', 'all india institute of physical med and rehabilitation', 253),
    ('meghalaya', 'north eastern indira gandhi regional instt', 257),
    ('gujarat', 'sbks medical instt', 87),
    ('gujarat', 'b j medical college, ahmedabad', 74),
    ('gujarat', 'medical college, baroda', 78),
    ('gujarat', 'government medical college, surat', 73),
    ('uttarpradesh', 'regional instt. of opthalmology', 387),
    ('andhrapradesh', 'aster narayanadri hospital', 6429),
    ('andhrapradesh', 'rangaraya medical college', 2),
    ('andhrapradesh', 's v medical college, tirupati', 5),
    ('andhrapradesh', 'andhra medical college, visakhapatnam', 3320),
    ('andhrapradesh', 'guntur medical college', 8),
    ('andhrapradesh', 'kurnool medical college', 3),
    ('andhrapradesh', 'siddhartha medical college', 10),
    ('andhrapradesh', 'government siddhartha medical college', 10),
    ('andhrapradesh', 'government medical college, ananthapuram', 14),
    ('andhrapradesh', 'government medical college, srikakulam', 16),
    ('andhrapradesh', 'rajiv gandhi institute of medical sciences, srikakulam', 16),
    ('andhrapradesh', 'government medical college, kadapa', 11),
    ('andhrapradesh', 'government medical college, ongole', 17),
    ('andhrapradesh', 'government medical college, eluru', 6105),
    ('andhrapradesh', 'government medical college, machilipatnam', 6106),
    ('andhrapradesh', 'government medical college, nandyal', 6107),
    ('andhrapradesh', 'government medical college, rajamahendravaram', 6108),
    ('andhrapradesh', 'government medical college, vizianagaram', 6109),
    ('andhrapradesh', 'area hospital sriikalahasthi', 489),
    ('bihar', 'sadar hospital siwan', 6156),
    ('bihar', 'government medical college, bettiah', 1326),
    ('chhattisgarh', 'pt. j n m medical college, raipur', 46),
    ('chhattisgarh', 'government medical college, korba', 6112),
    ('chhattisgarh', 'government medical college (bharat ratna shri atal bihari vajpyee memorial med. col.), rajnandgaon', 1327),
    ('chhattisgarh', 'shahid mahendra karma memorial', 49),
    ('chandigarh', 'government medical college, chandigarh', 44),
    ('jammukashmir', 'government medical college, jammu', 101),
    ('jammukashmir', 'govt. medical college, b-5, medical enclave, jammu', 101),
    ('jammukashmir', 'government medical college, anantnag', 6121),
    ('jammukashmir', 'government medical college, baramulla', 6122),
    ('jammukashmir', 'government medical college, kathua', 6123),
    ('jammukashmir', 'government medical college, rajouri', 6124),
    ('jammukashmir', 'sub district hospital sopore', 3163),
    ('jammukashmir', 'government medical college (formerly district hospital), sallian talab', 3067),
    ('karnataka', 'jawaharlal nehru medical college, belagavi', 113),
    ('karnataka', 'sri siddhartha medical college', 119),
    ('tamilnadu', 'coimbatore childtrust hospitals', 3118),
    ('nagaland', 'christian institute of health sciences and research', 583),
    ('telangana', 'dr. anji reddy super specialities', 5200),
    ('madhyapradesh', 'apollosage hospital', 6210),
    ('meghalaya', 'the childrens hospital', 6389),
]

CATEGORY_MAP = {
    'OP NO': ('1', 'GEN'),
    'EW NO': ('2', 'EWS'),
    'BC NO': ('3', 'OBC'),
    'SC NO': ('4', 'SC'),
    'ST NO': ('5', 'ST'),
    'OP PH': ('6', 'GEN-PwD'),
    'EW PH': ('7', 'EWS-PwD'),
    'BC PH': ('8', 'OBC-PwD'),
    'SC PH': ('11', 'SC-PwD'),
    'ST PH': ('12', 'ST-PwD'),
}

DEEMED_QUOTA_IDS = {2, 3, 4, 5}

NEW_COLLEGE_NAME_OVERRIDES = [
    ('thalarisingi village,paderu', 'Government Medical College, Paderu'),
    ('medanta super speciality hospital (unit of global health limited)', 'Medanta Super Speciality Hospital, Indore'),
    ('l.t. marg, near l.t. marg police station', 'Government Medical College (GT Hospital), Mumbai'),
    ('washim road, balsond, hingoli', 'Government Medical College, Hingoli'),
    ('d y patil university school of medicine', 'D Y Patil University School of Medicine, Ambi, Pune'),
    ('general hospital, near shivaji college, main road, udgir', 'General Hospital, Udgir, Latur'),
    ('chhitabhanga, sankara, sundaragada', 'Government Medical College & Hospital, Sundargarh'),
    ('tilakpada, phulbani kandhamal', 'Government Medical College & Hospital, Phulbani, Kandhamal'),
    ('kabitra, near dd university', 'Government Medical College, Kendujhar'),
    ('pabitra mohan pradhan medical college', 'Pabitra Mohan Pradhan Medical College and Hospital, Talcher, Angul'),
    ('kooraikundu village virudhunagar', 'Government Medical College, Virudhunagar'),
    ('velliangadu, tiruppur', 'Government Medical College, Tiruppur'),
    ('siruvangur, kallakurichi', 'Government Medical College, Kallakurichi'),
    ('pattinamkathan, collectorate backside, ramanathapuram', 'Government Medical College, Ramanathapuram'),
    ('dhanalakshmi srinivasan medical college and hospital', 'Dhanalakshmi Srinivasan Medical College and Hospital, Perambalur'),
    ('esic hospital, salai street, vannarpettai, tirunelveli', 'ESIC Hospital, Tirunelveli'),
    ('weavers colony, jangaon', 'Government Medical College, Jangaon'),
    ('marrikunta, pebbair road, wanaparthy', 'Government Medical College, Wanaparthy'),
    ('autonomous state medical college, civil line, lalitpur', 'Autonomous State Medical College, Lalitpur'),
    ('shanti hospital sector 22', 'Shanti Hospital, Navanagar, Bagalkot'),
    ('dr b c roy multi speciality medical research centre', 'Dr B C Roy Multi Speciality Medical Research Centre, IIT Kharagpur'),
    ('prasad hospitals, pragathi nagar', 'Prasad Hospitals, Pragathi Nagar, Hyderabad'),
    ('graphic era institute of medical sciences', 'Graphic Era Institute of Medical Sciences, Dehradun'),
    ('jagadguru gangadhar mahaswamigalu moorusavirmath', 'JGMM Medical College (JGMMMC), Hubballi'),
    ('mumbai port trust hospital', 'Mumbai Port Trust Hospital, Wadala, Mumbai'),
]


def clean_new_college_name(col_raw, state_str):
    """Build a concise, clean display name for a brand-new institute."""
    col_l = col_raw.lower()
    for sub, pretty in NEW_COLLEGE_NAME_OVERRIDES:
        if sub in col_l:
            return pretty

    s = re.sub(r'\([0-9]{6}\)', '', col_raw).strip()
    parts = [p.strip() for p in s.split(',') if p.strip()]
    if not parts:
        return s[:80]
    p0 = parts[0]
    p0_l = p0.lower()
    # If p0 is generic, try appending city/district from remaining parts
    if any(g in p0_l for g in ['government medical college', 'govt. medical college', 'district headquarter', 'district headquarters', 'general hospital', 'esic hospital', 'autonomous state medical college', 'pabitra mohan pradhan']):
        # Look for known city/district/address part
        loc = ''
        for p in parts[1:5]:
            pl = p.lower()
            if pl in {'na', 'tamil nadu', 'telangana', 'maharashtra', 'odisha', 'andhra pradesh', 'uttar pradesh', 'madhya pradesh'}:
                continue
            if '@' in pl or pl.startswith('goverment') or pl.startswith('government'):
                continue
            if re.fullmatch(r'[0-9\-\s]+', p):
                continue
            loc = p
            break
        if loc:
            name = f"{p0}, {loc}"
        else:
            name = p0
    else:
        name = f"{p0}, {parts[1]}" if len(parts) > 1 and len(p0) < 40 and '@' not in parts[1] else p0
    # Special cleanups for long noisy strings
    name = re.sub(r'\s+', ' ', name).strip(' ,.')
    if len(name) > 95:
        name = name[:95].rsplit(' ', 1)[0]
    return name


def main():
    # 1. Load existing All-India data & dictionaries
    with open(ALL_INDIA_PATH, 'r', encoding='utf-8') as f:
        ai_data = json.load(f)

    with open(os.path.join(PROCESSED_DIR, 'courses.json'), 'r', encoding='utf-8') as f:
        courses_map = {c['id']: c for c in json.load(f)}
    # Add Course 403: Diploma in Bacteriology
    courses_map[403] = {
        'id': 403,
        'name': 'Diploma in Bacteriology',
        'short_name': 'DBACT'
    }

    with open(os.path.join(PROCESSED_DIR, 'quotas.json'), 'r', encoding='utf-8') as f:
        quotas_map = {q['id']: q for q in json.load(f)}

    # Gather all institutes across All-India + state datasets so IDs remain unified
    ai_insts = {}
    for x in ai_data:
        i = x['institute']
        if i['id'] not in ai_insts:
            ai_insts[i['id']] = {
                'id': i['id'],
                'name': i['name'],
                'short_name': i.get('short_name') or i['name'][:35],
                'logo_url': i.get('logo_url'),
                'district': i.get('district'),
                'state': x.get('state')
            }

    all_insts = dict(ai_insts)
    for p in glob.glob(os.path.join(PROCESSED_DIR, '*', 'institutes.json')):
        with open(p, 'r', encoding='utf-8') as f:
            for i in json.load(f):
                if i['id'] not in all_insts:
                    all_insts[i['id']] = i

    # Determine safe starting IDs globally
    max_opt_id = 0
    for p in [ALL_INDIA_PATH] + glob.glob(os.path.join(RAW_DIR, '*.json')):
        with open(p, 'r', encoding='utf-8') as f:
            d = json.load(f)
        if isinstance(d, list) and d and isinstance(d[0], dict) and 'id' in d[0]:
            m = max(x['id'] for x in d)
            if m > max_opt_id:
                max_opt_id = m
    next_opt_id = max_opt_id + 100

    next_inst_id = max(all_insts.keys()) + 1
    print(f"Starting new options at {next_opt_id}, new institutes at {next_inst_id}")

    # Build lookup index for existing All-India choices & sample metadata per institute
    existing_keys = set()
    triplet_to_opt = {}
    inst_sample = {}
    inst_quota_sample = {}

    for x in ai_data:
        iid = x['institute']['id']
        cid = x['course']['id']
        qid = x['quota']['id']
        cat = x['category']
        couns_id = x.get('counselling', {}).get('id', 1)
        existing_keys.add((iid, cid, qid, cat, couns_id))

        triplet = (iid, cid, qid)
        if triplet not in triplet_to_opt or cat == 'GEN':
            triplet_to_opt[triplet] = x['id']
        if iid not in inst_sample:
            inst_sample[iid] = x
        if (iid, qid) not in inst_quota_sample:
            inst_quota_sample[(iid, qid)] = x

    # Pre-index existing institutes for fuzzy matching
    inst_entries = []
    for iid, i in all_insts.items():
        st = norm_state(i.get('state'))
        base_no_prev = re.sub(r'\(Prev\.[^)]*\)', '', i['name'], flags=re.I)
        bparts = [p.strip() for p in base_no_prev.split(',') if p.strip()]
        ip1 = norm_str(bparts[0]) if bparts else ''
        ip12 = norm_str(', '.join(bparts[:2])) if len(bparts) >= 2 else ip1
        inorm = norm_str(base_no_prev)
        itoks = sig_tokens(base_no_prev)
        if st:
            itoks = itoks - set(norm_str(i.get('state')).split())
        pins = set(re.findall(r'\b([1-9][0-9]{5})\b', i['name']))
        inst_entries.append((i, st, ip1, ip12, inorm, itoks, pins, iid in ai_insts))

    college_cache = {}
    new_institutes = {}

    def resolve_institute(csv_state, csv_col):
        cache_key = (csv_state, csv_col)
        if cache_key in college_cache:
            return college_cache[cache_key]

        nst = norm_state(csv_state)
        col_l = csv_col.lower()

        # 1. Explicit alias check
        for req_st, sub, tid in EXPLICIT_ALIASES:
            if (not req_st or req_st == nst) and sub in col_l:
                inst = all_insts[tid]
                college_cache[cache_key] = inst
                return inst

        # 2. High-precision name + location match
        parts = [p.strip() for p in csv_col.split(',') if p.strip()]
        cp1 = norm_str(parts[0]) if parts else ''
        cp12 = norm_str(', '.join(parts[:2])) if len(parts) >= 2 else cp1
        cnorm = norm_str(csv_col)
        ctoks = sig_tokens(csv_col)
        if nst:
            ctoks = ctoks - set(norm_str(csv_state).split())
        cpins = set(re.findall(r'\b([1-9][0-9]{5})\b', csv_col))

        best = None
        best_score = 0
        for i, ist, ip1, ip12, inorm, itoks, ipins, in_ai in inst_entries:
            if ist and nst and ist != nst and ist not in nst and nst not in ist:
                continue
            if not ist:
                if ip1 in GENERIC_BASE_NAMES or cp1 in GENERIC_BASE_NAMES:
                    continue
                if cp1 != ip1 and SequenceMatcher(None, cp1, ip1).ratio() < 0.92:
                    continue

            score = 0
            ip_is_gen = ip1 in GENERIC_BASE_NAMES
            cp_is_gen = cp1 in GENERIC_BASE_NAMES
            if ip_is_gen != cp_is_gen:
                continue

            if not ip_is_gen:
                r1 = SequenceMatcher(None, cp1, ip1).ratio()
                if cp1 == ip1 and cp1:
                    score = 100
                elif r1 >= 0.90:
                    score = 90 + r1 * 10
                elif itoks and ctoks:
                    overlap = len(itoks & ctoks)
                    if overlap >= 2 or (overlap == 1 and len(itoks) == 1 and SequenceMatcher(None, cp12, ip12).ratio() >= 0.85):
                        rec = overlap / len(itoks)
                        if rec >= 0.85 and (cpins & ipins or SequenceMatcher(None, cp12, ip12).ratio() >= 0.82):
                            score = 88 + rec * 10
            else:
                if not itoks:
                    continue
                overlap = len(itoks & ctoks)
                rec = overlap / len(itoks)
                r12 = SequenceMatcher(None, cp12, ip12).ratio()
                if inorm and inorm in cnorm and rec == 1.0:
                    score = 98
                elif rec == 1.0 and overlap >= 1 and (r12 >= 0.85 or (cpins & ipins)):
                    score = 92 + r12 * 5
                elif r12 >= 0.90:
                    score = 90 + r12 * 5

            if score > 0:
                if ist == nst:
                    score += 1.0
                if in_ai:
                    score += 0.5
                if score > best_score:
                    best_score = score
                    best = i

        if best and best_score >= 88:
            college_cache[cache_key] = best
            return best

        # 3. Create new institute
        nonlocal next_inst_id
        clean_name = clean_new_college_name(csv_col, csv_state)
        st_clean = title_state(csv_state)
        # Check if another raw spelling of this newly created institute already was created
        for existing_new in new_institutes.values():
            if existing_new['state'] == st_clean and norm_str(existing_new['name']) == norm_str(clean_name):
                college_cache[cache_key] = existing_new
                return existing_new

        iid = next_inst_id
        next_inst_id += 1
        new_inst = {
            'id': iid,
            'name': clean_name,
            'short_name': clean_name[:35],
            'state': st_clean,
            'district': None,
            'logo_url': None
        }
        new_institutes[iid] = new_inst
        all_insts[iid] = new_inst
        college_cache[cache_key] = new_inst
        return new_inst

    def map_quota_id(q_str, course_id):
        q = (q_str or '').strip()
        if q == 'All India': return 1
        if q == 'Self-Financed Merit Seat': return 2
        if q == 'Muslim Minority Quota': return 3
        if q == 'Jain Minority Quota': return 4
        if q == 'Non-Resident Indian': return 5
        if q == 'Delhi University Quota': return 6
        if q == 'IP University Quota': return 7
        if q == 'Banaras Hindu University': return 8
        if q == 'Aligarh Muslim University': return 9
        if q == 'DNB Quota':
            if course_id in {146, 147, 148, 149, 150, 151, 152, 153, 402}:
                return 146
            return 145
        if q == 'Armed Forces Medical':
            if (77 <= course_id <= 108) or course_id in {155, 259}:
                return 511
            return 510
        raise ValueError(f"Unknown quota: {q}")

    def get_source_type(quota_id):
        if quota_id in DEEMED_QUOTA_IDS:
            return 'DEEMED'
        if quota_id in {145, 146}:
            return 'DNB'
        if quota_id == 511:
            return 'AFMS-DNB'
        if quota_id == 510:
            return 'AFMS'
        if quota_id in {6, 7, 8, 9}:
            return 'CENTRAL_INTERNAL'
        return 'AIQ'

    # 2. Read CSV & aggregate by (instituteId, courseId, quotaId)
    with open(CSV_PATH, 'r', encoding='utf-8-sig') as f:
        csv_rows = list(csv.DictReader(f))

    agg = {}
    total_csv_seats = 0

    for row in csv_rows:
        seats = int(row['seats'])
        if seats <= 0:
            continue
        total_csv_seats += seats

        course_id = map_course_id(row['course'])
        if not course_id or course_id not in courses_map:
            raise ValueError(f"Unmapped course: {row['course']}")

        quota_id = map_quota_id(row['quota'], course_id)
        inst = resolve_institute(row['state'], row['college'])
        inst_id = inst['id']

        cat_raw = row['category'].strip()
        if cat_raw not in CATEGORY_MAP:
            raise ValueError(f"Unknown category: {cat_raw}")
        cat_id_str, cat_name = CATEGORY_MAP[cat_raw]

        m_code = re.search(r'\(([0-9]{6})\)', row['college'])
        inst_code = m_code.group(1) if m_code else ''

        triplet = (inst_id, course_id, quota_id)
        if triplet not in agg:
            agg[triplet] = {
                'inst': inst,
                'course_id': course_id,
                'quota_id': quota_id,
                'inst_code': inst_code,
                'inst_name_raw': row['college'].strip(),
                'program_raw': row['course'].strip(),
                'cat_seats': defaultdict(int),
                'cats_seen': set(),
            }
        else:
            if inst_code and not agg[triplet]['inst_code']:
                agg[triplet]['inst_code'] = inst_code

        agg[triplet]['cat_seats'][cat_id_str] += seats
        agg[triplet]['cats_seen'].add(cat_name)

    print(f"CSV rows parsed: {len(csv_rows)}, Total CSV seats: {total_csv_seats}")
    print(f"Aggregated (institute, course, quota) entries: {len(agg)}")
    print(f"New institutes created: {len(new_institutes)}")

    # 3. Create missing choices in All-India.json and build seat-matrix records
    mcc_sm_records = []
    new_choices_count = 0

    for triplet, info in sorted(agg.items()):
        inst = info['inst']
        inst_id = inst['id']
        course_id = info['course_id']
        quota_id = info['quota_id']
        course_obj = courses_map[course_id]
        quota_obj = quotas_map[quota_id]

        # Ensure all observed categories exist as choices in All-India.json
        for cat_name in sorted(info['cats_seen']):
            key = (inst_id, course_id, quota_id, cat_name, 1)
            if key not in existing_keys:
                new_opt_id = next_opt_id
                next_opt_id += 1
                existing_keys.add(key)

                if triplet not in triplet_to_opt or cat_name == 'GEN':
                    triplet_to_opt[triplet] = new_opt_id

                sample = inst_quota_sample.get((inst_id, quota_id)) or inst_sample.get(inst_id)
                st_val = inst.get('state') or (sample.get('state') if sample else None)

                new_choice = {
                    'id': new_opt_id,
                    'state': st_val,
                    'institute': {
                        'id': inst['id'],
                        'name': inst['name'],
                        'short_name': inst.get('short_name') or inst['name'][:35],
                        'logo_url': inst.get('logo_url'),
                        'district': inst.get('district')
                    },
                    'course': {
                        'id': course_obj['id'],
                        'name': course_obj['name'],
                        'short_name': course_obj['short_name']
                    },
                    'quota': {
                        'id': quota_obj['id'],
                        'name': quota_obj['name'],
                        'short_name': quota_obj['short_name'],
                        'tooltip_content': None,
                        'tooltip_content_html': None,
                        'master_quota': quota_obj['master_quota']
                    },
                    'category': cat_name,
                    'counselling': {
                        'id': 1,
                        'name': 'All India Counseling - PG Medical',
                        'short_name': 'All India PG'
                    },
                    'fee_id': sample.get('fee_id') if sample else None,
                    'fee': sample.get('fee') if sample else None,
                    'stipend_year_1': sample.get('stipend_year_1') if sample else None,
                    'bond_years': sample.get('bond_years') if sample else None,
                    'bond_penalty': sample.get('bond_penalty') if sample else None,
                    'beds': sample.get('beds') if sample else None,
                    'choice_list_count': 0
                }
                ai_data.append(new_choice)
                new_choices_count += 1

        opt_id = triplet_to_opt.get(triplet)
        cat_seats_dict = {k: v for k, v in sorted(info['cat_seats'].items(), key=lambda kv: int(kv[0]))}
        total_seats = sum(cat_seats_dict.values())

        mcc_sm_records.append({
            'optionId': opt_id,
            'instituteId': inst_id,
            'courseId': course_id,
            'quotaId': quota_id,
            'instituteCode': info['inst_code'],
            'instituteName': info['inst_name_raw'],
            'programRaw': info['program_raw'],
            'totalSeats': total_seats,
            'categorySeats': cat_seats_dict,
            'year': 2026,
            'round': 3,
            'sourceType': get_source_type(quota_id),
            'source': 'MCC Counselling'
        })

    # Verify total seats reconciliation
    total_out_seats = sum(r['totalSeats'] for r in mcc_sm_records)
    assert total_out_seats == total_csv_seats, f"Seat mismatch! CSV={total_csv_seats}, Out={total_out_seats}"

    print(f"New choices added to All-India.json: {new_choices_count}")
    print(f"Total All-India choices: {len(ai_data)}")
    print(f"MCC R3 seat matrix records created: {len(mcc_sm_records)} ({total_out_seats} seats)")

    # 4. Write All-India.json (both locations)
    save_json(ALL_INDIA_PATH, ai_data, indent=2)
    save_json(RAW_ALL_INDIA_PATH, ai_data, indent=2)

    # 5. Write data/processed/All-India/seat-matrix-2026.json
    save_json(AI_SM_PATH, mcc_sm_records, indent=2)

    # 6. Merge into master data/processed/seat-matrix-2026.json (preserving state matrices)
    with open(MASTER_SM_PATH, 'r', encoding='utf-8') as f:
        existing_master = json.load(f)
    filtered_master = [r for r in existing_master if r.get('source') != 'MCC Counselling']
    updated_master = filtered_master + mcc_sm_records
    save_json(MASTER_SM_PATH, updated_master, indent=2)

    print(f"Master seat-matrix-2026.json updated: {len(updated_master)} total records (Previous: {len(filtered_master)}, MCC R3: {len(mcc_sm_records)})")

    if new_institutes:
        print("\nNew Institutes Created:")
        for iid, ni in sorted(new_institutes.items()):
            print(f"  {iid}: {ni['name']} ({ni['state']})")


if __name__ == '__main__':
    main()
