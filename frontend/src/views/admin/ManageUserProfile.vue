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

        <div
            class="details-and-actions light-box-shadow"
            :class="{ 'no-actions': user.status === 'blacklisted' || user.status === 'staff_rejected' }"
        >

            <div class="details">

                <div class="flex-row" style="align-items: center; gap: 1rem;">
                    <h3 class="details-heading text-color-text-primary3">Account Details</h3>

                    <!-- Active Trekker -->
                    <span
                        v-if="user.role === 'trekker' && user.status === 'active'"
                        class="active-widget"
                    >
                        Active Trekker
                    </span>

                    <!-- Active Staff -->
                    <span
                        v-else-if="user.role === 'staff' && user.status === 'staff_approved'"
                        class="active-widget"
                    >
                        Active Staff
                    </span>

                    <!-- Rejected Staff -->
                    <span
                        v-else-if="user.role === 'staff' && user.status === 'staff_rejected'"
                        class="red-widget"
                    >
                        Rejected Staff
                    </span>

                    <!-- Blacklisted -->
                    <span
                        v-else-if="user.status === 'blacklisted'"
                        class="red-widget"
                    >
                        Blacklisted
                    </span>
                </div>
                <div class="info-items">
                    <div class="info-item">
                        <span class="text-color-text-primary4">Name: </span>
                        <span class="text-color-primary1">{{ user.name}}</span>
                    </div>
                    <div class="info-item">
                        <span class="text-color-text-primary4">Email: </span>
                        <span class="text-color-primary1">{{ user.email}}</span>
                    </div>
                    <div class="info-item">
                        <span class="text-color-text-primary4">Phone: </span>
                        <span class="text-color-primary1">{{ user.phone}}</span>
                    </div>
                    <div class="info-item user-status">
                        <span class="text-color-text-primary4">Status: </span>
                    
                        <span class="text-color-primary1">
                            <!-- Blacklisted: applies to both roles -->
                            <template v-if="user.status === 'blacklisted'">
                                Blacklisted
                            </template>
                    
                            <!-- Trekker statuses -->
                            <template v-else-if="user.role === 'trekker'">
                                <template v-if="user.status === 'active'">
                                    Active Trekker
                                </template>
                            </template>
                    
                            <!-- Staff statuses -->
                            <template v-else-if="user.role === 'staff'">
                                <template v-if="user.status === 'staff_approved'">
                                    Active Staff
                                </template>
                    
                                <template v-else-if="user.status === 'staff_pending'">
                                    Approval Pending
                                </template>
                    
                                <template v-else-if="user.status === 'staff_rejected'">
                                    Rejected Staff
                                </template>
                            </template>
                        </span>
                    </div>
                    <div class="info-item user-role">
                        <span class="text-color-text-primary4">Role: </span>
                        <span class="text-color-primary1">{{ user.role}}</span>
                    </div>
                    <!-- Active Trekker -->
                    <div class="info-item" v-if="user.role === 'trekker' && user.status === 'active'">
                        <span class="text-color-text-primary4">Total Bookings: </span>
                        <span class="text-color-primary1">{{ user.total_bookings }}</span>
                    </div>
                    <div class="info-item" v-if="user.role === 'trekker' && user.status === 'active'">
                        <span class="text-color-text-primary4">Completed Treks: </span>
                        <span class="text-color-primary1">{{ user.completed_treks }}</span>
                    </div>
                    
                    <!-- Blacklisted Trekker -->
                    <div v-else-if="user.role === 'trekker' && user.status === 'blacklisted'" class="info-item">
                        <span class="text-color-text-primary4">Completed Treks: </span>
                        <span class="text-color-primary1">{{ user.completed_treks }}</span>
                    </div>
                    <!-- Approved Staff -->
                    <div class="info-item" v-if="user.role === 'staff' && user.status === 'staff_approved'">
                        <span class="text-color-text-primary4">Active Treks: </span>
                        <span class="text-color-primary1">{{ user.active_treks_count ?? 0 }}</span>
                    </div>

                    <div class="info-item" v-if="user.role === 'staff' && user.status === 'staff_approved'">
                        <span class="text-color-text-primary4">Upcoming Assigned Treks: </span>
                        <span class="text-color-primary1">{{ user.upcoming_treks_count ?? 0 }}</span>
                    </div>

                    <div class="info-item" v-if="user.role === 'staff' && user.status === 'staff_approved'">
                        <span class="text-color-text-primary4">Assisted Treks: </span>
                        <span class="text-color-primary1">{{ user.assisted_treks_count ?? 0 }}</span>
                    </div>

                    <!-- Blacklisted Staff -->
                    <div v-else-if="user.role === 'staff' && user.status === 'blacklisted'" class="info-item">
                        <span class="text-color-text-primary4">Assisted Treks: </span>
                        <span class="text-color-primary1">{{ user.assisted_treks_count ?? 0 }}</span>
                    </div>
                </div>

            </div>

            <div class="actions" v-if="user.status !== 'blacklisted' && user.status !== 'staff_rejected'">
                <h3 class="text-color-text-primary3">Actions</h3>

                <!-- Pending staff registration -->
                <div
                    v-if="user.role === 'staff' && user.status === 'staff_pending'"
                    class="action-buttons"
                >
                    <span class="text-color-text-primary4">
                        This registration is waiting for an admin decision.
                    </span>

                    <button
                        class="action-btn approve-btn"
                        @click="approveStaff"
                        :disabled="isProcessing"
                    >
                        {{ isProcessing ? 'Processing...' : 'Approve Staff' }}
                    </button>

                    <button
                        class="action-btn reject-btn"
                        @click="rejectStaff"
                        :disabled="isProcessing"
                    >
                        {{ isProcessing ? 'Processing...' : 'Reject Staff' }}
                    </button>

                    <button
                        class="action-btn blacklist-btn"
                        @click="blacklistUser"
                        :disabled="isProcessing"
                    >
                        {{ isProcessing ? 'Processing...' : (user.role === 'staff' ? 'Blacklist Staff' : 'Blacklist                     Trekker') }}
                    </button>
                </div>

                <!-- Approved staff -->
                <div
                    v-else-if="user.role === 'staff' && user.status === 'staff_approved'"
                    class="action-buttons"
                >
                    <span v-if="user.role==='staff'" class="text-color-text-primary4">
                        Blacklisting blocks sign-in and prevents new trek assignments.
                        Existing trek assignments stay on record.
                    </span>

                    <button
                        class="action-btn blacklist-btn"
                        @click="blacklistUser"
                    >
                        Blacklist Staff
                    </button>
                </div>

                <!-- Active trekker -->
                <div
                    v-else-if="user.role === 'trekker' && user.status === 'active'"
                    class="action-buttons"
                >
                    <span class="text-color-text-primary4">
                        Blacklisting blocks sign-in and stops any new bookings.
                        Existing bookings stay on record.
                    </span>

                    <button
                        class="action-btn blacklist-btn"
                        @click="blacklistUser"
                    >
                        Blacklist Trekker
                    </button>
                </div>

                <!-- Rejected or blacklisted users have no actions -->
            </div>

        </div>

        <div class="booking-history" v-if="user.role === 'trekker'">
            <h3 class="text-color-text-primary3">Booking History</h3>
        
            <span v-if="user.total_bookings > 0" class="dashboard-text">
                <!-- Your booking history content -->
            </span>
        
            <span v-else class="dashboard-text">
                No booking history yet.
            </span>
        </div>

        
        <div v-if="user.role === 'staff' && (user.status === 'staff_approved' || user.status === 'blacklisted')">
        
            <!-- Assigned Treks -->
            <div class="assigned-treks">
                <h3 class="text-color-text-primary3">Assigned Treks</h3>
        
                <div class="trek-card-container">
        
                    <p
                        v-if="!user.assigned_treks || user.assigned_treks.length === 0"
                        class="text-color-text-primary4"
                    >
                        No treks assigned yet.
                    </p>
        
                    <div
                        v-for="trek in user.assigned_treks || []"
                        :key="trek.id"
                        class="trek-card"
                    >
        
                        <!-- Image -->
                        <img
                            :src="trekImages[(trek.id - 1) % 3]"
                            :alt="trek.name"
                            class="trek-card-image"
                        >
        
                        <!-- Status -->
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
                                        v-else
                                        class="text-color-text-primary3 background-color-bg3"
                                    >
                                        • Not open yet
                                    </span>
        
                                </span>
                            </div>
        
                        </div>
        
                        <!-- Trek name and description -->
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
        
                        <!-- View Details -->
                        <div class="trek-card-buttons">
        
                            <router-link
                                :to="`/admin/manage-trek/${trek.id}`"
                                class="view-button"
                            >
                                View Details
                            </router-link>
        
                        </div>
        
                    </div>
        
                </div>
            </div>
        
        
            <!-- Assigned Treks History -->
            <div class="assigned-treks-history">
        
                <h3 class="text-color-text-primary3">Assigned Treks History</h3>
        
                <div class="trek-card-container">
        
                    <p
                        v-if="!user.trek_history || user.trek_history.length === 0"
                        class="text-color-text-primary4"
                    >
                        No trek history available.
                    </p>
        
                    <div
                        v-for="trek in user.trek_history || []"
                        :key="trek.id"
                        class="trek-card"
                    >
        
                        <!-- Image -->
                        <img
                            :src="trekImages[(trek.id - 1) % 3]"
                            :alt="trek.name"
                            class="trek-card-image"
                        >
        
                        <!-- Status -->
                        <div class="trek-card-status">
        
                            <div class="trek-card-tags trek-card-uppercase">
        
                                <span
                                    class="text-color-white two-gradient-background"
                                >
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
        
                        <!-- Trek name and description -->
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
        
                        <!-- View Details -->
                        <div class="trek-card-buttons">
        
                            <router-link
                                :to="`/admin/manage-trek/${trek.id}`"
                                class="view-button"
                            >
                                View Details
                            </router-link>
        
                        </div>
        
                    </div>
        
                </div>
            </div>
        
        </div>


    </div>

    <div v-else class="main-content">
        Loading account details...
    </div>
