
<template>

    <div class="main-content">

        <div class="my-bookings-header">
            <div>
                <h2 class="dashboard-heading">
                    My Bookings
                </h2>
                <div class="dashboard-text">
                    View and manage the treks you have booked.
                </div>
            </div>

            <router-link
                to="/trekker/available-treks"
                class="trek-history-button"
            >
                <i class="bi bi-plus-circle"></i>
                Book Treks
            </router-link>
        </div>


        <div class="bookings-summary">

            <span class="dashboard-heading">
                Total Bookings:
            </span>

            <span class="dashboard-heading">
                {{ bookings.length }}
            </span>

        </div>


            <div v-if="loading" class="dashboard-loading">
                <div class="spinner-border"></div>
                <p>Loading your bookings...</p>
            </div>


            <div v-else-if="error" class="dashboard-error">
                <p>{{ error }}</p>
            </div>


            <div v-else-if="bookings.length === 0" class="empty-state">

                <div class="empty-state-icon">
                    <i class="bi bi-calendar-x"></i>
                </div>

                <h3>No Bookings Yet</h3>

                <p>
                    Your booked treks will appear here. Explore available treks and plan your next adventure.
                </p>

                <router-link
                    to="/trekker/available-treks"
                    class="view-button"
                >
                    Explore Available Treks
                </router-link>

            </div>


            <div
                v-else
                class="trek-card-container"
            >

                <div
                    v-for="booking in bookings"
                    :key="booking.id"
                    class="trek-card"
                >

                    <img
                        :src="trekImages[(booking.trek.id - 1) % 3]"
                        :alt="booking.trek.name"
                        class="trek-card-image"
                    >


                    <div class="trek-card-status">

                        <div class="trek-card-tags trek-card-uppercase">

                            <span
                                v-if="booking.trek.status === 'open'"
                                class="text-color-white two-gradient-background"
                            >
                                Active
                            </span>

                            <span
                                v-else-if="booking.trek.status === 'closed'"
                                class="text-color-white two-gradient-background"
                            >
                                Closed
                            </span>

                            <span
                                v-else-if="booking.trek.status === 'completed'"
                                class="text-color-white two-gradient-background"
                            >
                                Completed
                            </span>

                            <span
                                v-else
                                class="text-color-white two-gradient-background"
                            >
                                Upcoming
                            </span>


                            <span class="background-support-gradient text-color-white">
                                {{ booking.trek.difficulty }}
                            </span>

                            <span class="trek-card-duration">
                                {{ booking.trek.duration_days }} Days
                            </span>

                        </div>


                        <div>

                            <span class="trek-card-booking-status">

                                <span
                                    v-if="booking.trek.status === 'open'"
                                    class="text-color-green-strong background-green-light"
                                >
                                    • Open for bookings
                                </span>

                                <span
                                    v-else-if="booking.trek.status === 'closed'"
                                    class="text-color-red-strong background-red-light"
                                >
                                    • Registrations Closed
                                </span>

                                <span
                                    v-else-if="booking.trek.status === 'completed'"
                                    class="text-color-primary1 background-color-bg3"
                                >
                                    • Trek finished
                                </span>

                                <span
                                    v-else
                                    class="text-color-text-primary3 background-color-bg3"
                                >
                                    • Not open yet
                                </span>

                            </span>

                        </div>

                    </div>


                    <div class="trek-card-content">

                        <h3 class="dashboard-heading">
                            {{ booking.trek.name }}
                        </h3>

                        <div class="dashboard-text">
                            {{ booking.trek.description }}
                        </div>

                    </div>


                    <div class="trek-card-details flex-column">

                        <div class="flex-row">

                            <span>
                                Location: {{ booking.trek.location }}
                            </span>

                            <span>
                                Assigned Staff: {{ booking.trek.assigned_staff_name || 'Not assigned' }}
                            </span>

                        </div>


                        <div class="flex-row">

                            <span>
                                Trek Dates:
                                {{ formatDate(booking.trek.start_date) }}
                                -
                                {{ formatDate(booking.trek.end_date) }}
                            </span>

                            <span>
                                Booked On: {{ formatDate(booking.booking_date) }}
                            </span>

                        </div>


                        <div class="flex-row">

                            <span>
                                Participants: {{ booking.trek.occupied_slots }} / {{ booking.trek.total_slots }}
                            </span>

                            <span>
                                Remaining Slots: {{ booking.trek.remaining_slots }}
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
                            @click="cancelBooking(booking.id)"
                        >
                            Cancel Booking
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

    </div>

</template>


<script setup>

import { ref, onMounted } from 'vue'

import image1 from '../../assets/1.svg'
import image2 from '../../assets/2.svg'
import image3 from '../../assets/3.svg'


