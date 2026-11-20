<template>
    <div class="main-content">

        <!-- HEADER -->
        <div class="dashboard-header">
            <div>
                <h2 class="dashboard-heading">
                    Welcome {{ user.name }}!
                </h2>

                <div class="dashboard-text">
                    Explore your next adventure and keep track of your trekking journeys.
                </div>
            </div>
        </div>


        <div v-if="!loading && !error" class="summary-cards">

            <router-link
                to="/trekker/my-bookings"
                class="summary-card"
            >
                <div class="summary-card-icon booking-icon">
                    <i class="bi bi-calendar-check"></i>
                </div>

                <div class="summary-card-content">
                    <span class="summary-card-label">
                        Active Bookings
                    </span>

                    <h3>{{ summary.active_bookings_count }}</h3>

                    <span class="summary-card-description">
                        Open and closed registrations
                    </span>
                </div>
            </router-link>


            <router-link
                to="/trekker/available-treks"
                class="summary-card"
            >
                <div class="summary-card-icon available-icon">
                    <i class="bi bi-compass"></i>
                </div>

                <div class="summary-card-content">
                    <span class="summary-card-label">
                        Available Treks
                    </span>

                    <h3>{{ summary.available_treks_count }}</h3>

                    <span class="summary-card-description">
                        Explore new adventures
                    </span>
                </div>
            </router-link>


            <router-link
                to="/trekker/trek-history"
                class="summary-card"
            >
                <div class="summary-card-icon completed-icon">
                    <i class="bi bi-check-circle"></i>
                </div>

                <div class="summary-card-content">
                    <span class="summary-card-label">
                        Completed Treks
                    </span>

                    <h3>{{ summary.completed_treks_count }}</h3>

                    <span class="summary-card-description">
                        View your trek history
                    </span>
                </div>
            </router-link>


            <div class="summary-card total-days-card">
                <div class="summary-card-icon days-icon">
                    <i class="bi bi-footprints"></i>
                </div>

                <div class="summary-card-content">
                    <span class="summary-card-label">
                        Total Trek Days
                    </span>

                    <h3>{{ summary.total_trek_days }}</h3>

                    <span class="summary-card-description">
                        Days spent exploring
                    </span>
                </div>
            </div>

        </div>


        <!-- LOADING -->
        <div v-if="loading" class="no-data">
            <div class="spinner-border"></div>
            <p>Loading your dashboard...</p>
        </div>


        <!-- ERROR -->
        <div v-else-if="error" class="no-data">
            <h3>Unable to Load Dashboard</h3>
            <p>{{ error }}</p>

            <button
                class="retry-btn"
                @click="fetchDashboard"
            >
                Try Again
            </button>
        </div>


        <!-- DASHBOARD TREK SECTIONS -->
        <div v-else class="dashboard-treks-section">

            <!-- HIDDEN INPUTS -->
            <div class="hidden-inputs">

                <button
                    type="button"
                    class="hidden-input"
                    :class="{ active: activeTab === 'available' }"
                    :aria-pressed="activeTab === 'available'"
                    @click="activeTab = 'available'"
                >
                    Available Treks ({{ summary.available_treks_count }})
                </button>

                <button
                    type="button"
                    class="hidden-input"
                    :class="{ active: activeTab === 'booked' }"
                    :aria-pressed="activeTab === 'booked'"
                    @click="activeTab = 'booked'"
                >
                    My Bookings ({{ summary.active_bookings_count }})
                </button>

            </div>


            <!-- AVAILABLE TREKS -->
            <section v-if="activeTab === 'available'">

                <div class="trek-section-header">

                    <div>
                        <h3 class="dashboard-heading">
                            Available Treks
                        </h3>

                        <div class="dashboard-text">
                            Discover your next adventure.
                        </div>
                    </div>

                    <router-link
                        to="/trekker/available-treks"
                        class="trek-history-button"
                    >
                        View All Treks →
                    </router-link>

                </div>


                <div v-if="!upcomingTreks.length" class="no-data">
                    <i class="bi bi-compass empty-icon"></i>

                    <h3>No Available Treks</h3>

                    <p>
                        There are currently no new treks available for booking.
                        Please check back later!
                    </p>
                </div>


                <div v-else class="trek-card-container">

                    <div
                        v-for="trek in upcomingTreks"
                        :key="trek.id"
                        class="trek-card"
                    >

                        <img
                            :src="trekImages[(trek.id - 1) % trekImages.length]"
                            :alt="trek.name"
                            class="trek-card-image"
                        >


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


                        <div class="trek-card-content">

                            <h3 class="dashboard-heading">
                                {{ trek.name }}
                            </h3>

                            <div class="dashboard-text">
                                {{ trek.description }}
                            </div>

                        </div>


                        <div class="trek-card-details">

                            <div class="trek-detail-row">

                                <span>
                                    <strong>Location:</strong>
                                    {{ trek.location }}
                                </span>

                                <span>
                                    <strong>Staff:</strong>
                                    {{ trek.assigned_staff || trek.assigned_staff_name || 'Not assigned' }}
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

            </section>


            <!-- MY BOOKINGS -->
            <section v-else-if="activeTab === 'booked'">

                <div class="trek-section-header">

                    <div>
                        <h3 class="dashboard-heading">
                            My Bookings
                        </h3>

                        <div class="dashboard-text">
                            Manage the treks you have booked.
                        </div>
                    </div>

                    <router-link
                        to="/trekker/my-bookings"
                        class="trek-history-button"
                    >
                        View All Bookings →
                    </router-link>

                </div>


                <div v-if="!bookedTreks.length" class="no-data">
                    <i class="bi bi-calendar-x empty-icon"></i>

                    <h3>No Bookings Yet</h3>

                    <p>
                        Your booked treks will appear here.
                        Explore available treks and plan your next adventure.
                    </p>

                    <router-link
                        to="/trekker/available-treks"
                        class="view-button empty-state-button"
                    >
                        Explore Available Treks
                    </router-link>
                </div>


                <div v-else class="trek-card-container">

                    <div
                        v-for="booking in bookedTreks"
                        :key="booking.id"
                        class="trek-card"
                    >

                        <img
                            :src="trekImages[(booking.trek.id - 1) % trekImages.length]"
                            :alt="booking.trek.name"
                            class="trek-card-image"
                        >


                        <div class="trek-card-status">

                            <div class="trek-card-tags trek-card-uppercase">

                                <span class="text-color-white two-gradient-background">
                                    {{ booking.trek.status === 'open' ? 'Active' : 'Closed' }}
                                </span>

                                <span class="background-support-gradient text-color-white">
                                    {{ booking.trek.difficulty }}
                                </span>

                                <span class="trek-card-duration">
                                    {{ booking.trek.duration_days }} Days
                                </span>

                            </div>


                            <span class="trek-card-booking-status">

                                <span
                                    v-if="booking.trek.status === 'open'"
                                    class="text-color-green-strong background-green-light"
                                >
                                    • Open for bookings
                                </span>

                                <span
                                    v-else
                                    class="text-color-red-strong background-red-light"
                                >
                                    • Registrations Closed
                                </span>

                            </span>

                        </div>


                        <div class="trek-card-content">

                            <h3 class="dashboard-heading">
                                {{ booking.trek.name }}
                            </h3>

                            <div class="dashboard-text">
                                {{ booking.trek.description }}
                            </div>

                        </div>


                        <div class="trek-card-details">

                            <div class="trek-detail-row">

                                <span>
                                    <strong>Location:</strong>
                                    {{ booking.trek.location }}
                                </span>

                                <span>
                                    <strong>Staff:</strong>
                                    {{ booking.trek.assigned_staff || booking.trek.assigned_staff_name || 'Not assigned' }}
                                </span>

                            </div>


                            <div class="trek-detail-row">

                                <span>
                                    <strong>Dates:</strong>
                                    {{ formatDate(booking.trek.start_date) }} -
                                    {{ formatDate(booking.trek.end_date) }}
                                </span>

                                <span>
                                    <strong>Booked On:</strong>
                                    {{ booking.booking_date }}
                                </span>

                            </div>


                            <div class="trek-detail-row">

                                <span>
                                    <strong>Participants:</strong>
                                    {{ booking.trek.occupied_slots }} /
                                    {{ booking.trek.total_slots }}
                                </span>

                                <span>
                                    <strong>Remaining Slots:</strong>
                                    {{ booking.trek.remaining_slots }}
                                </span>

                            </div>

                        </div>


                        <div class="trek-card-buttons">

                            <router-link
                                :to="`/trekker/trek/${booking.trek.id}`"
                                class="view-button"
                            >
                                View Details
                            </router-link>


                            <button
                                v-if="booking.trek.status === 'open'"
                                class="delete-button"
                                :disabled="cancellingBookingId === booking.id"
                                @click="cancelBooking(booking.id)"
                            >
                                {{
                                    cancellingBookingId === booking.id
                                        ? 'Cancelling...'
                                        : 'Cancel Booking'
                                }}
                            </button>


                            <span
                                v-else
                                class="cancel-unavailable"
                            >
                                Cancellation Unavailable
                            </span>

                        </div>

                    </div>

                </div>

            </section>

        </div>

    </div>
