
<template>
    <div class="main-content">

        <div class="available-treks-header">
            <div>
                <h2 class="dashboard-heading">
                    Available Treks
                </h2>
        
                <div class="dashboard-text">
                    Discover your next adventure and find a trek that matches your interests.
                </div>
            </div>
        
            <router-link
                to="/trekker/my-bookings"
                class="trek-history-button"
            >
                <i class="bi bi-calendar-check"></i>
                My Bookings
            </router-link>
        </div>

        <div class="trek-filters">

            <!-- Duration Filter -->
            <div class="filter-group">
                <label for="duration-filter">
                    Duration
                </label>

                <select
                    id="duration-filter"
                    v-model="selectedDuration"
                >
                    <option value="">All Durations</option>
                    <option value="1">1 Day</option>
                    <option value="2">2 Days</option>
                    <option value="3">3 Days</option>
                    <option value="4">4 Days</option>
                    <option value="5">5 Days</option>
                    <option value="6">6 Days</option>
                    <option value="7">7 Days</option>
                </select>
            </div>

            <!-- Location Filter -->
            <div class="filter-group">
                <label for="location-filter">
                    Location
                </label>

                <select
                    id="location-filter"
                    v-model="selectedLocation"
                >
                    <option value="">
                        All Locations
                    </option>

                    <option
                        v-for="location in locations"
                        :key="location"
                        :value="location"
                    >
                        {{ location }}
                    </option>
                </select>
            </div>

            <!-- Difficulty Filter -->
            <div class="filter-group">
                <label for="difficulty-filter">
                    Difficulty
                </label>

                <select
                    id="difficulty-filter"
                    v-model="selectedDifficulty"
                >
                    <option value="">
                        All Difficulties
                    </option>

                    <option value="easy">Easy</option>
                    <option value="moderate">Moderate</option>
                    <option value="hard">Hard</option>
                </select>
            </div>

            <button
                class="clear-filters-btn"
                @click="clearFilters"
                :disabled="!selectedDuration && !selectedLocation && !selectedDifficulty"
            >
                Clear Filters
            </button>

        </div>

        <div v-if="loading" class="no-data">
            Loading available treks...
        </div>

        <div v-else-if="error" class="no-data">
            {{ error }}
            <button class="retry-btn" @click="fetchTreks">
                Try Again
            </button>
        </div>

        <div v-else-if="!treks.length" class="no-data">

            <template v-if="!selectedDuration && !selectedLocation && !selectedDifficulty">
                <h3>No Treks Available Right Now</h3>
                <p>
                    There are currently no upcoming treks open for registration.
                    Please check back later for new adventures!
                </p>
            </template>
        
            <template v-else>
                <h3>No Matching Treks Found</h3>
                <p>
                    No treks match your selected filters.
                    Try adjusting or clearing your filters to explore other treks.
                </p>
            </template>
        
        </div>

        <div v-else class="trek-card-container">

            <div
                v-for="trek in treks"
                :key="trek.id"
                class="trek-card"
            >

                <img
                    :src="trekImages[(trek.id - 1) % trekImages.length]"
                    :alt="trek.name"
                    class="trek-card-image"
                >

                <!-- Trek Status and Tags -->
                <div class="trek-card-status">

                    <div class="trek-card-tags trek-card-uppercase">

                        <span class="text-color-white two-gradient-background">
                            Open
                        </span>

                        <span class="background-support-gradient text-color-white">
                            {{ trek.difficulty }}
                        </span>

                        <span class="trek-card-duration">
                            {{ trek.duration_days }} Days
                        </span>

                    </div>

                    <span class="trek-card-booking-status">

                        <span
                            v-if="trek.remaining_slots > 0"
                            class="text-color-green-strong background-green-light"
                        >
                            • Open for bookings
                        </span>

                        <span
                            v-else
                            class="text-color-red-strong background-red-light"
                        >
                            • Fully Booked
                        </span>

                    </span>

                </div>

                <!-- Trek Information -->
                <div class="trek-card-content">

                    <h3 class="dashboard-heading">
                        {{ trek.name }}
                    </h3>

                    <div class="dashboard-text">
                        {{ trek.description }}
                    </div>

                </div>

                <!-- Trek Details -->
                <div class="trek-card-details">

                    <div class="trek-detail-row">
                        <span>
                            <strong>Location:</strong> {{ trek.location }}
                        </span>

                        <span>
                            <strong>Staff:</strong>
                            {{ trek.assigned_staff_name || 'Not assigned' }}
                        </span>
                    </div>

                    <div class="trek-detail-row">
                        <span>
                            <strong>Dates:</strong>
                            {{ formatDate(trek.start_date) }} -
                            {{ formatDate(trek.end_date) }}
                        </span>

                        <span>
                            <strong>Slots Left:</strong>
                            {{ trek.remaining_slots }}
                        </span>
                    </div>

                </div>

                <!-- Actions -->
                <div class="trek-card-buttons">

                    <router-link
                        :to="`/trekker/trek/${trek.id}`"
                        class="view-button"
                    >
                        View Details →
                    </router-link>

                </div>

            </div>

        </div>

    </div>
