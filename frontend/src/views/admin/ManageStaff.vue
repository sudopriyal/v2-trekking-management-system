<template>
<div class="main-content">
    <div>
        <h3 class="dashboard-heading">
            Manage Staff
        </h3>

        <div class="dashboard-text">
            Review new registrations and oversee every working, rejected or blacklisted guide.
        </div>
    </div>

    <div class="hidden-inputs flex-row">

        <div
            class="hidden-input"
            :class="{ active: selectedType === 'registrations' }"
            @click="showStaffList('registrations')"
        >
            Registrations ({{ pendingStaffCount }})
        </div>

        <div
            class="hidden-input"
            :class="{ active: selectedType === 'active_staff' }"
            @click="showStaffList('active_staff')"
        >
            Active Staff ({{ activeStaffCount }})
        </div>

        <div
            class="hidden-input"
            :class="{ active: selectedType === 'rejected_staff' }"
            @click="showStaffList('rejected_staff')"
        >
            Rejected ({{ rejectedStaffCount }})
        </div>

        <div
            class="hidden-input"
            :class="{ active: selectedType === 'blacklisted_staff' }"
            @click="showStaffList('blacklisted_staff')"
        >
            Blacklisted ({{ blacklistedStaffCount }})
        </div>

    </div>

    <div class="staff-search">
        <input
            type="text"
            v-model="searchQuery"
            placeholder="Search staff by name or ID..."
            class="search-input"
        />
    </div>

    <div class="data-table-container">

        <table v-if="selectedStaff.length" class="data-table">

            <thead>
                <tr>
                    <th>Staff Member</th>
                    <th>Phone</th>
                    <th v-if="selectedType === 'registrations' || selectedType === 'rejected_staff'">Registered On:</th>
                    <th>Status</th>
                    <th>Profile</th>
                </tr>
            </thead>

            <tbody>

                <tr
                    v-for="staff in selectedStaff"
                    :key="staff.id"
                >

                    <td>
                        <strong>{{ staff.name }}</strong>
                        <span>{{ staff.email }}</span>
                    </td>

                    <td>
                        {{ staff.phone }}
                    </td>

                    <td v-if="selectedType === 'registrations' || selectedType === 'rejected_staff'">
                        {{ formatDate(staff.created_at) }}
                    </td>

                    <td>
                        <span
                            class="status"
                            :class="staff.status"
                        >
                            {{ staff.status.replace('_', ' ') }}
                        </span>
                    </td>

                    <td>
                        <router-link
                            :to="`/admin/manage-staff/${staff.id}`"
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
            No staff found.
        </div>
    
    </div>

</div>
</template>

<script setup>

import { ref, onMounted, watch } from 'vue'

const staffData = ref({
    registrations: [],
    active_staff: [],
    rejected_staff: [],
    blacklisted_staff: []
})

const selectedType = ref('registrations')
const selectedStaff = ref([])
const activeStaffCount = ref(0)
const pendingStaffCount = ref(0)
const rejectedStaffCount = ref(0)
const blacklistedStaffCount = ref(0)

const searchQuery = ref('')

watch(searchQuery, () => {
    filterStaff()
})

async function getStaff() {

    try {

        const response = await fetch(
            '/api/admin/manage-staff',
            {
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.message || "Failed to load staff"
            )
        }

        staffData.value = data

        activeStaffCount.value = data.active_staff.length
        pendingStaffCount.value = data.registrations.length
        rejectedStaffCount.value = data.rejected_staff.length
        blacklistedStaffCount.value = data.blacklisted_staff.length
        filterStaff()

        console.log("Staff data:", data)

    }
    catch (error) {

        console.error(
            "Staff error:",
            error
        )

    }
}


function filterStaff() {
    const query = searchQuery.value.trim().toLowerCase()

    const staffList = staffData.value[selectedType.value]

    if (!query) {
        selectedStaff.value = staffList
        return
    }

    selectedStaff.value = staffList.filter(staff =>
        staff.name.toLowerCase().includes(query) ||
        String(staff.id).includes(query)
    )
}

function showStaffList(type) {
    selectedType.value = type
    filterStaff()
}


onMounted(() => {
    getStaff()
})

function formatDate(date) {

    if (!date) {
        return ''
    }

    return new Date(date).toLocaleDateString('en-GB', {
        day: '2-digit',
        month: 'short',
        year: 'numeric'
    })
}

</script>

<style scoped>

.main-content{
    margin: 1rem;
}

/* Pending */

.status.staff_pending {
    background: var(--orange-light);
    color: var(--orange-strong);
}

/* Approved */

.status.staff_approved {
    background: var(--green-light);
    color: var(--green-strong);
}

/* Rejected */

.status.staff_rejected {
    background: var(--red-light);
    color: var(--red-strong);
}

/* Blacklisted */

.status.blacklisted {
    background: var(--red-light);
    color: var(--red-strong);
}

.staff-search {
    margin-top: 1.5rem;
    width: 100%;
    max-width: 400px;
}

</style>