</template>


<script setup>

import { ref, onMounted } from 'vue'

import image1 from '../../assets/1.svg'
import image2 from '../../assets/2.svg'
import image3 from '../../assets/3.svg'


// TREK IMAGES

const trekImages = [
    image1,
    image2,
    image3
]


const user = ref({
    name: ''
})

const summary = ref({
    active_bookings_count: 0,
    available_treks_count: 0,
    completed_treks_count: 0,
    total_trek_days: 0
})

const upcomingTreks = ref([])
const bookedTreks = ref([])

const activeTab = ref('available')

const loading = ref(true)
const error = ref('')

const cancellingBookingId = ref(null)


// GLOBAL ALERT

const showAlert = (message, type) => {

    window.dispatchEvent(new CustomEvent('global-alert', {
        detail: {
            message,
            type
        }
    }))

}


// FORMAT DATE

const formatDate = (dateString) => {

    if (!dateString) return 'N/A'

    let date

    // Handle YYYY-MM-DD without UTC timezone shifting
    if (/^\d{4}-\d{2}-\d{2}$/.test(dateString)) {

        const [year, month, day] = dateString.split('-').map(Number)

        date = new Date(year, month - 1, day)

    } else {

        date = new Date(dateString)

    }

    if (isNaN(date.getTime())) return dateString

    return date.toLocaleDateString('en-IN', {
        day: '2-digit',
        month: 'short',
        year: 'numeric'
    })

}