</template>


<script setup>
import { ref, watch, onMounted, onBeforeUnmount } from 'vue'

import image1 from '../../assets/1.svg'
import image2 from '../../assets/2.svg'
import image3 from '../../assets/3.svg'

const trekImages = [
    image1,
    image2,
    image3
]

const treks = ref([])
const locations = ref([])

const selectedDuration = ref('')
const selectedLocation = ref('')
const selectedDifficulty = ref('')

const loading = ref(false)
const error = ref('')

let activeRequest = 0
let filterTimeout = null

const formatDate = (dateString) => {
    if (!dateString) return 'N/A'

    const date = new Date(`${dateString}T00:00:00`)

    if (isNaN(date.getTime())) return dateString

    return date.toLocaleDateString('en-IN', {
        day: '2-digit',
        month: 'short',
        year: 'numeric'
    })
}

const fetchTreks = async () => {

    const requestId = ++activeRequest

    loading.value = true
    error.value = ''

    try {
        const params = new URLSearchParams()

        if (selectedDuration.value) {
            params.append('duration', selectedDuration.value)
        }

        if (selectedLocation.value) {
            params.append('location', selectedLocation.value)
        }

        if (selectedDifficulty.value) {
            params.append('difficulty', selectedDifficulty.value)
        }

        const response = await fetch(
            `/api/user/available-treks?${params.toString()}`,
            {
                method: 'GET',
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.error || 'Failed to fetch available treks.'
            )
        }

        if (requestId === activeRequest) {
            treks.value = data.treks || []
            locations.value = data.locations || []
        }

    } catch (err) {

        if (requestId === activeRequest) {
            console.error('Available Treks Error:', err)
            error.value = err.message
        }

    } finally {

        if (requestId === activeRequest) {
            loading.value = false
        }

    }
}

const clearFilters = () => {
    selectedDuration.value = ''
    selectedLocation.value = ''
    selectedDifficulty.value = ''
}

watch(
    [selectedDuration, selectedLocation, selectedDifficulty],
    () => {
        clearTimeout(filterTimeout)

        filterTimeout = setTimeout(() => {
            fetchTreks()
        }, 300)
    }
)

onMounted(() => {
    fetchTreks()
})

onBeforeUnmount(() => {
    clearTimeout(filterTimeout)
    activeRequest++
})

</script>

<style scoped>
.main-content {
    margin: 1rem;
    min-width: 0;
}

.available-treks-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1.5rem;
    margin-bottom: 2rem;
    margin-left: 1rem;
}

.trek-filters {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr)) auto;
    align-items: end;
    gap: 1.5rem;
    padding: 1.5rem;
    margin-bottom: 2rem;
    background: rgba(255, 255, 255, 0.65);
    border-radius: 1.5rem;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
}

