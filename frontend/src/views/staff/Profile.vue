
<template>
    <div class="main-content" v-if="user">

        <div class="page-heading">
            <h2 class="dashboard-heading text-color-primary1">
                {{ user.name }}
            </h2>

            <span class="dashboard-text">
                {{ user.role }} account · joined {{ formatDate(user.created_at) }}
            </span>
        </div>

        <div
            v-if="actionMessage"
            class="action-message"
            :class="messageType"
        >
            {{ actionMessage }}
        </div>

        <div class="details-and-actions light-box-shadow">

            <!-- ACCOUNT DETAILS -->
            <div class="details">

                <div class="flex-row" style="align-items: center; gap: 1rem;">
                    <h3 class="details-heading text-color-text-primary3">
                        Account Details
                    </h3>

                    <span
                        v-if="user.status === 'staff_approved'"
                        class="active-widget"
                    >
                        Active Staff
                    </span>

                    <span
                        v-else-if="user.status === 'staff_pending'"
                        class="pending-widget"
                    >
                        Approval Pending
                    </span>

                    <span
                        v-else-if="user.status === 'staff_rejected' || user.status === 'blacklisted'"
                        class="red-widget"
                    >
                        {{ user.status === 'blacklisted' ? 'Blacklisted' : 'Rejected Staff' }}
                    </span>
                </div>

                <div class="info-items">

                    <div class="info-item">
                        <span class="text-color-text-primary4">Name:</span>
                        <span class="text-color-primary1">{{ user.name }}</span>
                    </div>

                    <div class="info-item">
                        <span class="text-color-text-primary4">Email:</span>
                        <span class="text-color-primary1">{{ user.email }}</span>
                    </div>

                    <div class="info-item">
                        <span class="text-color-text-primary4">Phone:</span>
                        <span class="text-color-primary1">{{ user.phone || 'N/A' }}</span>
                    </div>

                    <div class="info-item user-status">
                        <span class="text-color-text-primary4">Status:</span>
                        <span class="text-color-primary1">
                            {{ statusLabel }}
                        </span>
                    </div>

                    <div class="info-item user-role">
                        <span class="text-color-text-primary4">Role:</span>
                        <span class="text-color-primary1">{{ user.role }}</span>
                    </div>

                    <!-- APPROVED STAFF STATISTICS -->
                    <template v-if="user.status === 'staff_approved'">

                        <div class="info-item">
                            <span class="text-color-text-primary4">Active Treks:</span>
                            <span class="text-color-primary1">
                                {{ user.active_treks_count }}
                            </span>
                        </div>

                        <div class="info-item">
                            <span class="text-color-text-primary4">Upcoming Assigned Treks:</span>
                            <span class="text-color-primary1">
                                {{ user.upcoming_treks_count }}
                            </span>
                        </div>

                        <div class="info-item">
                            <span class="text-color-text-primary4">Assisted Treks:</span>
                            <span class="text-color-primary1">
                                {{ user.assisted_treks_count }}
                            </span>
                        </div>

                    </template>

                    <!-- BLACKLISTED STAFF STATISTICS -->
                    <div
                        v-else-if="user.status === 'blacklisted'"
                        class="info-item"
                    >
                        <span class="text-color-text-primary4">Assisted Treks:</span>
                        <span class="text-color-primary1">
                            {{ user.assisted_treks_count }}
                        </span>
                    </div>

                </div>

            </div>

            <!-- ACTIONS -->
            <div class="actions">
                <h3 class="text-color-text-primary3">Actions</h3>

                <div class="action-buttons">
                    <span class="text-color-text-primary4">
                        Keep your account information up to date.
                    </span>

                    <router-link
                        :to="`/staff/edit-profile/${user.id}`"
                        class="action-btn edit-btn"
                    >
                        Edit Profile
                    </router-link>
                </div>
            </div>

        </div>

    </div>

    <div v-else class="main-content">
        <div v-if="isLoading">
            Loading profile details...
        </div>

        <div v-else class="action-message error">
            {{ actionMessage || 'Unable to load profile details.' }}
        </div>
    </div>
</template>


<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const userId = route.params.id

const user = ref(null)
const isLoading = ref(true)

const actionMessage = ref('')
const messageType = ref('')


// STATUS LABEL
const statusLabel = computed(() => {
    if (!user.value) return ''

    const statuses = {
        staff_approved: 'Active Staff',
        staff_pending: 'Approval Pending',
        staff_rejected: 'Rejected Staff',
        blacklisted: 'Blacklisted'
    }

    return statuses[user.value.status] || user.value.status
})


// FORMAT DATE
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


