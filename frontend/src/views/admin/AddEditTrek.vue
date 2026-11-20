<template>

<div class="main-content">

    <div class="form-container">

        <h3 class="dashboard-heading">
            {{ isEditMode ? `Edit ${trek.name}` : 'Add New Trek' }}
        </h3>

        <div class="dashboard-text">
            {{ isEditMode
                ? 'Edit the trek details below.'
                : 'Add a new trek and provide its details below.'
            }}
        </div>

        <form @submit.prevent="addEditTrek">

            <!-- Trek Name -->

            <div class="form-group">

                <label for="name">
                    Trek Name
                </label>

                <input
                    id="name"
                    type="text"
                    class="text-input"
                    v-model="trek.name"
                    placeholder="Enter trek name"
                    required
                >

            </div>


            <!-- Trek Location -->

            <div class="form-group">

                <label for="location">
                    Trek Location
                </label>

                <input
                    id="location"
                    class="text-input"
                    type="text"
                    v-model="trek.location"
                    placeholder="Enter trek location"
                    required
                >

            </div>

            <!-- Difficulty -->

            <div class="form-group">

                <label for="difficulty">
                    Difficulty
                </label>

                <select
                    id="difficulty"
                    v-model="trek.difficulty"
                    required
                >

                    <option value="" disabled>
                        -- Select Difficulty --
                    </option>

                    <option value="easy">
                        Easy
                    </option>

                    <option value="moderate">
                        Moderate
                    </option>

                    <option value="hard">
                        Hard
                    </option>

                </select>

            </div>


            <!-- Duration + Available Slots -->

            <div class="form-row">

                <div class="form-group">

                    <label for="duration">
                        Duration (Days)
                    </label>

                    <input
                        id="duration"
                        class="text-input"
                        type="number"
                        min="1"
                        v-model="trek.duration_days"
                        placeholder="e.g. 5"
                        required
                    >

                </div>


                <div class="form-group">

                    <label for="slots">
                        Available Slots
                    </label>

                    <input
                        id="slots"
                        type="number"
                        class="text-input"
                        min="1"
                        v-model="trek.total_slots"
                        placeholder="e.g. 20"
                        required
                    >

                </div>

            </div>


            <!-- Assign Staff -->

            <div class="form-group">

                <label for="staff">
                    Assign Staff
                    <span>(Optional)</span>
                </label>

                <select
                    id="staff"
                    v-model="trek.assigned_staff_id"
                >

                    <option :value="null">
                        -- Assign Later --
                    </option>

                    <option
                        v-for="staff in activeStaff"
                        :key="staff.id"
                        :value="staff.id"
                    >
                        {{ staff.name }}
                    </option>

                </select>

            </div>


            <!-- Dates -->

            <div class="form-row">

                <div class="form-group">

                    <label for="start_date">
                        Start Date
                    </label>

                    <input
                        id="start_date"
                        type="date"
                        v-model="trek.start_date"
                        required
                    >

                </div>


                <div class="form-group">

                    <label for="end_date">
                        End Date
                    </label>

                    <input
                        id="end_date"
                        type="date"
                        v-model="trek.end_date"
                        required
                    >

                </div>

            </div>


            <!-- Description -->

            <div class="form-group">

                <label for="description">
                    Description
                </label>

                <textarea
                    id="description"
                    v-model="trek.description"
                    placeholder="Describe the trek..."
                    rows="5"
                    required
                ></textarea>

            </div>


            <!-- Submit -->

            <button
                type="submit"
                class="submit-btn flex-center gradient-border three-gradient-text"
            >
                {{ isEditMode ? 'Save Changes' : 'Add Trek' }}
            </button>

        </form>

    </div>

</div>

</template>


<script setup>

import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useRouter } from 'vue-router'

const router = useRouter()
const route = useRoute()

const trekId = route.params.id

const isEditMode = !!trekId


const trek = ref({

    name: '',
    location: '',

    difficulty: '',

    duration_days: '',
    total_slots: '',

    assigned_staff_id: null,

    start_date: '',
    end_date: '',

    description: ''

})


