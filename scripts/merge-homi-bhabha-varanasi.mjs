import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { execFileSync } from 'child_process';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '..');

const BACKUP_DIR = path.join(ROOT_DIR, 'data', 'backups', 'pre_homi_bhabha_varanasi_merge');
if (!fs.existsSync(BACKUP_DIR)) {
    fs.mkdirSync(BACKUP_DIR, { recursive: true });
}

const CANONICAL_INST = {
    id: 1942,
    name: 'Homi Bhabha Cancer Hospital, Varanasi, Uttar Pradesh',
    short_name: 'Homi Bhabha CancHosp, Varanasi',
    logo_url: null,
    district: null
};

function backupFile(filePath, backupName) {
    if (fs.existsSync(filePath)) {
        const dest = path.join(BACKUP_DIR, backupName);
        fs.copyFileSync(filePath, dest);
        console.log(`Backed up ${filePath} -> ${dest}`);
    }
}

function mergeIntoCanonical(records) {
    // 1. Index existing choices on 1942 by (courseId, quotaId, category)
    const byKey1942 = new Map();
    for (const r of records) {
        if (r.institute?.id === 1942) {
            const key = `${r.course?.id}|${r.quota?.id}|${r.category}`;
            byKey1942.set(key, r);
        }
    }

    let mergedCutoffsCount = 0;
    let repointedCount = 0;
    const removedIds = new Set();

    // 2. Merge cutoffs for overlapping (course, quota, category) and mark duplicates for removal
    for (const r of records) {
        if (r.institute?.id !== 3135) continue;
        const key = `${r.course?.id}|${r.quota?.id}|${r.category}`;
        if (byKey1942.has(key)) {
            const target = byKey1942.get(key);
            for (const field of Object.keys(r)) {
                if (field.startsWith('cr_') && r[field] && !target[field]) {
                    target[field] = r[field];
                    mergedCutoffsCount++;
                }
            }
            removedIds.add(r.id);
        } else {
            r.institute = { ...CANONICAL_INST };
            repointedCount++;
        }
    }

    const updated = records.filter(r => !removedIds.has(r.id));
    return {
        updated,
        mergedCutoffsCount,
        repointedCount,
        removedCount: removedIds.size
    };
}

const aiPaths = [
    path.join(ROOT_DIR, 'data', 'raw', 'All-India.json'),
    path.join(ROOT_DIR, 'data', 'All-India.json')
];

for (const aiPath of aiPaths) {
    const label = aiPath.includes('/raw/') ? 'raw_All-India.json' : 'All-India.json';
    backupFile(aiPath, label);
    const records = JSON.parse(fs.readFileSync(aiPath, 'utf8'));
    const { updated, mergedCutoffsCount, repointedCount, removedCount } = mergeIntoCanonical(records);
    fs.writeFileSync(aiPath, JSON.stringify(updated, null, 2), 'utf8');
    console.log(`${aiPath}: merged ${mergedCutoffsCount} cutoff fields, repointed ${repointedCount} options to 1942, removed ${removedCount} duplicate options. Total: ${updated.length}`);
}

console.log('\nRunning preprocess.js to rebuild processed All-India & root datasets...');
execFileSync(process.execPath, [path.join(ROOT_DIR, 'scripts', 'preprocess.js')], {
    stdio: 'inherit',
    cwd: ROOT_DIR
});
