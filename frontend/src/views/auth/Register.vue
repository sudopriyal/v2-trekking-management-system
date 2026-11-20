<template>
    <div class="main-content">
        <div class="form-container center-element">
                <h2>
                    <span class="primary-support-gradient-text">
                        Register
                    </span>
                </h2>

            <form @submit.prevent="register">

                <div class="form-group">
                    
                    <label
                        class="form-label"
                    >
                        Full Name
                    </label>

                    <input
                        type="text"
                        class="text-input"
                        placeholder="Name"
                        v-model="name"
                    >
                </div>
            
                <div class="form-group">
                    <label
                        class="form-label"
                    >
                        Email Address
                    </label>

                    <input
                        type="email"
                        class="text-input"
                        placeholder="Email"
                        v-model="email" 
                    >
                </div>

                <!-- Phone -->
                <div class="form-group">
                    <label
                        class="form-label"
                    >
                        Phone Number
                    </label>

                    <input
                        type="text"
                        class="text-input"
                        placeholder="Phone Number"
                        v-model="phone"
                    >
                </div>

                <!-- Register as -->
                <div class="form-group role-group">
                    <span class="form-label">
                        Register as:
                    </span>

                    <div class="role-option">
                        <input
                            type="radio"
                            id="trekker"
                            name="role"
                            value="trekker"
                            v-model="role"
                        >
                        <label for="trekker">Trekker</label>
                    </div>

                    <div class="role-option">
                        <input
                            type="radio"
                            id="staff"
                            name="role"
                            value="staff"
                            v-model="role" 
                        >
                        <label for="staff">Staff</label>
                    </div>

                </div>

                <!-- Password -->
                <div class="form-group">
                    <label
                        class="form-label"
                    >
                        Password
                    </label>

                    <input
                        type="password"
                        class="text-input"
                        placeholder="Password"
                        v-model="password"
                    >
                </div>


                <!-- Confirm Password -->
                <div class="form-group">
                    <label
                        class="form-label"
                    >
                        Confirm Password
                    </label>

                    <input
                        type="password"
                        class="text-input"
                        placeholder="Confirm Password"
                        v-model="confirmPassword"
                    >
                </div>

                <button type="submit" class="submit-btn">
                    Register
                </button>
                
                <div class="form-text register-text center-text">
                    Do not have an account?
                    <router-link
                        to="/auth/login"
                        class="primary-support-gradient-text"
                    >
                        Login Here
                    </router-link>
                </div>
                
            </form>
        </div>
    </div>
</template>

<script setup>
import '../../assets/login-register.css'

import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const name = ref("")
const email = ref("")
const phone = ref("")
const role = ref("")
const password = ref("")
const confirmPassword = ref("")

async function register() {

    try {

        const response = await fetch("/api/auth/register", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            credentials: "include",

            body: JSON.stringify({
                name: name.value,
                email: email.value,
                phone: phone.value,
                role: role.value,
                password: password.value,
                confirm_password: confirmPassword.value
            })
        })

        const data = await response.json()


        // Registration failed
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


        // Registration successful
        window.dispatchEvent(
            new CustomEvent("global-alert", {
                detail: {
                    message: data.message,
                    type: "success"
                }
            })
        )


        // Clear form
        name.value = ""
        email.value = ""
        phone.value = ""
        role.value = ""
        password.value = ""
        confirmPassword.value = ""


        // Go to login
        setTimeout(() => {
            router.push("/auth/login")
        }, 2000)


    } catch (err) {

        console.error("Registration error:", err)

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

<style>
    .role-group {
        display: flex;
        align-items: center;
        gap: 15px;
    }

    .role-group .form-label {
        margin: 0;
    }

    .role-option {
        display: flex;
        align-items: center;
        gap: 5px;
    }

    .role-option input {
        margin: 0;
    }

    .role-option label {
        margin: 0;
    }
</style>