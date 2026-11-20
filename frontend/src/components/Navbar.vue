<template>

    <nav class="navbar light-box-shadow" :class="{ 'navbar-scrolled': isScrolled }">
        <div class="navbar-container">

            <!-- Logo -->
            <router-link to="/">
                <img
                    :src="isScrolled ? logoYellow : logo"
                    class="logo-img"
                    alt="Trekking Management System"
                >
            </router-link>

            <!-- Logged Out -->
            <div
                v-if="!isLoggedIn"
                class="auth-buttons"
            >

                <router-link
                    to="/auth/login"
                    class="login-btn"
                    :class="{ 'text-color-white': isScrolled }"
                >
                    Login
                </router-link>

                <router-link
                    to="/auth/register"
                    class="register-btn"
                >
                    Register
                </router-link>

            </div>

            <!-- Logged In -->
            <div
                v-else
                class="profile-menu"
            >

                <button
                    class="profile-btn"
                    @click="showMenu = true"
                >
                    {{ initials }}
                </button>

            </div>

        </div>

        <!-- Sidebar Overlay -->
        <div
            v-if="showMenu"
            class="sidebar-overlay"
            @click="closeMenu"
        ></div>


        <!-- Sidebar -->
        <aside
            class="sidebar"
            :class="{ 'sidebar-open': showMenu }"
        >

            <!-- Sidebar Header -->
            <div class="sidebar-header">

                <div class="profile-info">

                    <div class="profile-avatar">
                        {{ initials }}
                    </div>

                    <div>
                        <h3>{{ userName || "User" }}</h3>

                        <span class="user-role">
                            {{ role }}
                        </span>
                    </div>

                </div>

                <button
                    class="close-btn"
                    @click="closeMenu"
                >
                    ×
                </button>

            </div>


            <!-- Navigation Links -->
            <div class="sidebar-links">

                <router-link
                to='/'
                class="sidebar-link"
                @click="closeMenu"
                >
                    Home
                </router-link>
                <router-link
                    v-for="link in links"
                    :key="link.to"
                    :to="link.to"
                    class="sidebar-link"
                    @click="closeMenu"
                >
                    <span v-if="link.icon" class="link-icon">
                        {{ link.icon }}
                    </span>

                    <span>
                        {{ link.name }}
                    </span>
                </router-link>

            </div>


            <!-- Logout -->
            <div class="sidebar-footer">

                <button
                    class="logout-btn"
                    @click="logout"
                >
                    Logout
                </button>

            </div>

        </aside>

    </nav>

</template>

<script>

