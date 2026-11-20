<template>

<div class="main-content">
    <div>
        <h3 class="dashboard-heading">Manage Trekkers</h3>
        <div class="dashboard-text">Trekker accounts, split by whether they can still book treks.</div>
    </div>

    <div class="hidden-inputs flex-row">

        <div
            class="hidden-input"
            :class="{ active: selectedType === 'active_trekkers' }"
            @click="showTrekkersList('active_trekkers')"
        >
            Active Trekkers ({{ activeTrekkersCount }})
        </div>

        <div
            class="hidden-input"
            :class="{ active: selectedType === 'blacklisted_trekkers' }"
            @click="showTrekkersList('blacklisted_trekkers')"
        >
            Blacklisted Trekkers ({{ blacklistedTrekkersCount }})
        </div>

    </div>

    <div class="trekker-search">
        <input
            type="text"
            v-model="searchQuery"
            placeholder="Search trekkers by name or ID..."
            class="search-input"
        />
    </div>

    <div class="data-table-container">

        <table v-if="selectedTrekkers.length" class="data-table">

            <thead>
                <tr>
                    <th>Trekker Name</th>
                    <th>Phone</th>
                    <th>Joined On:</th>
                    <th>Status</th>
                    <th>Profile</th>
                </tr>
            </thead>

            <tbody>

                <tr
                    v-for="trekker in selectedTrekkers"
                    :key="trekker.id"
                >

                    <td>
                        <div class="trekker-info flex-row">
                            <div>
                                <button class="profile-btn">
                                    {{ getInitials(trekker.name) }}
                                </button>
                            </div>
                            <div>
                                <strong>{{ trekker.name }}</strong>
                                <span>{{ trekker.email }}</span>
                            </div>
                        </div>
                    </td>

                    <td>
                        {{ trekker.phone }}
                    </td>

                    <td>
                        {{ formatDate(trekker.created_at) }}
                    </td>

                    <td>
                        <span
                            class="status"
                            :class="trekker.status"
                        >
                            {{ trekker.status.replace('_', ' ') }}
                        </span>
                    </td>

                    <td>
                        <router-link
                            :to="`/admin/manage-trekker/${trekker.id}`"
                            class="view-link"
                        >
                            View →
                        </router-link>
                    </td>

                </tr>

            </tbody>

        </table>

        <div
            class="no-data"
            v-else
        >
            No Trekker found.
        </div>

    </div>

</div>

</template>

<script setup>

import { ref, onMounted, watch } from 'vue'

const activeTrekkers = ref([])
const activeTrekkersCount = ref(0)
const blacklistedTrekkers = ref([])
const blacklistedTrekkersCount = ref(0)

const selectedType = ref('active_trekkers')
const selectedTrekkers = ref([])

const searchQuery = ref('')

watch(searchQuery, () => {
    filterTrekkers()
})

function getInitials(name) {

    if (!name) {
        return 'U'
    }

    const words = name
        .trim()
        .split(/\s+/)

    if (words.length === 1) {
        return words[0]
            .charAt(0)
            .toUpperCase()
    }

    return (
        words[0].charAt(0) +
        words[words.length - 1].charAt(0)
    ).toUpperCase()
}

async function getTrekkers() {

    const response = await fetch(
        '/api/admin/manage-trekkers',
        {
            credentials: 'include'
        }
    )

    const data = await response.json()

    activeTrekkers.value = data.active_trekkers
    blacklistedTrekkers.value = data.blacklisted_trekkers

    activeTrekkersCount.value = activeTrekkers.value.length
    blacklistedTrekkersCount.value = blacklistedTrekkers.value.length

    // Set the initial table
    filterTrekkers()
}


function filterTrekkers() {

    const query = searchQuery.value.trim().toLowerCase()

    const trekkersList = selectedType.value === 'active_trekkers'
        ? activeTrekkers.value
        : blacklistedTrekkers.value

    if (!query) {
        selectedTrekkers.value = trekkersList
        return
    }

    selectedTrekkers.value = trekkersList.filter(trekker =>
        trekker.name.toLowerCase().includes(query) ||
        String(trekker.id) === query
    )
}

function showTrekkersList(type) {
    selectedType.value = type
    filterTrekkers()
}


function formatDate(date) {

    if (!date) return ''

    return new Date(date).toLocaleDateString('en-GB', {
        day: '2-digit',
        month: 'short',
        year: 'numeric'
    })
}


onMounted(() => {
    getTrekkers()
})

</script>

<style scoped>

.main-content{
    margin: 1rem;
}

.status.active {
    background: var(--green-light);
    color: var(--green-strong);
}

.status.blacklisted {
    background: var(--red-light);
    color: var(--red-strong);
}

/* Initials Profile Icon */

.profile-btn {
    width: 44px;
    height: 44px;

    display: flex;
    align-items: center;
    justify-content: center;

    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--support2)
    );

    color: white;
    border: 1.5px solid rgba(255,255,255,0.3);
    border-radius: 50%;

    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
}

.profile-btn:hover {
    transform: scale(1.05);
}

.trekker-info{
    gap: 1rem;
}

.trekker-search {
    margin-top: 1.5rem;
    width: 100%;
    max-width: 400px;
}

</style>