
<template>
    <div class="main-content">

        <div v-if="trek">

            <div class="manage-trek-header">

                <div class="manage-trek-heading">
                    <h3 class="dashboard-heading">
                        {{ trek.name }}
                        <span class="dashboard-text">
                            · Created On {{ formatDate(trek.created_at) }}
                        </span>
                    </h3>
                </div>

                <router-link
                    to="/trekker/available-treks"
                    class="back-btn"
                >
                    ← View all Treks
                </router-link>

            </div>

            <div class="trek-card-container">

                <div
                    class="trek-card"
                    :class="{ 'has-actions': trek.status === 'open' }"
                >

                    <img
                        :src="trekImages[(trek.id - 1) % 3]"
                        :alt="trek.name"
                        class="trek-card-image"
                    >

                    <div class="trek-card-status">

                        <div class="trek-card-tags trek-card-uppercase">

                            <span class="text-color-white two-gradient-background">
                                {{ trek.status === 'open' ? 'Active' : trek.status === 'closed' ? 'Closed' : trek.status === 'completed' ? 'Completed' : 'Upcoming' }}
                            </span>

                            <span class="background-support-gradient text-color-white">
                                {{ trek.difficulty }}
                            </span>

                            <span class="trek-card-duration">
                                {{ trek.duration_days }} Days
                            </span>

                        </div>

                        <div>
                            <span class="trek-card-booking-status">

                                <span
                                    v-if="trek.status === 'open'"
                                    class="text-color-green-strong background-green-light"
                                >
                                    • Open for bookings
                                </span>

                                <span
                                    v-else-if="trek.status === 'closed'"
                                    class="text-color-red-strong background-red-light"
                                >
                                    • Registrations Closed
                                </span>

                                <span
                                    v-else-if="trek.status === 'completed'"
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
                            {{ trek.name }}
                        </h3>

                        <div class="dashboard-text">
                            {{ trek.description }}
                        </div>

                    </div>

                    <div class="trek-card-details flex-column">

                        <div class="flex-row">
                            <span>
                                Location: {{ trek.location }}
                            </span>

                            <span>
                                Assigned Staff: {{ trek.assigned_staff || 'Not assigned' }}
                            </span>
                        </div>

                        <div class="flex-row">
                            <span>
                                Trek Dates:
                                {{ formatDate(trek.start_date) }}
                                - {{ formatDate(trek.end_date) }}
                            </span>

                            <span>
                                Total Slots: {{ trek.total_slots }}
                            </span>
                        </div>

                        <div class="flex-row">
                            <span>
                                Occupied Slots: {{ trek.occupied_slots }}
                            </span>

                            <span>
                                Remaining Slots: {{ trek.remaining_slots }}
                            </span>
                        </div>

                    </div>

                    <div
                        v-if="trek.status === 'open'"
                        class="trek-card-buttons"
                    >

                        <button
                            v-if="trek.is_booked"
                            class="delete-button"
                            :disabled="bookingLoading"
                            @click="cancelBooking"
                        >
                            {{ bookingLoading ? 'Cancelling...' : 'Cancel Booking' }}
                        </button>

                        <button
                            v-else
                            class="action-button"
                            :disabled="trek.remaining_slots <= 0 || bookingLoading"
                            @click="bookTrek"
                        >
                            {{
                                bookingLoading
                                    ? 'Booking...'
                                    : trek.remaining_slots > 0
                                        ? 'Book Now'
                                        : 'Slots Full'
                            }}
                        </button>

                    </div>

                </div>

            </div>

        </div>

        <div v-else-if="loading" class="dashboard-loading">
            <div class="spinner-border"></div>
            <p>Loading trek details...</p>
        </div>

        <div v-else-if="error" class="dashboard-error">
            {{ error }}
        </div>

    </div>
</template>


<script setup>

import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'

import image1 from '../../assets/1.svg'
import image2 from '../../assets/2.svg'
import image3 from '../../assets/3.svg'

const route = useRoute()

const trekImages = [
    image1,
    image2,
    image3
]

const trek = ref(null)

const loading = ref(true)
const error = ref('')
const bookingLoading = ref(false)



const showAlert = (message, type) => {

    window.dispatchEvent(new CustomEvent('global-alert', {
        detail: {
            message,
            type
        }
    }))

}



const formatDate = (date) => {

    if (!date) return 'N/A'

    return new Date(date).toLocaleDateString('en-IN', {
        day: '2-digit',
        month: 'long',
        year: 'numeric'
    })

}


