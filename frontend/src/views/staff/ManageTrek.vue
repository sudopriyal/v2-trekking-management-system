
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
                    to="/staff/dashboard"
                    class="back-btn"
                >
                    ← Back to Dashboard
                </router-link>

            </div>

            <div class="trek-card-container">

                <div
                    class="trek-card"
                    :class="{ 'completed-trek-card': trek.status === 'completed' }"
                >

                    <img
                        :src="trekImages[(trek.id - 1) % 3]"
                        :alt="trek.name"
                        class="trek-card-image"
                    >

                    <div class="trek-card-status">

                        <div class="trek-card-tags trek-card-uppercase">

                            <span
                                v-if="trek.status === 'open'"
                                class="text-color-white two-gradient-background"
                            >
                                Active
                            </span>

                            <span
                                v-else-if="trek.status === 'closed'"
                                class="text-color-white two-gradient-background"
                            >
                                Closed
                            </span>

                            <span
                                v-else-if="trek.status === 'completed'"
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
                                Staff: {{ trek.assigned_staff || 'Not assigned' }}
                            </span>
                        </div>

                        <div class="flex-row">
                            <span>
                                Dates: {{ trek.start_date }} - {{ trek.end_date }}
                            </span>

                            <span>
                                Total Slots: {{ trek.total_slots }}
                            </span>
                        </div>

                    </div>

                    <div v-if="trek.status !== 'completed'" class="trek-card-buttons staff-slot-section">


                        <button
                            v-if="trek.status === 'pending'"
                            class="action-button"
                            @click="openRegistrations"
                        >
                            Open Registrations
                        </button>

                        <button
                            v-else-if="trek.status === 'open'"
                            class="action-button"
                            @click="closeRegistrations"
                        >
                            Close Registrations
                        </button>

                        <button
                            v-else-if="trek.status === 'closed'"
                            class="action-button"
                            @click="markCompleted"
                        >
                            Mark as Completed
                        </button>

                        <form
                            v-if="trek.status === 'open' || trek.status === 'pending'"
                            class="slot-update-form"
                            @submit.prevent="updateSlots"
                        >

                            <label for="total_slots">
                                Update Available Slots
                            </label>

                            <input
                                id="total_slots"
                                v-model.number="newTotalSlots"
                                type="number"
                                min="1"
                                required
                                placeholder="Enter total slots"
                            >

                            <button
                                type="submit"
                                class="action-button"
                                :disabled="updatingSlots"
                            >
                                {{ updatingSlots ? 'Updating...' : 'Update Slots' }}
                            </button>

                        </form>

                    </div>

                </div>

            </div>


            <section class="statistics-section">

                <div class="statistics">

                    <div class="stat-item">
                        <span class="stat-value">{{ activeParticipants }}</span>
                        <span class="stat-label">Active Participants</span>
                    </div>

                    <div class="stat-divider"></div>

                    <div class="stat-item">
                        <span class="stat-value">{{ remainingSlots }}</span>
                        <span class="stat-label">Remaining Slots</span>
                    </div>

                    <div class="stat-divider"></div>

                    <div class="stat-item">
                        <span class="stat-value">{{ cancelledParticipants }}</span>
                        <span class="stat-label">Cancelled Bookings</span>
                    </div>

                    <div class="stat-divider"></div>

                    <div class="stat-item">
                        <span class="stat-value">{{ participantCount }}</span>
                        <span class="stat-label">Total Participants</span>
                    </div>

                </div>

            </section>


            <div class="bookings-section">

                <h3 class="dashboard-heading">
                    Trek Bookings
                </h3>

                <div v-if="bookings.length" class="data-table-container">

                    <table class="data-table">

                        <thead>
                            <tr>
                                <th>User Name</th>
                                <th>Phone</th>
                                <th>Status</th>
                                <th>Booking Date</th>
                            </tr>
                        </thead>

                        <tbody>
                            <tr
                                v-for="booking in bookings"
                                :key="booking.id"
                            >
                                <td>
                                    <strong>{{ booking.trekker.name }}</strong>
                                </td>

                                <td>
                                    {{ booking.trekker.phone }}
                                </td>

                                <td>
                                    {{ booking.status }}
                                </td>

                                <td>
                                    {{ booking.booking_date }}
                                </td>
                            </tr>
                        </tbody>

                    </table>

                </div>

                <div v-else class="no-data">
                    No bookings found for this trek.
                </div>

            </div>

        </div>

        <div v-else-if="loading">
            Loading trek details...
        </div>

        <div v-else-if="error">
            {{ error }}
        </div>

    </div>
