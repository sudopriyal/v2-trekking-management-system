<template>

    <div class="main-content">

        <div class="staff-dashboard-header">
            <div>
                <h2 class="dashboard-heading">
                    Welcome, {{ user.name }}
                </h2>
                <div class="dashboard-text">
                    Your assigned routes and participant load for this season.
                </div>
            </div>
        </div>

        <div class="assigned-treks-summary">

            <span class="dashboard-heading">
                Assigned Treks:
            </span>

            <span class="dashboard-heading">
                {{ displayedAssignedCount }}
            </span>

        </div>


        <!-- STAT CARDS -->

        <div class="staff-stats-container">

            <!-- Upcoming Treks -->
            <div class="staff-stat-card">

                <div class="staff-stat-icon upcoming-icon">
                    <i class="bi bi-calendar-event"></i>
                </div>

                <div class="staff-stat-info">
                    <div class="staff-stat-value">
                        {{ statistics.upcoming_count }}
                    </div>

                    <div class="staff-stat-label">
                        Upcoming Treks
                    </div>
                </div>

            </div>


            <!-- Active Treks -->
            <div class="staff-stat-card">

                <div class="staff-stat-icon active-icon">
                    <i class="bi bi-compass"></i>
                </div>

                <div class="staff-stat-info">
                    <div class="staff-stat-value">
                        {{ statistics.active_count }}
                    </div>

                    <div class="staff-stat-label">
                        Active Treks
                    </div>
                </div>

            </div>


            <!-- Completed Treks -->

            <router-link
                to="/staff/trek-history"
                class="staff-stat-card completed-stat-link"
            >

                <div class="staff-stat-icon completed-icon">
                    <i class="bi bi-check-circle"></i>
                </div>

                <div class="staff-stat-info">
                    <div class="staff-stat-value">
                        {{ statistics.completed_count }}
                    </div>

                    <div class="staff-stat-label">
                        Completed Treks
                    </div>
                </div>

            </router-link>


            <!-- Participants -->
            <div class="staff-stat-card">

                <div class="staff-stat-icon participants-icon">
                    <i class="bi bi-people"></i>
                </div>

                <div class="staff-stat-info">
                    <div class="staff-stat-value">
                        {{ statistics.participant_count }}
                    </div>

                    <div class="staff-stat-label">
                        Participants
                    </div>
                </div>

            </div>

        </div>


        <!-- ASSIGNED TREKS SECTION -->

        <section class="assigned-treks-section">

            <div class="assigned-treks-heading">
                <h3>Assigned Treks</h3>
                <p>Manage and track your assigned treks.</p>
            </div>

            <!-- FILTER ROW -->

            <div class="trek-filter-row">

                <div class="hidden-inputs flex-row">

                    <div
                        class="hidden-input"
                        :class="{ active: selectedTrekCategory === 'open' }"
                        @click="selectedTrekCategory = 'open'"
                    >
                        Open Treks ({{ treks.open.length }})
                    </div>

                    <div
                        class="hidden-input"
                        :class="{ active: selectedTrekCategory === 'closed' }"
                        @click="selectedTrekCategory = 'closed'"
                    >
                        Closed Treks ({{ treks.closed.length }})
                    </div>

                    <div
                        class="hidden-input"
                        :class="{ active: selectedTrekCategory === 'upcoming' }"
                        @click="selectedTrekCategory = 'upcoming'"
                    >
                        Upcoming Treks ({{ treks.upcoming.length }})
                    </div>

                </div>

                <router-link
                    to="/staff/trek-history"
                    class="trek-history-button"
                >
                    <i class="bi bi-clock-history"></i>
                    Your Completed Treks
                </router-link>

            </div>


            <!-- LOADING -->

            <div v-if="loading" class="loading-container">
                <div class="spinner-border"></div>
                <p>Loading treks...</p>
            </div>


            <!-- ERROR -->

            <div v-else-if="error" class="error-container">
                <p>{{ error }}</p>
            </div>


            <div v-else-if="selectedTreks.length === 0" class="empty-state">

                <div class="empty-state-icon">
                    <i class="bi bi-trek"></i>
                </div>

                <h3>
                    {{
                        selectedTrekCategory === 'open'
                            ? 'No Open Treks'
                            : selectedTrekCategory === 'closed'
                                ? 'No Closed Treks'
                                : 'No Upcoming Treks'
                    }}
                </h3>

                <p>
                    {{
                        selectedTrekCategory === 'open'
                            ? 'Treks with open registrations will appear here.'
                            : selectedTrekCategory === 'closed'
                                ? 'Treks with closed registrations will appear here.'
                                : 'Your upcoming assigned treks will appear here.'
                    }}
                </p>

            </div>


            <div
                v-else
                class="trek-card-container"
            >

                <div
                    v-for="trek in selectedTreks"
                    :key="trek.id"
                    class="trek-card"
                >

                    <!-- Image -->

                    <img
                        :src="trekImages[(trek.id - 1) % 3]"
                        :alt="trek.name"
                        class="trek-card-image"
                    >


                    <!-- Status Row -->

                    <div class="trek-card-status">

                        <div class="trek-card-tags trek-card-uppercase">

                            <!-- Open -->

                            <span
                                v-if="trek.status === 'open'"
                                class="text-color-white two-gradient-background"
                            >
                                Active
                            </span>


                            <!-- Closed -->

                            <span
                                v-else-if="trek.status === 'closed'"
                                class="text-color-white two-gradient-background"
                            >
                                Closed
                            </span>


                            <!-- Completed -->

                            <span
                                v-else-if="trek.status === 'completed'"
                                class="text-color-white two-gradient-background"
                            >
                                Completed
                            </span>


                            <!-- Upcoming -->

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


                        <!-- Booking Status -->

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


                    <!-- Trek Name + Description -->

                    <div class="trek-card-content">

                        <h3 class="dashboard-heading">
                            {{ trek.name }}
                        </h3>

                        <div class="dashboard-text">
                            {{ trek.description }}
                        </div>

                    </div>


                    <!-- Trek Details -->

                    <div class="trek-card-details flex-column">

                        <div class="flex-row">

                            <span>
                                Location: {{ trek.location }}
                            </span>

                            <span>
                                Participants: {{ trek.participant_count }} / {{ trek.total_slots }}
                            </span>

                        </div>


                        <div class="flex-row">

                            <span>
                                Dates:
                                {{ formatDate(trek.start_date) }}
                                -
                                {{ formatDate(trek.end_date) }}
                            </span>

                            <span>
                                Slots: {{ trek.total_slots }}
                            </span>

                        </div>

                    </div>


                    <!-- Staff Action Buttons -->

                    <div class="trek-card-buttons">

                        <button
                            v-if="trek.status === 'pending'"
                            class="action-button"
                            @click="openRegistrations(trek.id)"
                        >
                            Open Registrations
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
                            Mark as Completed
                        </button>


                        <router-link
                            :to="`/staff/manage-trek/${trek.id}`"
                            class="view-button"
                        >
                            View Details
                        </router-link>

                    </div>

                </div>

            </div>

        </section>

    </div>