const fetchDashboard = async () => {

    try {

        loading.value = true
        error.value = ''

        const response = await fetch(
            '/api/user/dashboard',
            {
                method: 'GET',
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.error || 'Failed to fetch dashboard.'
            )
        }

        user.value = data.user

        summary.value = {
            active_bookings_count: data.summary?.active_bookings_count || 0,
            available_treks_count: data.summary?.available_treks_count || 0,
            completed_treks_count: data.summary?.completed_treks_count || 0,
            total_trek_days: data.summary?.total_trek_days || 0
        }

        upcomingTreks.value = data.upcoming_treks || []
        bookedTreks.value = data.booked_treks || []

    } catch (err) {

        console.error('Trekker Dashboard Error:', err)
        error.value = err.message

    } finally {

        loading.value = false

    }

}


const cancelBooking = async (bookingId) => {

    try {

        cancellingBookingId.value = bookingId

        const response = await fetch(
            `/api/user/cancel-booking/${bookingId}`,
            {
                method: 'POST',
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.message || data.error || 'Failed to cancel booking.'
            )
        }

        showAlert(data.message, 'success')

        await fetchDashboard()

    } catch (err) {

        console.error('Cancel Booking Error:', err)

        showAlert(err.message, 'danger')

    } finally {

        cancellingBookingId.value = null

    }

}


onMounted(() => {
    fetchDashboard()
})

</script>


<style scoped>

.main-content {
    margin: 1rem;
    min-width: 0;
}


/* HEADER */

.dashboard-header {
    margin: 1rem 0 2rem 1rem;
}


/* SUMMARY CARDS */

.summary-cards {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1.25rem;
    margin: 1.5rem 0 2.5rem;
}

.summary-card {
    display: flex;
    align-items: center;
    gap: 1rem;
    min-width: 0;
    padding: 1.5rem;

    border: 1.5px solid transparent;
    border-radius: 1.5rem;

    background: rgba(255, 255, 255, 0.8);
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);

    text-decoration: none;
    color: inherit;

    transition: 0.25s ease;
}

.summary-card:hover {
    transform: translateY(-3px);
    border-color: var(--primary4);
    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.08);
}

.summary-card-icon {
    display: flex;
    align-items: center;
    justify-content: center;

    flex-shrink: 0;

    width: 52px;
    height: 52px;

    border-radius: 1rem;
    font-size: 24px;
}

.booking-icon {
    color: var(--support1);
    background: rgba(144, 189, 205, 0.3);
}

.available-icon {
    color: var(--primary1);
    background: rgba(213, 177, 207, 0.4);
}

