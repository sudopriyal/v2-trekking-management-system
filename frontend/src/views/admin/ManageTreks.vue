<template>

<div class="main-content">

    <div class="manage-trek-header">

        <div>

            <h3 class="dashboard-heading">
                Manage Treks
            </h3>

            <div class="dashboard-text">
                Review every trek, open bookings, assign staff and edit details from one place.
            </div>

        </div>

        <router-link
            to="/admin/add-edit-trek"
            class="add-trek-btn three-gradient-text gradient-border"
        >
            + Add New Trek
        </router-link>

    </div>


    <div class="hidden-inputs flex-row">

        <div
            class="hidden-input"
            :class="{ active: selectedType === 'open_treks' }"
            @click="showTrekList('open_treks')"
        >
            Open Treks ({{ openTreksCount }})
        </div>


        <div
            class="hidden-input"
            :class="{ active: selectedType === 'upcoming_treks' }"
            @click="showTrekList('upcoming_treks')"
        >
            Upcoming Treks ({{ upcomingTreksCount }})
        </div>


        <div
            class="hidden-input"
            :class="{ active: selectedType === 'closed_treks' }"
            @click="showTrekList('closed_treks')"
        >
            Closed Treks ({{ closedTreksCount }})
        </div>


        <div
            class="hidden-input"
            :class="{ active: selectedType === 'completed_treks' }"
            @click="showTrekList('completed_treks')"
        >
            Completed Treks ({{ completedTreksCount }})
        </div>

    </div>

    <div class="trek-search">
        <input
            type="text"
            v-model="searchQuery"
            placeholder="Search treks by name or ID..."
            class="search-input"
        />
    </div>

    <!-- Trek cards -->

    <div class="trek-card-container">

        <div
            v-for="(trek, index) in selectedTreks"
            :key="trek.id"
            class="trek-card"
        >

            <!-- Image -->

            <img
                :src="trekImages[(trek.id - 1) % 3]"
                :alt="trek.name"
                class="trek-card-image"
            >

            <!-- Status row -->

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


            <!-- Trek name + description -->

            <div class="trek-card-content">

                <h3 class="dashboard-heading">
                    {{ trek.name }}
                </h3>

                <div class="dashboard-text">
                    {{ trek.description }}
                </div>

            </div>

            <!-- Trek details -->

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

            <!-- Buttons -->

            <div class="trek-card-buttons">

                <!-- Action button -->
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
                >
                    Close Registrations
                </button>
            
                <button
                    v-else-if="trek.status === 'closed'"
                    class="action-button"
                >
                    Mark Completed
                </button>
            
            
                <!-- View Details - always available -->
                <router-link
                    :to="`/admin/manage-trek/${trek.id}`"
                    class="view-button"
                >
                    View Details
                </router-link>
            
            
                <!-- Edit - only for pending -->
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

</div>

</template>

<script setup>

import { ref, onMounted, watch } from 'vue'
import image1 from '../../assets/1.svg'
import image2 from '../../assets/2.svg'
import image3 from '../../assets/3.svg'

const actionMessage = ref('')
const actionMessageType = ref('')

const trekImages = [
    image1,
    image2,
    image3
]

const trekData = ref({

    open_treks: [],
    upcoming_treks: [],
    closed_treks: [],
    completed_treks: []

})


const selectedType = ref('open_treks')

const selectedTreks = ref([])

const openTreksCount = ref(0)
const upcomingTreksCount = ref(0)
const closedTreksCount = ref(0)
const completedTreksCount = ref(0)

const searchQuery = ref('')

watch(searchQuery, () => {
    filterTreks()
})