.filter-group {
    display: flex;
    flex-direction: column;
    gap: 0.6rem;
    min-width: 0;
}

.filter-group label {
    color: var(--primary1);
    font-size: 14px;
    font-weight: 600;
}

.filter-group input,
.filter-group select {
    width: 100%;
    box-sizing: border-box;
    height: 44px;
    padding: 0 12px;
    border: none;
    border-bottom: 1.5px solid var(--primary4);
    border-radius: 8px 8px 0 0;
    background: rgba(255, 255, 255, 0.7);
    color: var(--text-primary2);
    font-family: inherit;
    font-size: 14px;
    outline: none;
    transition: 0.2s ease;
}

.filter-group input:focus,
.filter-group select:focus {
    border-bottom: 2px solid var(--primary2);
    background: white;
}

.clear-filters-btn {
    height: 44px;
    padding: 0 1.25rem;
    border: none;
    border-radius: 2rem;
    background: linear-gradient(
        90deg,
        var(--support3),
        var(--primary3)
    );
    color: white;
    font-family: inherit;
    font-weight: 600;
    cursor: pointer;
    transition: transform 0.2s ease;
}

.clear-filters-btn:hover:not(:disabled) {
    transform: translateY(-2px);
}

.clear-filters-btn:disabled {
    opacity: 0.45;
    cursor: not-allowed;
    pointer-events: none;
}

.trek-card-container {
    margin-top: 1.5rem;
    display: flex;
    flex-direction: column;
    gap: 2rem;
}

.trek-card {
    display: grid;
    grid-template-columns: 25% 55% 20%;
    grid-template-rows: auto auto auto;
    width: 100%;
    min-width: 0;
    min-height: 290px;
    border: 1.5px solid transparent;
    overflow: hidden;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
    border-radius: 1.5rem;
    background-color: white;
    transition: all 0.25s ease;
}

.trek-card:hover {
    transform: translateY(-2px);
    border-color: var(--support3);
}

.trek-card:hover .dashboard-heading {
    color: var(--support3);
}

.trek-card-image {
    grid-column: 1;
    grid-row: 1 / -1;
    width: 100%;
    height: 100%;
    min-height: 290px;
    object-fit: cover;
    background: var(--bg3);
}

.trek-card-status {
    grid-column: 2;
    grid-row: 1;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    padding: 1.5rem 1.5rem 0.75rem;
    min-width: 0;
}

.trek-card-tags {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
}

.trek-card-tags span {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 5px 15px;
    border-radius: 20px;
    font-size: 14px;
    font-weight: 600;
}

.trek-card-uppercase {
    text-transform: uppercase;
}

.trek-card-uppercase span {
    letter-spacing: 2px;
}

.trek-card-duration {
    color: var(--support1);
    background-color: var(--bg3);
}

.trek-card-booking-status {
    max-width: 100%;
    font-size: 12px;
    font-weight: 600;
}

.trek-card-booking-status span {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 5px 12px;
    border-radius: 20px;
}

.trek-card-content {
    grid-column: 2;
    grid-row: 2;
    min-width: 0;
    padding: 0 1.5rem;
}

.trek-card-content h3 {
    margin: 0 0 0.5rem;
    font-size: 22px;
}

.trek-card-content .dashboard-text {
    font-size: 14px;
    line-height: 1.6;
    overflow-wrap: anywhere;
}

.trek-card-details {
    grid-column: 2;
    grid-row: 3;
    display: flex;
    flex-direction: column;
    gap: 1rem;
    min-width: 0;
    padding: 1rem 1.5rem 1.5rem;
    color: var(--text-primary4);
    font-size: 13px;
}

.trek-detail-row {
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 1rem;
    width: 100%;
}

.trek-detail-row span {
    line-height: 1.6;
    overflow-wrap: anywhere;
}

.trek-detail-row strong {
    color: var(--primary1);
}

.trek-card-buttons {
    grid-column: 3;
    grid-row: 1 / -1;
    border-left: 1px solid rgba(0, 0, 0, 0.1);
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    padding: 1.5rem;
    min-width: 0;
}