export default {

    props: {

        /*
         * Navigation links are supplied by App.vue
         * depending on the user's role.
         */
        links: {
            type: Array,
            default: () => []
        },

        userName: {
            type: String,
            default: ""
        },

        role: {
            type: String,
            default: ""
        },

        isLoggedIn: {
            type: Boolean,
            default: false
        },
        isScrolled: { 
            type: Boolean,
            default: false
        }

    },


    data() {

        return {
            showMenu: false,
        
        logo: new URL(
            '../assets/logo.svg',
            import.meta.url
        ).href,

        logoYellow: new URL(
            '../assets/logo-yellow.svg',
            import.meta.url
        ).href

        }
    },


    computed: {

        initials() {

            if (!this.userName) {
                return "U"
            }

            const words = this.userName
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

    },


    methods: {

        closeMenu() {

            this.showMenu = false

        },


        async logout() {

            try {

                const response = await fetch(
                    "/api/auth/logout",
                    {
                        method: "POST",
                        credentials: "include"
                    }
                )

                if (!response.ok) {
                    throw new Error("Logout failed")
                }


                // Clear authentication state
                localStorage.removeItem("role")
                localStorage.removeItem("userName")


                // Notify App.vue
                window.dispatchEvent(
                    new Event("auth-changed")
                )


                this.showMenu = false


                this.$router.push("/")

            }

            catch (error) {

                console.error(
                    "Logout error:",
                    error
                )

            }

        }

    }

}

</script>


<style scoped>

.navbar {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    min-height: 70px;
    z-index: 2000;
    background-color: rgba(
        255,
        255,
        255,
        0.2
    );
    transition: background-color 0.3s ease;
}

.navbar-scrolled{
    background-color: var(--primary1);
}

.navbar-container {
    width: 95%;
    max-width: 1400px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.logo-img {
    width: clamp(
        120px,
        14vw,
        180px
    );
    height: auto;
}

.login-btn,
.register-btn {
    display: inline-block;
    padding: 6px 16px;
    border-radius: 7px;
    font-size: clamp(
        14px,
        1.2vw,
        18px
    );
    font-weight: 500;
    text-align: center;
    text-decoration: none;
    white-space: nowrap;
}

.login-btn {
    color: var(--primary1);
    border: 1px solid var(--primary4);
}

.login-btn:hover {
    background-color: var(--primary3);
    color: var(--white);
}

.register-btn {
    background: linear-gradient(
        90deg,
        var(--primary3),
        var(--support3)
    );
    color: white;
    border: none;
}

.register-btn:hover {
    opacity: 0.9;
    color: white;
}

.auth-buttons {
    display: flex;
    align-items: center;
    gap: clamp(
        8px,
        1vw,
        14px
    );
    flex-wrap: nowrap;
}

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

.sidebar-overlay {
    position: fixed;
    inset: 0;
    background: rgba(
        0,
        0,
        0,
        0.35
    );
    z-index: 1100;
}

.sidebar {
    position: fixed;
    top: 0;
    right: 0;
    width: min(
        350px,
        85vw
    );
    height: 100vh;
    background: white;
    z-index: 1200;
    display: flex;
    flex-direction: column;
    box-shadow:
        -5px 0 25px rgba(
            0,
            0,
            0,
            0.12
        );
    transform: translateX(100%);
    transition:
        transform 0.3s ease;
}


.sidebar-open {
    transform: translateX(0);
}

.sidebar-header {
    padding: 25px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid #eee;
}

.profile-info {
    display: flex;
    align-items: center;
    gap: 12px;
}

.profile-avatar {
    width: 45px;
    height: 45px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: linear-gradient(
        135deg,
        var(--primary3),
        var(--support3)
    );
    color: white;
    font-weight: 600;
}

.profile-info h3 {
    margin: 0;
    font-size: 17px;
}

.user-role {
    display: block;
    margin-top: 3px;
    font-size: 13px;
    color: #777;
    text-transform: capitalize;
}

.close-btn {
    border: none;
    background: none;
    font-size: 30px;
    line-height: 1;
    color: #555;
    cursor: pointer;
}

.close-btn:hover {
    color: #000;
}

.sidebar-links {
    padding: 15px;
    display: flex;
    flex-direction: column;
    gap: 5px;
}

.sidebar-link {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 13px 15px;
    border-radius: 8px;
    color: #333;
    text-decoration: none;
    font-size: 15px;
    transition:
        background 0.2s ease,
        color 0.2s ease;
}

.sidebar-link:hover {
    background: rgba(
        128,
        0,
        128,
        0.08
    );
    color: var(--primary3);
}

.sidebar-link.router-link-active {
    background: linear-gradient(
        90deg,
        rgba(128, 0, 128, 0.1),
        rgba(255, 200, 0, 0.08)
    );
    color: var(--primary3);
    font-weight: 600;
}

.link-icon {
    width: 22px;
    text-align: center;
}

.sidebar-footer {
    margin-top: auto;
    padding: 20px;
    border-top: 1px solid #eee;
}

.logout-btn {
    width: 100%;
    padding: 11px;
    border: none;
    border-radius: 8px;
    background: #f5f5f5;
    color: #d33;
    font-size: 15px;
    cursor: pointer;
}

.logout-btn:hover {
    background: #ffe8e8;
}

</style>