</template>



<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'

import image1 from '../../assets/1.svg'
import image2 from '../../assets/2.svg'
import image3 from '../../assets/3.svg'

const trekImages = [image1, image2, image3]

const route = useRoute()

const user = ref(null)
const userId = route.params.id

const isProcessing = ref(false)
const actionMessage = ref('')
const messageType = ref('')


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


async function getUser() {
    try {
        const response = await fetch(
            `/api/admin/manage-user/${userId}`,
            {
                method: 'GET',
                credentials: 'include'
            }
        )

        const text = await response.text()

        const data = JSON.parse(text)

        if (!response.ok) {
            throw new Error(data.message || 'Failed to load user.')
        }

        user.value = data.user

    } catch (error) {
        console.error('User error:', error)
        actionMessage.value = error.message
        messageType.value = 'error'
    }
}

async function performAction(endpoint) {

    if (isProcessing.value) return

    isProcessing.value = true
    actionMessage.value = ''

    try {
        const response = await fetch(
            `/api/admin/${endpoint}/${userId}`,
            {
                method: 'POST',
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(data.message || 'Something went wrong.')
        }

        user.value.status = data.status

        actionMessage.value = data.message
        messageType.value = 'success'

    } catch (error) {
        console.error('Action error:', error)

        actionMessage.value = error.message
        messageType.value = 'error'

    } finally {
        isProcessing.value = false
    }
}

async function approveStaff() {
    await performAction('approve-staff')
}

async function rejectStaff() {
    await performAction('reject-staff')
}

async function blacklistUser() {
    await performAction('blacklist-user')
}

onMounted(() => {
    getUser()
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
.red-widget {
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

/* ================================
   ACTIONS
================================ */

.actions h3 {
    margin: 0 0 1.25rem;
}


/* Shared button structure */

.action-btn {
    width: 100%;
    min-height: 42px;
    padding: 0.65rem 1rem;
    border: 1.5px solid;
    border-radius: 30px;
    font-family: inherit;
    font-size: 0.9rem;
    font-weight: 700;
    letter-spacing: 0.4px;
    cursor: pointer;
    transition:
        transform 0.2s ease,
        background-color 0.2s ease,
        color 0.2s ease;
}

.action-btn:hover {
    transform: translateY(-2px);
}

.action-btn:active {
    transform: translateY(0);
}

/* Button-specific colours */

.approve-btn {
    color: var(--green-strong);
    background-color: transparent;
    border: 1.5px solid var(--green-strong);
}

.reject-btn,
.blacklist-btn {
    color: var(--red-strong);
    background-color: transparent;
    border: 1.5px solid var(--red-strong);
}

.blacklist-btn:hover {
    color: white;
    background-color: var(--red-strong);
}

/* ACTIONS */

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

/* Shared button styling */

.action-btn:hover {
    transform: translateY(-2px);
}

.action-btn:active {
    transform: translateY(0);
}

/* Approve */

.approve-btn {
    color: var(--green-strong);
    border-color: var(--green-strong);
}

.approve-btn:hover {
    color: white;
    background-color: var(--green-strong);
}

/* Reject and Blacklist */

.reject-btn,
.blacklist-btn {
    color: var(--red-strong);
    border-color: var(--red-strong);
}

.reject-btn:hover,
.blacklist-btn:hover {
    color: white;
    background-color: var(--red-strong);
}

.action-message {
    padding: 0.85rem 1rem;
    margin-bottom: 1rem;
    border-radius: 8px;
    font-size: 0.9rem;
    font-weight: 600;
}

.action-message.success {
    color: var(--green-strong);
    background-color: rgba(0, 150, 80, 0.1);
}

.action-message.error {
    color: var(--red-strong);
    background-color: rgba(220, 50, 50, 0.1);
}

.action-btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
}

.details-and-actions.no-actions {
    grid-template-columns: 1fr;
}

.details-and-actions.no-actions .details {
    width: 100%;
}

/* ================================
   RESPONSIVE DESIGN
================================ */

/* Tablets */

@media (max-width: 900px) {

    .details-and-actions {
        grid-template-columns: 1fr;
        gap: 1.5rem;
    }

    .info-items {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }

}

/* Mobile */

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
    .red-widget {
        font-size: 0.65rem;
        padding: 4px 9px;
    }

}

/* Very small screens */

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

    .view-button {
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