.view-button,
.trek-history-button {
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    box-sizing: border-box;
    font-family: inherit;
    font-weight: 600;
    text-decoration: none;
    cursor: pointer;
    transition: 0.2s ease;
}

.view-button {
    width: 100%;
    padding: 10px;
    border: none;
    border-radius: 20px;
    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--primary4)
    );
    color: white;
    font-size: 14px;
}

.trek-history-button {
    gap: 8px;
    padding: 10px 20px;
    border-radius: 20px;
    color: white;
    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--primary4)
    );
    white-space: nowrap;
    flex-shrink: 0;
}

.view-button:hover,
.trek-history-button:hover {
    transform: translateY(-2px);
}

.no-data {
    margin-top: 1rem;
    padding: 2.5rem 1.25rem;
    text-align: center;
    color: var(--text-primary4);
}

.no-data h3 {
    color: var(--primary1);
}

.no-data p {
    margin-bottom: 1rem;
}

.retry-btn {
    display: block;
    margin: 1rem auto 0;
    padding: 0.7rem 1.5rem;
    border: none;
    border-radius: 2rem;
    background: linear-gradient(
        90deg,
        var(--primary3),
        var(--support3)
    );
    color: white;
    font-family: inherit;
    font-weight: 600;
    cursor: pointer;
}

@media (max-width: 1100px) {
    .trek-filters {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

@media (max-width: 900px) {
    .trek-card {
        grid-template-columns: minmax(0, 1fr) 210px;
        grid-template-rows: 220px auto auto auto;
    }

    .trek-card-image {
        grid-column: 1 / -1;
        grid-row: 1;
        width: 100%;
        height: 220px;
        min-height: 0;
    }

    .trek-card-status {
        grid-column: 1;
        grid-row: 2;
        padding: 1.25rem 1.5rem 0.75rem;
    }

    .trek-card-content {
        grid-column: 1;
        grid-row: 3;
    }

    .trek-card-details {
        grid-column: 1;
        grid-row: 4;
        padding: 1rem 1.5rem;
    }

    .trek-card-buttons {
        grid-column: 2;
        grid-row: 2 / 5;
        border-left: 1px solid rgba(0, 0, 0, 0.1);
        border-top: none;
        padding: 1.5rem 1rem;
    }
}

@media (max-width: 650px) {
    .main-content {
        margin: 0.75rem;
    }

    .available-treks-header {
        margin-left: 0;
        flex-direction: column;
    }

    .trek-filters {
        grid-template-columns: 1fr;
        padding: 1rem;
    }

    .trek-card {
        grid-template-columns: minmax(0, 1fr);
        grid-template-rows: auto auto auto auto auto;
    }

    .trek-card-image {
        grid-column: 1;
        grid-row: 1;
        width: 100%;
        height: 210px;
    }

    .trek-card-status {
        grid-column: 1;
        grid-row: 2;
        justify-content: flex-start;
        padding: 1rem 1rem 0.75rem;
    }

    .trek-card-tags {
        gap: 6px;
    }

    .trek-card-tags span {
        font-size: 11px;
        letter-spacing: 1px;
        padding: 5px 10px;
    }

    .trek-card-content {
        grid-column: 1;
        grid-row: 3;
        padding: 0 1rem;
    }

    .trek-card-details {
        grid-column: 1;
        grid-row: 4;
        padding: 1rem;
    }

    .trek-detail-row {
        flex-direction: column;
        gap: 8px;
    }

    .trek-card-buttons {
        grid-column: 1;
        grid-row: 5;
        border-left: none;
        border-top: 1px solid rgba(0, 0, 0, 0.1);
        padding: 1rem;
    }

    .view-button {
        width: 100%;
        font-size: 13px;
        padding: 10px 6px;
    }
}

@media (max-width: 380px) {
    .trek-card-status {
        align-items: flex-start;
        flex-direction: column;
    }
}


</style>