const bookings = ref([])

const loading = ref(true)
const error = ref('')

const userId = localStorage.getItem('userId')


const trekImages = [
    image1,
    image2,
    image3
]



const fetchBookings = async () => {

    try {

        loading.value = true
        error.value = ''

        if (!userId) {
            throw new Error('Unable to identify your account. Please log in again.')
        }

        const response = await fetch(
            `/api/user/my-bookings/${userId}`,
            {
                method: 'GET',
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.message || data.error || 'Failed to load bookings.'
            )
        }

        bookings.value = data.bookings || []

    } catch (err) {

        console.error('My Bookings Error:', err)
        error.value = err.message

    } finally {

        loading.value = false

    }

}



const formatDate = (date) => {

    if (!date) return ''

    return new Date(date).toLocaleDateString('en-IN', {
        day: '2-digit',
        month: 'short',
        year: 'numeric'
    })

}




const cancelBooking = async (bookingId) => {

    try {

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

        window.dispatchEvent(new CustomEvent('global-alert', {
            detail: {
                message: data.message,
                type: 'success'
            }
        }))

        await fetchBookings()

    } catch (err) {

        console.error('Cancel Booking Error:', err)

        window.dispatchEvent(new CustomEvent('global-alert', {
            detail: {
                message: err.message,
                type: 'danger'
            }
        }))

    }

}



onMounted(() => {
    fetchBookings()
})

</script>


<style scoped>

.main-content {
    margin: 1rem;
    min-width: 0;
}


.my-bookings-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1.5rem;
    margin-bottom: 1.5rem;
    margin-left: 1rem;
}


.bookings-summary {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 1.5rem 0;
    margin-left: 1rem;
}


.my-bookings-section {
    margin-top: 2rem;
}


.my-bookings-heading {
    margin-bottom: 1rem;
    margin-left: 1rem;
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
    margin-right: 0;
}

.trek-card-status span {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 5px 15px;
    border-radius: 20px;
}

.trek-card-uppercase span {
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.trek-card-duration {
    color: var(--text-primary3);
    background-color: var(--bg3);
}

.trek-card-booking-status {
    max-width: 100%;
}


.trek-card-content {
    grid-column: 2;
    grid-row: 2;

    min-width: 0;
    padding: 0 1.5rem;
}

.trek-card-content .dashboard-text {
    overflow-wrap: anywhere;
}


.trek-card-details {
    grid-column: 2;
    grid-row: 3;

    display: flex;
    flex-wrap: wrap;
    gap: 1rem;

    min-width: 0;
    padding: 1rem 1.5rem 1.5rem;
}

.trek-card-details div {
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 1rem;
    width: 100%;
}

.trek-card-details span {
    overflow-wrap: anywhere;
}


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
.delete-button,
.trek-history-button {
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    box-sizing: border-box;
    font-family: inherit;
    font-weight: 600;
    cursor: pointer;
    transition: 0.2s ease;
}

.view-button,
.delete-button {
    width: 100%;
    padding: 10px;
    border-radius: 20px;
    font-size: 14px;
    text-decoration: none;
}

.view-button {
    color: white;
    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--primary4)
    );
}

.delete-button {
    border: 1px solid var(--red-strong);
    background: transparent;
    color: var(--red-strong);
}

.trek-history-button {
    gap: 8px;
    padding: 10px 20px;
    border-radius: 20px;
    text-decoration: none;
    color: white;
    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--primary4)
    );
    white-space: nowrap;
    flex-shrink: 0;
}

.trek-history-button:hover,
.view-button:hover,
.delete-button:hover {
    transform: translateY(-2px);
}

.dashboard-loading,
.dashboard-error {
    padding: 2rem;
    text-align: center;
    color: var(--text-primary3);
}

.dashboard-error {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1rem;
}


.empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 0.75rem;
    padding: 4rem 1rem;
    text-align: center;
    background: white;
    border-radius: 1.5rem;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
}

.empty-state-icon {
    font-size: 2.5rem;
    color: var(--support3);
}

.empty-state h3 {
    margin: 0;
}

.empty-state p {
    max-width: 500px;
    color: var(--text-primary3);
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


@media (max-width: 600px) {
    .main-content {
        margin: 0.75rem;
    }

    .my-bookings-header {
        flex-direction: column;
    }

    .bookings-summary {
        margin-left: 0.5rem;
    }

    .trek-card-container {
        margin-top: 1.5rem;
        gap: 1.5rem;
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

    .trek-card-uppercase span {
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

    .trek-card-details div {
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
}


@media (max-width: 380px) {
    .trek-card-buttons {
        grid-template-columns: 1fr;
    }

    .trek-card-status {
        align-items: flex-start;
        flex-direction: column;
    }
}

</style>
