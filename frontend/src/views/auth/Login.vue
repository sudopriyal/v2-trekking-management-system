<template>
    <div class="main-content">
        <div class="form-container center-element">

            <h2 class="form-title">
                <span class="primary-support-gradient-text">
                    Login
                </span>
            </h2>

            <form @submit.prevent="login">

                <div class="form-group">
                    <label for="email">Email Address</label>

                    <input
                        id="email"
                        type="email"
                        class="text-input"
                        placeholder="Email"
                        v-model="email"
                        required
                    >
                </div>

                <div class="form-group">
                    <label for="password">Password</label>

                    <input
                        id="password"
                        type="password"
                        class="text-input"
                        placeholder="Password"
                        v-model="password"
                        required
                    >
                </div>

                <button
                    type="submit"
                    class="submit-btn"
                >
                    Login
                </button>

                <div class="form-text register-text center-text">
                    Already have an account?

                    <router-link
                        to="/auth/register"
                        class="primary-support-gradient-text"
                    >
                        Register Here
                    </router-link>
                </div>

            </form>
        </div>
    </div>
</template>


<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import '../../assets/login-register.css'


const router = useRouter()

const email = ref('')
const password = ref('')


async function login() {

    try {

        const response = await fetch('/api/auth/login', {
            method: 'POST',

            headers: {
                'Content-Type': 'application/json'
            },

            credentials: 'include',

            body: JSON.stringify({
                email: email.value,
                password: password.value
            })
        })


        const data = await response.json()


        // Login failed
        if (!response.ok) {

            window.dispatchEvent(
                new CustomEvent("global-alert", {
                    detail: {
                        message: data.message,
                        type: "danger"
                    }
                })
            )

            return
        }


        // Login successful
        localStorage.setItem("role", data.user.role)
        localStorage.setItem("userName", data.user.name)
        localStorage.setItem("userId", data.user.id)

        window.dispatchEvent(
            new Event("auth-changed")
        )


        // Show success message
        window.dispatchEvent(
            new CustomEvent("global-alert", {
                detail: {
                    message: data.message,
                    type: "success"
                }
            })
        )


        // Redirect according to role
        if (data.user.role === 'admin') {

            router.push('/admin/dashboard')

        }
        else if (data.user.role === 'staff') {

            router.push('/staff/dashboard')

        }
        else if (data.user.role === 'trekker') {

            router.push('/trekker/dashboard')

        }

    }
    catch (error) {

        console.error(error)

        window.dispatchEvent(
            new CustomEvent("global-alert", {
                detail: {
                    message: "Something went wrong. Please try again.",
                    type: "danger"
                }
            })
        )

    }
}
</script>