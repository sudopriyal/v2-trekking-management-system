<template>
    <div class="main-content">
        <div class="form-container center-element">

            <h2>
                <span class="primary-support-gradient-text">
                    Edit Profile
                </span>
            </h2>

            <form @submit.prevent="updateProfile">

                <div class="form-group">
                    <label class="form-label">Full Name</label>
                    <input
                        type="text"
                        class="text-input"
                        placeholder="Name"
                        v-model="name"
                        required
                    >
                </div>

                <div class="form-group">
                    <label class="form-label">Email Address</label>
                    <input
                        type="email"
                        class="text-input"
                        placeholder="Email"
                        v-model="email"
                        required
                    >
                </div>

                <div class="form-group">
                    <label class="form-label">Phone Number</label>
                    <input
                        type="text"
                        class="text-input"
                        placeholder="Phone Number"
                        v-model="phone"
                        required
                    >
                </div>

                <button
                    type="submit"
                    class="submit-btn"
                    :disabled="isSaving || isLoading"
                >
                    {{ isSaving ? 'Saving...' : 'Save Changes' }}
                </button>

            </form>

        </div>
    </div>
</template>


<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

const userId = route.params.id

const name = ref('')
const email = ref('')
const phone = ref('')

const isLoading = ref(true)
const isSaving = ref(false)


function showAlert(message, type) {
    window.dispatchEvent(
        new CustomEvent('global-alert', {
            detail: {
                message,
                type
            }
        })
    )
}


async function getProfile() {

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
            throw new Error(data.error || 'Failed to load profile.')
        }

        name.value = data.user.name
        email.value = data.user.email
        phone.value = data.user.phone || ''

    } catch (error) {

        console.error('Profile loading error:', error)
        showAlert(error.message, 'danger')

    } finally {
        isLoading.value = false
    }
}


async function updateProfile() {

    isSaving.value = true

    try {

        const response = await fetch(
            `/api/staff/profile/${userId}`,
            {
                method: 'PUT',

                headers: {
                    'Content-Type': 'application/json'
                },

                credentials: 'include',

                body: JSON.stringify({
                    name: name.value,
                    email: email.value,
                    phone: phone.value
                })
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(data.error || 'Failed to update profile.')
        }

        showAlert(data.message, 'success')

        router.push(`/staff/profile/${userId}`)

    } catch (error) {

        console.error('Profile update error:', error)
        showAlert(error.message, 'danger')

    } finally {
        isSaving.value = false
    }
}


onMounted(() => {
    getProfile()
})
</script>



<style scoped>

.main-content {
    width: 100%;
    margin-top: 2rem;
    padding: 1rem;
    box-sizing: border-box;
    display: flex;
    justify-content: center;
}

.form-container {
    width: clamp(300px, 50vw, 500px);
    padding: 40px 60px;
    box-sizing: border-box;

    border-radius: 1.5rem;
    background-color: rgba(255, 255, 255, 0.4);
    box-shadow: 0 4px 15px rgba(28, 30, 37, 0.15);
}

h2 {
    margin: 0 0 24px;
    text-align: center;
}

.form-group {
    margin-bottom: 16px;
}

.form-label {
    display: block;
    margin-bottom: 5px;
}

.text-input {
    width: 100%;
    box-sizing: border-box;
}

.submit-btn {
    display: block;
    margin: 24px auto 18px;
    padding: 8px 24px;

    color: var(--primary1);
    border: 1px solid var(--primary3);
    border-radius: 7px;
    background-color: transparent;

    font-family: inherit;
    font-size: clamp(14px, 1.2vw, 18px);
    font-weight: 500;
    text-align: center;
    white-space: nowrap;

    cursor: pointer;
    transition: all 0.25s ease;
}

.submit-btn:hover {
    background-color: var(--primary3);
    color: var(--white);
    transform: translateY(-2px);
    box-shadow: 0 4px 10px rgba(28, 30, 37, 0.12);
}

.register-text {
    margin-top: 12px;
    text-align: center;
}

@media (max-width: 600px) {
    .form-container {
        width: 100%;
        padding: 30px 24px;
    }
}

</style>