async function getTreks(){

    try{

        const response = await fetch(
            '/api/admin/manage-treks',
            {
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok){

            throw new Error(
                data.message || 'Failed to load treks'
            )

        }

        trekData.value = data

        openTreksCount.value =
            data.open_treks.length

        upcomingTreksCount.value =
            data.upcoming_treks.length

        closedTreksCount.value =
            data.closed_treks.length

        completedTreksCount.value =
            data.completed_treks.length

        filterTreks()

    }

    catch (error){

        console.error(
            'Trek error:',
            error
        )

    }

}

function filterTreks() {

    const query = searchQuery.value.trim().toLowerCase()

    const treksList = trekData.value[selectedType.value]

    if (!query) {
        selectedTreks.value = treksList
        return
    }

    selectedTreks.value = treksList.filter(trek =>
        trek.name.toLowerCase().includes(query) ||
        String(trek.id) === query
    )
}

function showTrekList(type) {
    selectedType.value = type
    filterTreks()
}

async function openRegistrations(trekId) {

    try {
        const response = await fetch(
            `/api/admin/open-registrations/${trekId}`,
            {
                method: 'POST',
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            window.dispatchEvent(
                new CustomEvent('global-alert', {
                    detail: {
                        message: data.message || 'Unable to open registrations.',
                        type: 'error'
                    }
                })
            )
            return
        }

        window.dispatchEvent(
            new CustomEvent('global-alert', {
                detail: {
                    message: data.message,
                    type: 'success'
                }
            })
        )

        await getTreks()

    } catch (error) {
        console.error('Open Registrations Error:', error)

        window.dispatchEvent(
            new CustomEvent('global-alert', {
                detail: {
                    message: 'Something went wrong. Please try again.',
                    type: 'error'
                }
            })
        )
    }
}

onMounted(() =>{

    getTreks()

})

async function deleteTrek(trekId) {
    const response = await fetch(
        `/api/admin/delete-trek/${trekId}`,
        {
            method: 'DELETE',
            credentials: 'include'
        }
    )

    const data = await response.json()

    if (!response.ok) {
        console.error(data.message)
        return
    }

    console.log(data.message)

    await getTreks()
}

</script>


<style scoped>

.main-content {
    margin: 1rem;
    min-width: 0;
}

/* ---------- Header ---------- */

.manage-trek-header {
    display: flex;
    align-items: flex-start;
    gap: 1rem;
}

.add-trek-btn {
    display: inline-block;
    margin-left: auto;
    padding: 6px 14px;
    border-radius: 15px;
    background: transparent;
    height: max-content;
    flex-shrink: 0;

    text-decoration: none;
    font-weight: 500;

    transition:
        transform 0.2s ease,
        background 0.2s ease;
}

.add-trek-btn:hover {
    transform: translateY(-2px);
    background: rgba(255, 255, 255, 0.25);
}

/* ---------- Trek Filters ---------- */

.hidden-inputs {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 1.5rem;
}

/* ---------- Trek Card Container ---------- */

.trek-card-container {
    margin-top: 2rem;
    display: flex;
    flex-direction: column;
    gap: 2rem;
}

/* ---------- Trek Card: Desktop ---------- */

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

/* ---------- Image ---------- */

.trek-card-image {
    grid-column: 1;
    grid-row: 1 / -1;

    width: 100%;
    height: 100%;
    min-height: 290px;
    object-fit: cover;
}

/* ---------- Status ---------- */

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

/* ---------- Trek Content ---------- */

.trek-card-content {
    grid-column: 2;
    grid-row: 2;

    min-width: 0;
    padding: 0 1.5rem;
}

.trek-card-content .dashboard-text {
    overflow-wrap: anywhere;
}

/* ---------- Trek Details ---------- */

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

/* ---------- Buttons ---------- */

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

/* Action Button */

.action-button {
    border: none;
    background: linear-gradient(
        135deg,
        var(--support3),
        var(--primary3)
    );
    color: white;
}

/* View Details */

.view-button {
    color: white;
    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--primary4)
    );
}

/* Edit Trek */

.edit-button {
    color: var(--primary2);
    border: 1.5px solid var(--primary2);
}

.edit-button:hover {
    color: var(--white);
    background-color: var(--primary2);
}

/* Delete Trek */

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

/* General Button Hover */

.action-button:hover,
.view-button:hover,
.edit-button:hover,
.delete-button:hover {
    transform: translateY(-2px);
}

.trek-search {
    margin-top: 1.5rem;
    width: 100%;
    max-width: 400px;
}

/* =================================
   TABLETS
================================= */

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

/* =================================
   MOBILE
================================= */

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

/* Very narrow phones */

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