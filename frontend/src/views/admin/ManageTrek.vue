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
                to="/admin/manage-treks"
                class="back-btn"
            >
                ← View all Treks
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
                            Slots: {{ trek.total_slots }}
                        </span>
                    </div>

                </div>

                <!-- Actions -->

                <div v-if="trek.status !== 'completed'" class="trek-card-buttons">

                    <button
                        v-if="trek.status === 'pending'"
                        class="action-button"
                        @click="openRegistrations(trek.id)"
                    >
                        Open for Bookings
                    </button>

                    <button
                        v-else-if="trek.status === 'open'"
                        class="action-button"
                        @click="closeRegistrations(trek.id)"
                    >
                        Close Registrations
                    </button>

                    <button
                        v-else-if="trek.status === 'closed'"
                        class="action-button"
                        @click="markCompleted(trek.id)"
                    >
                        Mark Completed
                    </button>

                    <router-link
                        v-if="trek.status === 'pending'"
                        :to="`/admin/add-edit-trek/${trek.id}`"
                        class="edit-button"
                    >
                        Edit Trek
                    </router-link>

                    <button
                        v-if="trek.status === 'pending'"
                        class="delete-button"
                        @click="deleteTrek(trek.id)"
                    >
                        Delete Trek
                    </button>

                </div>

            </div>

        </div>

        <!-- Bookings Section -->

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
                            <th>Actions</th>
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

                            <td>
                                <router-link
                                    :to="`/admin/manage-trekker/${booking.user_id}`"
                                    class="view-link"
                                >
                                    View User →
                                </router-link>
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
const approvedStaff = ref([])
const assignedStaff = ref(null)

const participantCount = ref(0)
const cancelledParticipants = ref(0)
const activeParticipants = ref(0)
const remainingSlots = ref(0)

const loading = ref(true)
const error = ref(null)


// Show Global Alert
const showAlert = (message, type = 'success') => {
    window.dispatchEvent(new CustomEvent('global-alert', {
        detail: {
            message,
            type
        }
    }))
}


// Format Date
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


// Set Trek Data
function setTrekData(data) {
    trek.value = data.trek
    bookings.value = data.bookings
    approvedStaff.value = data.approved_staff
    assignedStaff.value = data.assigned_staff

    participantCount.value = data.participant_count
    cancelledParticipants.value = data.cancelled_participants
    activeParticipants.value = data.active_participants
    remainingSlots.value = data.remaining_slots
}


// Fetch Trek Details
const fetchTrek = async () => {
    loading.value = true
    error.value = null

    try {
        const trekId = route.params.id

        const response = await fetch(
            `/api/admin/manage-trek/${trekId}`,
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
        console.error('Manage Trek ERROR:', err)
        error.value = err.message

    } finally {
        loading.value = false
    }
}


// Open Registrations
const openRegistrations = async (trekId) => {
    await updateTrekStatus('open-registrations', trekId)
}


// Close Registrations
const closeRegistrations = async (trekId) => {
    await updateTrekStatus('close-registrations', trekId)
}


// Mark Trek Completed
const markCompleted = async (trekId) => {
    await updateTrekStatus('mark-completed', trekId)
}


// Update Trek Status
const updateTrekStatus = async (action, trekId) => {
    try {
        const response = await fetch(
            `/api/admin/${action}/${trekId}`,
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


onMounted(() => {
    fetchTrek()
})
</script>


<style scoped>

.main-content {
    margin: 1rem;
    min-width: 0;
}

.dashboard-heading{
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
.view-button,
.edit-button,
.delete-button {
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

.action-button {
    border: none;
    background: linear-gradient(
        135deg,
        var(--support3),
        var(--primary3)
    );
    color: white;
}

.view-button {
    color: white;
    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--primary4)
    );
}

.edit-button {
    color: var(--primary2);
    border: 1.5px solid var(--primary2);
}

.edit-button:hover {
    color: var(--white);
    background-color: var(--primary2);
}

.delete-button {
    border: 1px solid var(--red-strong);
    background: transparent;
    color: var(--red-strong);
}

.delete-button:hover {
    background: var(--red-strong);
    color: var(--white);
    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.12);
}

.action-button:hover,
.view-button:hover,
.edit-button:hover,
.delete-button:hover {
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

@media (max-width: 900px) {

    .completed-trek-card {
        grid-template-columns: minmax(0, 1fr);
    }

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

    .manage-trek-header {
        flex-direction: column;
        align-items: stretch;
        gap: 1rem;
    }

    .add-trek-btn {
        margin-left: 0;
        align-self: flex-end;
    }

    .hidden-inputs {
        gap: 8px;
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

    .action-button,
    .view-button,
    .edit-button,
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

.completed-trek-card {
    grid-template-columns: 25% 75%;
}

</style>