.completed-icon {
    color: var(--green-strong);
    background: var(--green-light);
}

.days-icon {
    color: var(--accent1);
    background: var(--accent6);
}

.summary-card-content {
    min-width: 0;
}

.summary-card-label {
    display: block;
    color: var(--text-primary4);
    font-size: 14px;
    font-weight: 600;
}

.summary-card-content h3 {
    margin: 4px 0;
    color: var(--primary1);
    font-size: 30px;
    font-weight: 700;
}

.summary-card-description {
    display: block;
    color: var(--text-primary5);
    font-size: 12px;
    line-height: 1.4;
}


/* TREK SECTIONS */

.dashboard-treks-section {
    margin-top: 2rem;
}

.hidden-inputs {
    display: flex;
    flex-wrap: wrap;
    margin-bottom: 2rem;
}

.hidden-input {
    border: none;
    font-size: 15px;
    font-family: inherit;
    cursor: pointer;
}

.trek-section-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1.5rem;

    margin: 0 0 1.5rem 1rem;
}

.trek-section-header > div {
    min-width: 0;
}

.trek-history-button {
    display: inline-flex;
    align-items: center;
    justify-content: center;

    flex-shrink: 0;

    padding: 10px 20px;
    border-radius: 20px;

    color: white;
    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--primary4)
    );

    font-weight: 600;
    text-decoration: none;
    white-space: nowrap;

    transition: 0.2s ease;
}

.trek-history-button:hover {
    color: white;
    transform: translateY(-2px);
}


/* TREK CARDS */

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


/* STATUS AND TAGS */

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


/* CONTENT */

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


/* DETAILS */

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


/* ACTIONS */

.trek-card-buttons {
    grid-column: 3;
    grid-row: 1 / -1;

    border-left: 1px solid rgba(0, 0, 0, 0.1);

    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 1rem;

    padding: 1.5rem;
    min-width: 0;
}

.view-button,
.delete-button {
    display: flex;
    align-items: center;
    justify-content: center;

    box-sizing: border-box;
    width: 100%;
    padding: 10px;

    border-radius: 20px;

    font-family: inherit;
    font-size: 14px;
    font-weight: 600;
    text-align: center;
    text-decoration: none;

    cursor: pointer;
    transition: 0.2s ease;
}

.view-button {
    border: none;

    color: white;
    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--primary4)
    );
}

.delete-button {
    border: 1px solid var(--red-strong);

    color: var(--red-strong);
    background: transparent;
}

.view-button:hover,
.delete-button:hover:not(:disabled) {
    transform: translateY(-2px);
}

.delete-button:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}

.cancel-unavailable {
    color: var(--text-primary5);
    font-size: 12px;
    text-align: center;
}

.empty-state-button {
    max-width: 220px;
    margin: 1rem auto 0;
}


/* EMPTY, LOADING AND ERROR STATES */

.no-data {
    margin-top: 1rem;
    padding: 2.5rem 1.25rem;

    text-align: center;
    color: var(--text-primary4);
}

.no-data h3 {
    margin: 0.75rem 0;
    color: var(--primary1);
}

.no-data p {
    margin-bottom: 1rem;
}

.empty-icon {
    font-size: 2.5rem;
    color: var(--support3);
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


/* TABLET */

@media (max-width: 1100px) {

    .summary-cards {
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


/* MOBILE */

@media (max-width: 650px) {

    .main-content {
        margin: 0.75rem;
    }

    .dashboard-header {
        margin-left: 0;
    }

    .summary-cards {
        grid-template-columns: 1fr;
        gap: 1rem;
    }

    .summary-card {
        padding: 1.25rem;
    }

    .trek-section-header {
        margin-left: 0;
        flex-direction: column;
        align-items: stretch;
        gap: 1rem;
    }

    .trek-history-button {
        width: fit-content;
    }

    .hidden-inputs {
        gap: 0.75rem;
    }

    .hidden-input {
        font-size: 13px;
        padding: 7px 12px;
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

        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;

        padding: 1rem;
    }

    .view-button,
    .delete-button {
        width: 100%;
        font-size: 13px;
        padding: 10px 6px;
    }

    .cancel-unavailable {
        grid-column: 1 / -1;
    }

}


@media (max-width: 380px) {

    .trek-card-status {
        align-items: flex-start;
        flex-direction: column;
    }

    .trek-card-buttons {
        grid-template-columns: 1fr;
    }

}

</style>