</template>




<script setup>

import { ref, computed, onMounted } from 'vue'

import image1 from '../../assets/1.svg'
import image2 from '../../assets/2.svg'
import image3 from '../../assets/3.svg'


const props = defineProps({
    userId: {
        type: Number,
        required: true
    }
})


const user = ref({})

const statistics = ref({
    assigned_count: 0,
    upcoming_count: 0,
    active_count: 0,
    completed_count: 0,
    participant_count: 0
})

const treks = ref({
    upcoming: [],
    open: [],
    closed: [],
    completed: []
})

const loading = ref(true)
const error = ref('')

const selectedTrekCategory = ref('open')


const trekImages = [
    image1,
    image2,
    image3
]


const fetchDashboard = async () => {

    try {

        loading.value = true
        error.value = ''

        const response = await fetch(
            `/api/staff/dashboard/${props.userId}`,
            {
                method: 'GET',
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.message || data.error || 'Failed to load dashboard.'
            )
        }

        treks.value = data.treks
        user.value = data.user
        statistics.value = data.statistics
        treks.value = data.treks

    } catch (err) {

        console.error('Dashboard error:', err)
        error.value = err.message

    } finally {

        loading.value = false

    }

}


const selectedTreks = computed(() => {

    const selected = selectedTrekCategory.value === 'open'
        ? treks.value.open
        : selectedTrekCategory.value === 'closed'
            ? treks.value.closed
            : treks.value.upcoming

    return [...selected].sort((a, b) => {
        return new Date(a.start_date) - new Date(b.start_date)
    })

})


const displayedAssignedCount = computed(() => {

    return statistics.value.assigned_count

})


// FORMAT DATE

const formatDate = (date) => {

    if (!date) return ''

    return new Date(date).toLocaleDateString('en-IN', {
        day: '2-digit',
        month: 'short',
        year: 'numeric'
    })

}


