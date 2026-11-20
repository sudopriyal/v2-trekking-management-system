import { createRouter, createWebHistory } from 'vue-router'

import Home from '../views/Home.vue'

// Auth Routes
import Register from '../views/auth/Register.vue'
import Login from '../views/auth/Login.vue'

// Admin Routes
import AdminDashboard from '../views/admin/Dashboard.vue'
import AdminManageStaff from '../views/admin/ManageStaff.vue'
import AdminManageTrekkers from '../views/admin/ManageTrekkers.vue'
import AdminManageUserProfile from '../views/admin/ManageUserProfile.vue'
import AdminManageTreks from '../views/admin/ManageTreks.vue'
import AdminManageBookings from '../views/admin/ManageBookings.vue'
import AdminAddEditTrek from '../views/admin/AddEditTrek.vue'
import AdminManageTrek from '../views/admin/ManageTrek.vue'

// Staff Routes
import StaffDashboard from '../views/staff/Dashboard.vue'
import StaffManageTrek from '../views/staff/ManageTrek.vue'
import StaffTrekHistory from '../views/staff/TrekHistory.vue'
import StaffProfile from '../views/staff/Profile.vue'
import StaffEditProfile from '../views/staff/EditProfile.vue'

// Trekker Routes
import TrekkerDashboard from '../views/trekker/Dashboard.vue'
import TrekkerProfile from '../views/trekker/Profile.vue'
import TrekkerEditProfile from '../views/trekker/EditProfile.vue'
import TrekkerAvailableTreks from '../views/trekker/AvailableTreks.vue'
import TrekkerTrekHistory from '../views/trekker/TrekHistory.vue'
import TrekkerMyBookings from '../views/trekker/MyBookings.vue'
import TrekkerTrekDetails from '../views/trekker/TrekDetails.vue'

const router = createRouter({

history: createWebHistory(),

routes: [

    // Public Routes
    {
        path: '/',
        component: Home
    },

    // Auth Routes
    {
        path: '/auth/login',
        component: Login
    },

    {
        path: '/auth/register',
        component: Register
    },


    // Admin Routes
    {
        path: '/admin',
        redirect: '/admin/dashboard'
    },

    {
        path: '/admin/dashboard',
        component: AdminDashboard,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },
    {
        path: '/admin/manage-treks',
        component: AdminManageTreks,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },
    {
        path: '/admin/manage-bookings',
        component: AdminManageBookings,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },
    {
        path: '/admin/manage-trekkers',
        component: AdminManageTrekkers,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },
    {
        path: '/admin/manage-trekker/:id',
        component: AdminManageUserProfile,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },
    {
        path: '/admin/manage-staff',
        component: AdminManageStaff,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },
    {
        path: '/admin/manage-staff/:id',
        component: AdminManageUserProfile,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },
    {
        path: '/admin/add-edit-trek',
        component: AdminAddEditTrek,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },
    {
        path: '/admin/add-edit-trek/:id',
        component: AdminAddEditTrek,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },
    {
        path: '/admin/manage-trek/:id',
        component: AdminManageTrek,
        meta:{
            requiresAuth: true,
            role: 'admin'
        }
    },
    {
        path: '/admin/manage-trek-bookings/:id',
        component: AdminManageTrek,
        meta:{
            requiresAuth: true,
            role: 'admin'
        }
    },


    // Staff Routes
    {
        path: '/staff',
        redirect: '/staff/dashboard'
    },
    {
        path: '/staff/dashboard',
        component: StaffDashboard,
        props: () => ({
            userId: Number(localStorage.getItem('userId'))
        }),
        meta: {
            requiresAuth: true,
            role: 'staff'
        }
    },
    {
        path: '/staff/trek-history',
        component: StaffTrekHistory,
        props: () => ({
            userId: Number(localStorage.getItem('userId'))
        }),
        meta: {
            requiresAuth: true,
            role: 'staff'
        }
    },
    {
        path: '/staff/manage-trek/:id',
        component: StaffManageTrek,
        meta: {
            requiresAuth: true,
            role: 'staff'
        }
    },
    {
        path: '/staff/profile/:id',
        component: StaffProfile,
        props: true,
        meta: {
            requiresAuth: true,
            role: 'staff'
        }
    },
    {
        path: '/staff/edit-profile/:id',
        component: StaffEditProfile,
        props: true,
        meta: {
            requiresAuth: true,
            role: 'staff'
        }
    },
    
    // Trekker Routes
    {
        path: '/trekker',
        redirect: '/trekker/dashboard'
    },

    {
        path: '/trekker/dashboard',
        component: TrekkerDashboard,
        meta: {
            requiresAuth: true,
            role: 'trekker'
        }
    },
    {
        path: '/trekker/profile/:id',
        component: TrekkerProfile,
        props: true,
        meta: {
            requiresAuth: true,
            role: 'trekker'
        }
    },
    {
        path: '/trekker/edit-profile/:id',
        component: TrekkerEditProfile,
        props: true,
        meta: {
            requiresAuth: true,
            role: 'trekker'
        }
    },
    {
        path: '/trekker/available-treks',
        component: TrekkerAvailableTreks,
        meta: {
            requiresAuth: true,
            role: 'trekker'
        }
    },
    {
        path: '/trekker/trek-history',
        component: TrekkerTrekHistory,
        meta: {
            requiresAuth: true,
            role: 'trekker'
        }
    },
    {
        path: '/trekker/my-bookings',
        component: TrekkerMyBookings,
        meta: {
            requiresAuth: true,
            role: 'trekker'
        }
    },
    {
        path: '/trekker/trek/:trekId',
        component: TrekkerTrekDetails,
        meta: {
            requiresAuth: true,
            role: 'trekker'
        }
    }

]

})

router.beforeEach((to) => {

const role = localStorage.getItem('role')

// Prevent logged-in users from opening Login/Register
if (
    (to.path === '/auth/login' ||
     to.path === '/auth/register') &&
    role
) {
    return '/'
}

// Protected route
if (to.meta.requiresAuth && !role) {
    return '/auth/login'
}

// Role-protected route
if (to.meta.role && to.meta.role !== role) {
    return '/auth/login'
}

return true

})

export default router