</template>

<script setup>

import image1 from '../../assets/1.svg'
import image2 from '../../assets/2.svg'
import image3 from '../../assets/3.svg'

import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'

const trekImages = [
    image1,
    image2,
    image3
]

const route = useRoute()

const trek = ref(null)
const bookings = ref([])

const participantCount = ref(0)
const cancelledParticipants = ref(0)
const activeParticipants = ref(0)
const remainingSlots = ref(0)

const newTotalSlots = ref(null)

const loading = ref(true)
const updatingSlots = ref(false)
const error = ref(null)


const showAlert = (message, type = 'success') => {

    window.dispatchEvent(new CustomEvent('global-alert', {
        detail: {
            message,
            type
        }
    }))

}


function formatDate(date) {

    if (!date) {
        return 'N/A'
    }

    return new Date(date).toLocaleDateString('en-GB', {
        day: '2-digit',
        month: 'long',
        year: 'numeric'
    })

}


function setTrekData(data) {

    trek.value = data.trek
    bookings.value = data.bookings

    participantCount.value = data.participant_count
    cancelledParticipants.value = data.cancelled_participants
    activeParticipants.value = data.active_participants
    remainingSlots.value = data.remaining_slots

    newTotalSlots.value = data.trek.total_slots

}


const fetchTrek = async () => {

    loading.value = true
    error.value = null

    try {

        const trekId = route.params.id

        const response = await fetch(
            `/api/staff/manage-trek/${trekId}`,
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

        setTrekData(data)

    } catch (err) {

        console.error('Staff Manage Trek ERROR:', err)
        error.value = err.message

    } finally {

        loading.value = false

    }

}


const openRegistrations = async () => {

    await updateTrekStatus('open-registrations')

}


const closeRegistrations = async () => {

    await updateTrekStatus('close-registrations')

}


const markCompleted = async () => {

    await updateTrekStatus('mark-completed')

}


const updateTrekStatus = async (action) => {

    try {

        const response = await fetch(
            `/api/staff/${action}/${route.params.id}`,
            {
                method: 'POST',
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.message || data.error || 'Failed to update trek status.'
            )
        }

        showAlert(
            data.message || 'Trek status updated successfully.',
            'success'
        )

        await fetchTrek()

    } catch (err) {

        console.error('Trek status update ERROR:', err)

        showAlert(
            err.message || 'Failed to update trek status.',
            'danger'
        )

    }

}


const updateSlots = async () => {

    if (
        newTotalSlots.value === null ||
        newTotalSlots.value <= 0 ||
        !Number.isInteger(newTotalSlots.value)
    ) {

        showAlert(
            'Please enter a valid whole number of slots.',
            'danger'
        )

        return

    }

    if (newTotalSlots.value < participantCount.value) {

        showAlert(
            'Total slots cannot be less than existing participants.',
            'danger'
        )

        return

    }

    updatingSlots.value = true

    try {

        const response = await fetch(
            `/api/staff/manage-trek/${route.params.id}`,
            {
                method: 'POST',

                credentials: 'include',

                headers: {
                    'Content-Type': 'application/json'
                },

                body: JSON.stringify({
                    total_slots: newTotalSlots.value
                })
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.message || data.error || 'Failed to update slots.'
            )
        }

        setTrekData(data)

        showAlert(
            data.message || 'Available slots updated successfully.',
            'success'
        )

    } catch (err) {

        console.error('Update Slots ERROR:', err)

        showAlert(
            err.message || 'Failed to update slots.',
            'danger'
        )

    } finally {

        updatingSlots.value = false

    }

}

onMounted(() => {
    fetchTrek()
})

</script>

<style scoped>

.main-content {
    min-width: 0;
}

.dashboard-heading {
    margin-left: 1rem;
    margin-top: 1rem;
}

.trek-card-container {
    margin: 1rem;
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

    border: 1.5px solid var(--bg1);
    overflow: hidden;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
    border-radius: 1.5rem;
    background-color: white;

    transition: all 0.25s ease;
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

.trek-card-content .dashboard-heading,
.trek-card-content .dashboard-text {
    margin-left: 0;
    padding-left: 0;
    text-indent: 0;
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

.staff-slot-section {
    grid-column: 3;
    grid-row: 1 / -1;

    border-left: 1px solid rgba(0, 0, 0, 0.1);

    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: stretch;
    gap: 1.25rem;

    padding: 1rem;
    min-width: 0;
}

.action-button {
    width: 100%;
    padding: 10px;

    border: none;
    border-radius: 20px;

    font-family: inherit;
    font-size: 14px;
    font-weight: 600;

    background: linear-gradient(
        135deg,
        var(--support3),
        var(--primary3)
    );

    color: white;
    cursor: pointer;
    transition: 0.2s ease;
}

.action-button:hover {
    transform: translateY(-2px);
}

.action-button:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
}

.slot-update-form {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 0.65rem;

    width: 100%;
    margin: 0;
    padding: 0;
}

.slot-update-form label {
    margin: 0;

    font-size: 13px;
    font-weight: 600;
    color: var(--text-primary1);
}

.slot-update-form input {
    width: 100%;
    min-width: 0;
    padding: 9px 10px;

    border: 1px solid var(--bg1);
    border-radius: 10px;

    font-family: inherit;
    font-size: 13px;
    outline: none;
}

.slot-update-form input:focus {
    border-color: var(--primary2);
}

.slot-update-form .action-button {
    width: 100%;
    padding: 9px 10px;
    font-size: 13px;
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

    margin-right: 1rem;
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


.statistics-section {
    margin-top: 2rem;
    border: 1.5px solid #90BDCD;
    padding: 1.5rem 8%;
    background: var(--white);
}

.statistics {
    display: flex;
    align-items: center;
    justify-content: space-around;
    max-width: 1100px;
    margin: 0 auto;
}

.stat-item {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.5rem;
    text-align: center;
}

.stat-value {
    font-family: "Archivo Black", sans-serif;
    font-size: clamp(2rem, 3.5vw, 3rem);
    color: var(--support1);
}

.stat-label {
    font-family: "Dosis", sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-primary3);
}

.stat-divider {
    width: 1.5px;
    height: 65px;
    background: #90BDCD;
}

.bookings-section {
    margin: 1rem;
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

    .staff-slot-section {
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

    .staff-slot-section {
        grid-column: 1;
        grid-row: 5;

        border-left: none;
        border-top: 1px solid rgba(0, 0, 0, 0.1);

        padding: 1rem;
        gap: 1rem;
    }


    .statistics-section {
        padding: 2.5rem 5%;
    }

    .statistics {
        display: grid;
        grid-template-columns: 1fr 1fr;
        row-gap: 2rem;
    }

    .stat-divider {
        display: none;
    }

    .stat-value {
        font-size: 2rem;
    }

    .stat-label {
        font-size: 0.9rem;
    }

    /* Update Slots */

    .slot-update-form {
        gap: 0.5rem;
    }

    .slot-update-form label {
        font-size: 13px;
    }
}

@media (max-width: 380px) {

    .trek-card-status {
        align-items: flex-start;
        flex-direction: column;
    }

}

.completed-trek-card {
    grid-template-columns: 25% 75%;
}

</style>