// OPEN REGISTRATIONS

const openRegistrations = async (trekId) => {

    await updateTrekStatus(
        trekId,
        'open-registrations'
    )

}


// CLOSE REGISTRATIONS

const closeRegistrations = async (trekId) => {

    await updateTrekStatus(
        trekId,
        'close-registrations'
    )

}


// MARK TREK COMPLETED

const markCompleted = async (trekId) => {

    await updateTrekStatus(
        trekId,
        'mark-completed'
    )

}


// UPDATE TREK STATUS

const updateTrekStatus = async (trekId, action) => {

    try {

        const response = await fetch(
            `/api/staff/${action}/${trekId}`,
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

        window.dispatchEvent(new CustomEvent('global-alert', {
            detail: {
                message: data.message,
                type: 'success'
            }
        }))

        await fetchDashboard()

    } catch (err) {

        console.error('Trek status update error:', err)

        window.dispatchEvent(new CustomEvent('global-alert', {
            detail: {
                message: err.message,
                type: 'danger'
            }
        }))

    }

}


// INITIAL LOAD

onMounted(() => {
    fetchDashboard()
})

</script>


<style scoped>

.main-content {
    margin: 1rem;
    min-width: 0;
}


.staff-dashboard-header {
    display: flex;
    align-items: flex-start;
    margin-bottom: 1.5rem;
    margin-left: 1rem;
}


.assigned-treks-summary {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 1.5rem 0;
    margin-left: 1rem;
}


.staff-stats-container {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1.25rem;
    margin: 1.5rem 0 2.5rem;
}

.staff-stat-card {
    display: flex;
    align-items: center;
    gap: 1rem;
    min-width: 0;
    padding: 1.5rem;
    background: white;
    border: 1.5px solid var(--bg2);
    border-radius: 1.25rem;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
    transition: 0.25s ease;
}

.staff-stat-card:hover {
    transform: translateY(-3px);
    border-color: var(--bg1);
}

.staff-stat-icon {
    width: 48px;
    height: 48px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 14px;
    font-size: 1.4rem;
}

.upcoming-icon {
    color: #3B82F6;
    background: rgba(59, 130, 246, 0.12);
}

.active-icon {
    color: #10B981;
    background: rgba(16, 185, 129, 0.12);
}

.completed-icon {
    color: #8B5CF6;
    background: rgba(139, 92, 246, 0.12);
}

.participants-icon {
    color: #D97706;
    background: rgba(245, 158, 11, 0.12);
}

.staff-stat-info {
    min-width: 0;
}

.staff-stat-value {
    font-size: 1.8rem;
    font-weight: 700;
    line-height: 1.2;
    color: var(--text-primary1);
}

.staff-stat-label {
    margin-top: 5px;
    font-size: 0.9rem;
    color: var(--text-primary3);
}


.assigned-treks-section {
    margin-top: 2rem;
}

.assigned-treks-heading {
    margin-bottom: 1rem;
    margin-left: 1rem;
}


.empty-treks {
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



.dashboard-loading,
.dashboard-error {
    padding: 2rem;
    text-align: center;
}

.dashboard-error {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1rem;
}


@media (max-width: 1100px) {
    .staff-stats-container {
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


@media (max-width: 600px) {
    .main-content {
        margin: 0.75rem;
    }

    .staff-dashboard-header {
        flex-direction: column;
    }

    .staff-stats-container {
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.75rem;
    }

    .staff-stat-card {
        padding: 1rem;
        gap: 0.65rem;
    }

    .staff-stat-icon {
        width: 38px;
        height: 38px;
        font-size: 1.1rem;
    }

    .staff-stat-value {
        font-size: 1.4rem;
    }

    .staff-stat-label {
        font-size: 0.78rem;
    }

    .trek-filter-row {
        align-items: stretch;
    }

    .trek-history-button {
        width: 100%;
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

.completed-stat-link {
    text-decoration: none;
    cursor: pointer;
    color: inherit;
}

.completed-stat-link:hover {
    transform: translateY(-3px);
    border-color: var(--bg1);
}

.trek-filter-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
    margin: 0.75rem 0 1.5rem;
}

.trek-history-button {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 10px 20px;
    border-radius: 20px;
    text-decoration: none;
    font-weight: 600;
    color: white;
    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--primary4)
    );
    transition: 0.2s ease;
}

.trek-history-button:hover {
    transform: translateY(-2px);
}

</style>