const activeStaff = ref([])

async function getActiveStaff() {

    try {

        const response = await fetch(
            '/api/admin/active-staff',
            {
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.message || 'Failed to load staff'
            )
        }

        activeStaff.value = data.active_staff_list

    }
    catch (error) {

        console.error(
            'Staff error:',
            error
        )

    }

}


async function getTrek() {

    try {

        const response = await fetch(
            `/api/admin/edit-trek/${trekId}`,
            {
                credentials: 'include'
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.message || 'Failed to load trek'
            )
        }

        trek.value = data

    }
    catch (error) {

        console.error(
            'Trek error:',
            error
        )

    }

}


async function addEditTrek() {

    const formData = new FormData()

    formData.append('name', trek.value.name)
    formData.append('location', trek.value.location)
    formData.append('difficulty', trek.value.difficulty)
    formData.append('duration_days', trek.value.duration_days)
    formData.append('total_slots', trek.value.total_slots)

    formData.append(
        'assigned_staff_id',
        trek.value.assigned_staff_id ?? ''
    )

    formData.append('start_date', trek.value.start_date)
    formData.append('end_date', trek.value.end_date)
    formData.append('description', trek.value.description)

    const url = isEditMode
        ? `/api/admin/edit-trek/${trekId}`
        : '/api/admin/add-trek'

    try {

        const response = await fetch(url, {
            method: 'POST',
            credentials: 'include',
            body: formData
        })

        const data = await response.json()

        if (!response.ok) {
            throw new Error(
                data.message || 'Failed to save trek'
            )
        }

        window.dispatchEvent(
            new CustomEvent('global-alert', {
                detail: {
                    message: data.message,
                    type: 'success'
                }
            })
        )
        
        router.push('/admin/manage-treks')

    }
    catch (error) {

        console.error(
            'Trek error:',
            error
        )

        window.dispatchEvent(
            new CustomEvent('global-alert', {
                detail: {
                    message: error.message,
                    type: 'danger'
                }
            })
        )
    }
}


onMounted(() => {

    getActiveStaff()

    if (isEditMode) {
        getTrek()
    }

})

</script>

<style scoped>

.main-content {
    margin: 1rem;
}

.form-container {
    max-width: 850px;
    margin: 2rem auto;
}

.dashboard-text {
    margin-bottom: 2rem;
}

.form-row {
    display: flex;
    gap: 1.5rem;
}

.form-row .form-group {
    flex: 1;
}

.form-group {
    margin-bottom: 1.4rem;
}

.dashboard-text {
    margin-bottom: 2rem;
}

.form-group label {
    display: block;
    margin-bottom: 7px;
    color: var(--primary1);
    font-weight: 600;
}

.form-group label span {
    font-weight: 400;
    font-size: 13px;
}

.form-group select,
.form-group textarea,
.form-group input[type="file"],
.form-group input[type="date"] {
    width: 100%;
    padding: 10px 12px;
    border: 1px solid var(--primary1);
    border-radius: 8px;
    background: transparent;
    font: inherit;
    color: var(--primary1);
    outline: none;
}

.form-group select option {
    color: var(--primary1);
}

.form-group textarea::placeholder {
    color: var(--text-primary4);
    opacity: 0.8;
}

.form-group select:focus,
.form-group textarea:focus,
.form-group input[type="date"]:focus {
    border: 2px solid var(--primary3);
    background-color: rgb(255 255 255 / 45%);
}

.form-group textarea {
    resize: vertical;
}

.submit-btn {
    display: inline-block;
    padding: 8px 18px;
    font-weight: 600;
    border-radius: 15px;
    background: transparent;
    cursor: pointer;
    transition: transform 0.25s ease;
}

.submit-btn:hover{
    transform: translateY(-2px);
}

@media (max-width: 768px) {

    .form-row {
        flex-direction: column;
        gap: 0;
    }

}

</style>