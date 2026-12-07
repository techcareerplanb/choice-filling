export class SeatMatrixProvider {
    static dataIndex = new Map();
    static isInitialized = false;

    /**
     * Initializes the provider with seat matrix data
     * @param {Array} seatData - Array of parsed seat matrix records
     */
    static initialize(seatData) {
        if (!seatData || !Array.isArray(seatData)) return;
        
        for (const record of seatData) {
            // Composite key for O(1) lookup, ignoring round
            const key = `${record.instituteId}_${record.courseId}_${record.quotaId}_${record.year}`;
            this.dataIndex.set(key, record);
        }
        
        this.isInitialized = true;
    }

    /**
     * Retrieves seat matrix data for a specific option.
     */
    static getSeats({ instituteId, courseId, quotaId, categoryId, year, allowFallback = true }) {
        if (!this.isInitialized) {
            return {
                status: 'UNAVAILABLE',
                availableSeats: null,
                notes: 'Seat matrix data not initialized.'
            };
        }

        const key = `${instituteId}_${courseId}_${quotaId}_${year}`;
        let record = this.dataIndex.get(key);

        // Fallback: If not found for requested year and fallback is allowed, check 2026, then 2025
        if (!record && allowFallback) {
            const fallbackYear = (year === 2026) ? 2025 : 2026;
            record = this.dataIndex.get(`${instituteId}_${courseId}_${quotaId}_${fallbackYear}`);
        }

        if (!record) {
            return {
                status: 'UNAVAILABLE',
                totalSeats: null,
                categorySeats: null,
                sourceType: null,
                source: null,
                notes: `Data Unavailable: Seat matrix not officially published for this specific institute, course, and quota for ${year}.`
            };
        }

        let catSeats = 0;
        if (categoryId === null || categoryId === undefined) {
            catSeats = record.totalSeats; // Fallback to total seats if no category selected
        } else {
            catSeats = (record.categorySeats && record.categorySeats[String(categoryId)] !== undefined)
                ? record.categorySeats[String(categoryId)]
                : 0;
        }

        return {
            status: 'AVAILABLE',
            totalSeats: record.totalSeats,
            categorySeats: catSeats,
            sourceType: record.sourceType || 'State Quota',
            source: record.source || 'MCC',
            instituteCode: record.instituteCode || null,
            year: record.year,
            round: record.round || 1,
            notes: null
        };
    }
}