const fetchTrek = async () => {

    try {

        loading.value = true
        error.value = ''

        const trekId = route.params.trekId

        const response = await fetch(
            `/api/user/view-trek/${trekId}`,
            {
                method: 'GET',
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.message || data.error || 'Failed to fetch trek details.'
            )
        }

        trek.value = data.trek

    } catch (err) {

        console.error('View Trek Error:', err)
        error.value = err.message

    } finally {

        loading.value = false

    }

}


const bookTrek = async () => {

    try {

        bookingLoading.value = true

        const response = await fetch(
            `/api/user/book-trek/${trek.value.id}`,
            {
                method: 'POST',
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.message || data.error || 'Failed to book trek.'
            )
        }

        showAlert(data.message, 'success')

        await fetchTrek()

    } catch (err) {

        console.error('Book Trek Error:', err)

        showAlert(err.message, 'danger')

    } finally {

        bookingLoading.value = false

    }

}



const cancelBooking = async () => {

    if (!trek.value?.booking_id) {
        showAlert('Unable to identify this booking.', 'danger')
        return
    }

    try {

        bookingLoading.value = true

        const response = await fetch(
            `/api/user/cancel-booking/${trek.value.booking_id}`,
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

        await fetchTrek()

    } catch (err) {

        console.error('Cancel Booking Error:', err)

        showAlert(err.message, 'danger')

    } finally {

        bookingLoading.value = false

    }

}


onMounted(() => {
    fetchTrek()
})

</script>


<style scoped>

.main-content {
    margin: 1rem;
    min-width: 0;
}

.dashboard-heading {
    margin-left: 1rem;
    margin-top: 1rem;
}

.trek-card-container {
    margin-top: 2rem;
    display: flex;
    flex-direction: column;
    gap: 2rem;
}

.trek-card {
    display: grid;
    grid-template-columns: 25% 75%;
    grid-template-rows: auto auto auto;

    width: 100%;
    min-width: 0;
    min-height: 290px;

    border: 1.5px solid var(--bg1);
    overflow: hidden;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
    border-radius: 1.5rem;
    background-color: white;

    transition: all 0.25s ease;
}

.trek-card.has-actions {
    grid-template-columns: 25% 55% 20%;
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

.action-button,
.booked-button,
.unavailable-button {
    width: 100%;
    padding: 10px;
    border-radius: 20px;

    font-family: inherit;
    font-size: 14px;
    font-weight: 600;

    text-align: center;
    cursor: pointer;
    transition: 0.2s ease;
}

.delete-button {
    width: 100%;
    padding: 10px;
    border-radius: 20px;

    font-family: inherit;
    font-size: 14px;
    font-weight: 600;

    text-align: center;
    cursor: pointer;
    transition: 0.2s ease;

    border: 1px solid var(--red-strong);
    background: transparent;
    color: var(--red-strong);
}

.delete-button:hover:not(:disabled) {
    transform: translateY(-2px);
}

.delete-button:disabled,
.action-button:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}

.action-button {
    border: none;
    background: linear-gradient(
        135deg,
        var(--support3),
        var(--primary3)
    );
    color: white;
}

.booked-button {
    border: 1px solid var(--support3);
    background: var(--bg3);
    color: var(--support3);
    cursor: not-allowed;
}

.unavailable-button {
    border: 1px solid var(--text-primary3);
    background: var(--bg3);
    color: var(--text-primary3);
    cursor: not-allowed;
}

.action-button:hover:not(:disabled) {
    transform: translateY(-2px);
}

.manage-trek-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 1.5rem;
}

.manage-trek-heading {
    min-width: 0;
}

.back-btn {
    flex-shrink: 0;
    display: inline-flex;
    align-items: center;
    justify-content: center;

    padding: 10px 20px;
    border-radius: 20px;

    font-family: inherit;
    font-size: 14px;
    font-weight: 600;

    text-align: center;
    text-decoration: none;

    color: white;
    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--primary4)
    );

    cursor: pointer;
    transition: 0.2s ease;
}

.back-btn:hover {
    color: white;
    transform: translateY(-2px);
    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.12);
}

.dashboard-loading,
.dashboard-error {
    padding: 2rem;
    text-align: center;
    color: var(--text-primary3);
}

@media (max-width: 900px) {

    .trek-card {
        grid-template-columns: minmax(0, 1fr);
        grid-template-rows: 220px auto auto auto;
    }

    .trek-card.has-actions {
        grid-template-columns: minmax(0, 1fr) 210px;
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

    .manage-trek-header {
        flex-direction: column;
        align-items: stretch;
        gap: 1rem;
    }

    .trek-card-container {
        margin-top: 1.5rem;
        gap: 1.5rem;
    }

    .trek-card,
    .trek-card.has-actions {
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
        grid-template-columns: 1fr;
        gap: 10px;

        padding: 1rem;
    }

    .action-button,
    .booked-button,
    .unavailable-button {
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
