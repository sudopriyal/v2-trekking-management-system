
<template>

    <div class="main-content">

        <div class="assigned-treks-section">

            <div class="assigned-treks-heading">

                <div>
                    <h3 class="dashboard-heading">
                        Your Completed Treks
                    </h3>

                    <div class="dashboard-text">
                        Revisit the treks you have successfully completed.
                    </div>
                </div>

                <router-link
                    to="/staff/dashboard"
                    class="back-btn"
                >
                    ← Back to Dashboard
                </router-link>

            </div>


            <div
                v-if="loading"
                class="dashboard-loading"
            >
                Loading your trek history...
            </div>


            <div
                v-else-if="error"
                class="dashboard-error"
            >
                <p>{{ error }}</p>

                <button
                    class="action-button"
                    @click="fetchTrekHistory"
                >
                    Try Again
                </button>
            </div>


            <div
                v-else-if="completedTreks.length === 0"
                class="empty-treks"
            >

                <i class="bi bi-mountain"></i>

                <h3 class="dashboard-heading">
                    No Completed Treks Yet
                </h3>

                <div class="dashboard-text">
                    Your completed treks will appear here.
                </div>

            </div>


            <div
                v-else
                class="trek-card-container"
            >

                <div
                    v-for="trek in completedTreks"
                    :key="trek.id"
                    class="trek-card"
                >

                    <img
                        :src="trekImages[(trek.id - 1) % 3]"
                        :alt="trek.name"
                        class="trek-card-image"
                    >


                    <div class="trek-card-status">

                        <div class="trek-card-tags trek-card-uppercase">

                            <span class="text-color-white two-gradient-background">
                                Completed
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
                                <span class="text-color-primary1 background-color-bg3">
                                    • Trek finished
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


                    <div class="trek-card-buttons">

                        <router-link
                            :to="`/staff/manage-trek/${trek.id}`"
                            class="view-button"
                        >
                            View Details
                        </router-link>

                    </div>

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

const props = defineProps({
    userId: {
        type: Number,
        required: true
    }
})


const trekImages = [
    image1,
    image2,
    image3
]


const user = ref({})

const completedTreks = ref([])

const loading = ref(true)
const error = ref('')


const fetchTrekHistory = async () => {

    try {

        loading.value = true
        error.value = ''

        const response = await fetch(
            `/api/staff/trek-history/${props.userId}`,
            {
                method: 'GET',
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.message || data.error || 'Failed to load trek history.'
            )
        }

        user.value = data.user
        completedTreks.value = [...data.treks].sort((a, b) => {
            return new Date(b.end_date) - new Date(a.end_date)
        })

    } catch (err) {

        console.error('Trek history error:', err)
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


onMounted(() => {
    fetchTrekHistory()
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


.assigned-treks-section {
    margin-top: 2rem;
}

.assigned-treks-heading {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 1.5rem;
    margin-bottom: 1.5rem;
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

.view-button {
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

    color: white;
    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--primary4)
    );
}

.view-button:hover {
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

.action-button {
    padding: 10px 20px;
    border: none;
    border-radius: 20px;

    font-family: inherit;
    font-size: 14px;
    font-weight: 600;

    color: white;
    background: linear-gradient(
        135deg,
        var(--support3),
        var(--primary3)
    );

    cursor: pointer;
    transition: 0.2s ease;
}

.action-button:hover {
    transform: translateY(-2px);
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

    .assigned-treks-heading {
        align-items: flex-start;
        flex-direction: column;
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

    .trek-card-buttons {
        grid-column: 1;
        grid-row: 5;

        border-left: none;
        border-top: 1px solid rgba(0, 0, 0, 0.1);

        display: flex;
        flex-direction: column;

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

</style>