// GET STAFF PROFILE
async function getProfile() {
    isLoading.value = true
    actionMessage.value = ''

    try {
        const response = await fetch(
            `/api/staff/profile/${userId}`,
            {
                method: 'GET',
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.error || data.message || 'Failed to load profile.'
            )
        }

        user.value = data.user

    } catch (error) {
        console.error('Profile error:', error)

        actionMessage.value = error.message
        messageType.value = 'error'

    } finally {
        isLoading.value = false
    }
}


onMounted(() => {
    getProfile()
})
</script>


<style scoped>

/* ================================
   PAGE LAYOUT
================================ */

.main-content {
    width: 100%;
    max-width: 1400px;
    margin: 1rem auto;
    padding: 0 1.5rem;
    box-sizing: border-box;
}

.page-heading {
    margin: 1.5rem 0 0.75rem;
}

.dashboard-heading {
    margin-bottom: 0.4rem;
}

.dashboard-text {
    text-transform: capitalize;
    font-size: 0.95rem;
    opacity: 0.8;
}


/* ================================
   DETAILS AND ACTIONS
================================ */

.details-and-actions {
    display: grid;
    grid-template-columns: minmax(0, 2fr) minmax(250px, 1fr);
    background-color: rgba(255,255,255,0.5);
    border-radius: 1rem;
    margin-top: 1rem;
    margin-bottom: 1rem;
    gap: 2rem;
    align-items: start;
}

.details,
.actions {
    min-width: 0;
    width: 100%;
}

.details {
    padding: 1.5rem;
    border: 1px solid var(--border-color);
}

.actions {
    padding: 1.5rem;
    border: 1px solid var(--border-color);
}

.details-heading {
    line-height: 1.4;
    margin: 0;
    color: var(--primary1);
}


/* ================================
   INFO ITEMS
================================ */

.info-items {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1.25rem 2rem;
    margin-top: 1.75rem;
}

.info-item {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: 0.35rem;
    min-width: 0;
    overflow-wrap: anywhere;
}

.info-item span:first-child {
    font-size: 0.9rem;
    font-weight: 600;
}

.info-item span:last-child {
    font-size: 0.95rem;
    font-weight: 500;
}

.user-status,
.user-role {
    text-transform: capitalize;
}


/* ================================
   STATUS WIDGETS
================================ */

.active-widget,
.red-widget,
.pending-widget {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    white-space: nowrap;
    line-height: 1.4;
}

.active-widget {
    background: linear-gradient(
        45deg,
        var(--support2),
        var(--support3)
    );
    color: white;
}

.red-widget {
    background-color: var(--red-strong);
    color: white;
}

.pending-widget {
    background-color: #f3c969;
    color: #684b0b;
}


/* ================================
   ACTIONS
================================ */

.actions h3 {
    margin: 0 0 1.25rem;
}

.action-buttons {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 0.85rem;
}

.action-buttons span {
    font-size: 0.85rem;
    line-height: 1.5;
}

.action-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    box-sizing: border-box;

    width: 100%;
    min-height: 42px;
    padding: 0.65rem 1rem;

    border: 1.5px solid;
    border-radius: 30px;

    font-family: inherit;
    font-size: 0.9rem;
    font-weight: 700;
    letter-spacing: 0.4px;

    text-align: center;
    text-decoration: none;
    cursor: pointer;
    transition: 0.2s ease;
}
.edit-btn {
    color: white;
    text-decoration: none;
    border-color: transparent;
    background: linear-gradient(
        135deg,
        var(--primary2),
        var(--primary4)
    );
}


/* ================================
   MESSAGES
================================ */

.action-message {
    padding: 0.85rem 1rem;
    margin-bottom: 1rem;
    border-radius: 8px;
    font-size: 0.9rem;
    font-weight: 600;
}

.action-message.error {
    color: var(--red-strong);
    background-color: rgba(220, 50, 50, 0.1);
}


/* ================================
   RESPONSIVE DESIGN
================================ */

@media (max-width: 900px) {

    .details-and-actions {
        grid-template-columns: 1fr;
        gap: 1.5rem;
    }

    .info-items {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }

}

@media (max-width: 600px) {

    .main-content {
        padding: 0 0.75rem;
    }

    .page-heading {
        margin: 1rem 0 1.5rem;
    }

    .details,
    .actions {
        padding: 1.1rem;
    }

    .info-items {
        grid-template-columns: 1fr;
        gap: 1rem;
        margin-top: 1.25rem;
    }

    .info-item {
        gap: 0.3rem;
    }

    .active-widget,
    .red-widget,
    .pending-widget {
        font-size: 0.65rem;
        padding: 4px 9px;
    }

}

@media (max-width: 380px) {

    .flex-row {
        flex-wrap: wrap;
    }

    .details,
    .actions {
        padding: 0.9rem;
    }

    .action-btn {
        font-size: 0.85rem;
    }

}

</style>