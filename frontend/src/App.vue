<template>
    <Navbar
        :isLoggedIn="isLoggedIn"
        :userName="userName"
        :links="links"
        :isScrolled="isScrolled"
    />
    <Alert />

    <router-view />

    <Footer />
</template>

<script>
import Navbar from './components/Navbar.vue'
import Alert from './components/Alert.vue'
import Footer from './components/Footer.vue'


export default {

    components: {
        Navbar,
        Alert,
        Footer
    },

    data() {
        return {
            isLoggedIn: !!localStorage.getItem('role'),
            userName: localStorage.getItem('userName') || "",
            links: [],
            isScrolled: false
        }
    },

    mounted() {
        this.updateAuthState()

        window.addEventListener(
            'auth-changed',
            this.updateAuthState
        )

        window.addEventListener(
            'scroll',
            this.handleScroll
        )
    },
    
    beforeUnmount() {
        window.removeEventListener(
            'auth-changed',
            this.updateAuthState
        )

        window.removeEventListener(
            'scroll',
            this.handleScroll
        )
    },

    methods: {

        handleScroll() {
            this.isScrolled = window.scrollY > 0
        },

        updateAuthState() {

            const role = localStorage.getItem('role')

            this.isLoggedIn = !!role
            this.userName =
                localStorage.getItem('userName') || ""

            /* Admin Links */

            if (role === 'admin') {

                this.links = [
                    {
                        name: 'Dashboard',
                        to: '/admin/dashboard'
                    },
                    {
                        name: 'Manage Treks',
                        to: '/admin/manage-treks'
                    },
                    {
                        name: 'Manage Bookings',
                        to: '/admin/manage-bookings'
                    },
                    {
                        name: 'Manage Trekkers',
                        to: '/admin/manage-trekkers'
                    },
                    {
                        name: 'Manage Staff',
                        to: '/admin/manage-staff'
                    },
                ]

            }
            else if (role === 'staff') {

                this.links = [
                    {
                        name: 'Dashboard',
                        to: '/staff/dashboard'
                    },
                    {
                        name: 'Trek History',
                        to: '/staff/trek-history'
                    },
                    {
                        name: 'View Profile',
                        to: `/staff/profile/${localStorage.getItem('userId')}`
                    },
                ]

            }
            else if (role === 'trekker') {

                this.links = [
                    {
                        name: 'Dashboard',
                        to: '/trekker/dashboard'
                    },
                    {
                        name: 'Available Treks',
                        to: '/trekker/available-treks'
                    },
                    {
                        name: 'My Bookings',
                        to: '/trekker/my-bookings'
                    },
                    {
                        name: 'Trek History',
                        to: '/trekker/trek-history'
                    },
                    {
                        name: 'Profile',
                        to: `/trekker/profile/${localStorage.getItem('userId')}`
                    }
                ]

            }
            else {

                this.links = []

            }
        }
    }
}
</script>