<template>
<div class="main-content">
    <div class="heading">
        <h3 class="dashboard-heading">
            Admin Dashboard
        </h3>

        <div class="dashboard-text">
            Four numbers that matter. Tap any of them to manage that number.
        </div>
    </div>


    <div class="cards">

        <!-- Treks -->
        <router-link to="/admin/manage-treks" class="card-link">
            <div class="card">
                <div class="card-label">Total Treks</div>

                <div class="card-count">
                    {{ totalTreksCount }}
                </div>

                <div class="card-info">
                    {{ openTreksCount > 0
                        ? `${openTreksCount} open now.`
                        : 'No treks are currently open.'
                    }}
                </div>
            </div>
        </router-link>

        <!-- Bookings -->
        <router-link to="/admin/manage-bookings" class="card-link">
            <div class="card">
                <div class="card-label">Total Bookings</div>

                <div class="card-count">
                    {{ totalBookingsCount }}
                </div>

                <div class="card-info">
                    {{ cancelledBookingsCount }} cancelled.
                </div>
            </div>
        </router-link>


        <!-- Trekkers -->
        <router-link to="/admin/manage-trekkers" class="card-link">
            <div class="card">
                <div class="card-label">Total Trekkers</div>

                <div class="card-count">
                    {{ totalTrekkersCount }}
                </div>

                <div class="card-info">
                    {{ blacklistedTrekkersCount > 0
                        ? `${blacklistedTrekkersCount} blacklisted.`
                        : 'No blacklisted trekkers.'
                    }}
                </div>
            </div>
        </router-link>

        <!-- Staff -->
        <router-link to="/admin/manage-staff" class="card-link">
            <div class="card">
                <div class="card-label">Total Staff</div>

                <div class="card-count">
                    {{ totalStaff }}
                </div>

                <div class="card-info">
                    {{ staffPendingCount > 0
                        ? `${staffPendingCount} awaiting approval.`
                        : 'No staff awaiting approval.'
                    }}
                </div>
            </div>
        </router-link>

    </div>

    <div class="management-cards">

        <!-- Manage Treks -->
        <router-link to="/admin/manage-treks" class="management-card-link">
            <div class="management-card">

                <div class="management-card-content">
                    <div class="management-card-heading">
                        Manage Treks
                    </div>

                    <div class="management-card-info">
                        View and manage active, upcoming, closed and completed  treks.
                    </div>
                </div>

                <div class="management-card-action">
                    Open
                    <span class="management-card-arrow">→</span>
                </div>

            </div>
        </router-link>


        <!-- Bookings -->
        <router-link to="/admin/manage-bookings" class="management-card-link">
            <div class="management-card">

                <div class="management-card-content">
                    <div class="management-card-heading">
                        Manage Bookings
                    </div>

                    <div class="management-card-info">
                        View and manage every trek reservation and its booking  status.
                    </div>
                </div>

                <div class="management-card-action">
                    Open
                    <span class="management-card-arrow">→</span>
                </div>

            </div>
        </router-link>


        <!-- Manage Trekkers -->
        <router-link to="/admin/manage-trekkers" class="management-card-link">
            <div class="management-card">

                <div class="management-card-content">
                    <div class="management-card-heading">
                        Manage Trekkers
                    </div>

                    <div class="management-card-info">
                        Manage active and blacklisted trekkers and their account    status.
                    </div>
                </div>

                <div class="management-card-action">
                    Open
                    <span class="management-card-arrow">→</span>
                </div>

            </div>
        </router-link>


        <!-- Manage Staff -->
        <router-link to="/admin/manage-staff" class="management-card-link">
            <div class="management-card">

                <div class="management-card-content">
                    <div class="management-card-heading">
                        Manage Staff
                    </div>

                    <div class="management-card-info">
                        Review staff registrations, approvals and rejected  applications.
                    </div>
                </div>

                <div class="management-card-action">
                    Open
                    <span class="management-card-arrow">→</span>
                </div>

            </div>
        </router-link>

    </div>

</div>
</template>


<script>

export default {

    data() {
        return {
            totalTreksCount: 0,
            openTreksCount: 0,

            totalBookingsCount: 0,
            cancelledBookingsCount: 0,

            totalTrekkersCount: 0,
            blacklistedTrekkersCount: 0,

            totalStaff: 0,
            staffPendingCount: 0
        }
    },

    async mounted() {
        console.log("MOUNTED!");

        try {
            const response = await fetch(
                '/api/admin/dashboard',
                {
                    credentials: 'include'
                }
            )

            console.log("STATUS:", response.status)

            const data = await response.json()

            console.log("DATA:", data)
            console.log("TOTAL TREKS:", data.total_treks)
            console.log("TOTAL BOOKINGS:", data.total_bookings)
            console.log("TOTAL TREKKERS:", data.total_trekkers)
            console.log("TOTAL STAFF:", data.total_staff)

            if (!response.ok) {
                throw new Error(data.message || "Failed to load dashboard")
            }

            this.totalTreksCount = data.total_treks
            this.openTreksCount = data.open_treks

            this.totalBookingsCount = data.total_bookings
            this.cancelledBookingsCount = data.cancelled_bookings

            this.totalTrekkersCount = data.total_trekkers
            this.blacklistedTrekkersCount = data.blacklisted_trekkers

            this.totalStaff = data.total_staff
            this.staffPendingCount = data.staff_pending

        } catch (error) {
            console.error("ERROR:", error)
        }
    }
}

</script>


<style scoped>

.cards {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 24px;
    width: 100%;
    margin-top: 30px;
}

.card-link {
    text-decoration: none;
    color: inherit;
    display: block;
}

.card {
    padding: 24px;
    background: rgba(255,255,255,0.8);
    border-radius: 16px;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);

    display: flex;
    flex-direction: column;
    justify-content: center;

    min-height: 160px;

    transition:
        transform 0.2s ease,
        box-shadow 0.2s ease;

    cursor: pointer;
}

.card:hover {
    transform: translateY(-5px);
    border: 1.5px solid var(--support4);
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.12);
}


/* Card label */

.card-label {
    font-size: 16px;
    font-weight: 600;
    color: var(--primary2);
    margin-bottom: 10px;
}


/* Main number */

.card-count {
    font-size: clamp(32px, 4vw, 48px);
    font-weight: 700;
    line-height: 1;
    color: var(--primary1);
    margin-bottom: 12px;
}


/* Small information text */

.card-info {
    font-size: 14px;
    font-weight: 500;
    color: var(--accent1);
}


/* Responsive */

@media (max-width: 1000px) {

    .cards {
        grid-template-columns: repeat(2, 1fr);
    }

}


@media (max-width: 600px) {

    .cards {
        grid-template-columns: 1fr;
        gap: 16px;
    }

    .card {
        min-height: 140px;
        padding: 20px;
    }

}

.main-content{
    margin: 1rem;
}

/* ================================
   MANAGEMENT CARDS
================================ */

.management-cards {
    display: flex;
    flex-direction: column;
    gap: 16px;
    width: 100%;
    margin-top: 30px;
}


/* RouterLink */

.management-card-link {
    width: 100%;
    text-decoration: none;
    color: inherit;
}


/* Card */

.management-card {
    position: relative;

    width: 100%;
    min-height: 105px;

    padding: 22px 26px;

    background: rgba(255,255,255,0.6);

    border: 1px solid var(--primary5);
    border-left: 5px solid var(--primary2);

    border-radius: 16px;

    display: flex;
    align-items: center;
    justify-content: space-between;

    gap: 30px;

    overflow: hidden;

    box-shadow:
        0 5px 15px rgba(45, 85, 100, 0.08);

    transition:
        transform 0.25s ease,
        box-shadow 0.25s ease,
        border-color 0.25s ease;
}


/* Decorative gradient glow */

.management-card::after {
    content: "";

    position: absolute;

    width: 130px;
    height: 130px;

    right: -60px;
    top: -70px;

    background: linear-gradient(
        135deg,
        var(--primary3),
        var(--primary5)
    );
    border-radius: 50%;

    opacity: 0.2;

    pointer-events: none;

    transition: background 0.25 ease;
}


/* ================================
   CONTENT
================================ */

.management-card-content {
    flex: 1;
    position: relative;
    z-index: 1;
}


/* Heading */

.management-card-heading {
    font-family: "League Spartan", sans-serif;

    font-size: 21px;
    font-weight: 700;

    color: var(--primary1);

    margin-bottom: 6px;
    transition: color 0.2s ease;
}

.management-card-link:hover .management-card-heading,
.management-card-link:hover .management-card-count {
    color: var(--support3);
}

.card-link:hover .card-label,
.card-link:hover .card-count {
    color: var(--support3);
}


/* Description */

.management-card-info {
    font-family: "Space Grotesk", sans-serif;

    font-size: 14px;
    font-weight: 500;

    color: var(--text-primary4);

    line-height: 1.5;

    max-width: 700px;
}


/* ================================
   ACTION
================================ */

.management-card-action {
    position: relative;
    z-index: 2;

    display: flex;
    align-items: center;

    gap: 8px;

    flex-shrink: 0;

    font-family: "Dosis", sans-serif;

    font-size: 17px;
    font-weight: 700;

    color: var(--support1);

    transition:
        color 0.2s ease,
        gap 0.2s ease;
}


/* Arrow */

.management-card-arrow {
    font-family: "League Spartan", sans-serif;

    font-size: 22px;
    font-weight: 500;

    line-height: 1;
}


/* ================================
   HOVER
================================ */

.management-card-link:hover .management-card {
    transform: translateX(5px);

    border-color: var(--support3);

    box-shadow:
        0 9px 25px rgba(45, 85, 100, 0.13);
}

.management-card-link:hover .management-card::after {
    background: linear-gradient(
        var(--support3),
        var(--support5)
    )
}
.management-card-link:hover .management-card-heading {
    color: var(--support3);
}


.management-card-link:hover .management-card-action {
    color: var(--accent1);
    gap: 12px;
}


/* ================================
   MOBILE
================================ */

@media (max-width: 600px) {

    .management-card {
        min-height: 100px;

        padding: 18px 20px;

        gap: 15px;
    }

    .management-card-heading {
        font-size: 18px;
    }

    .management-card-info {
        font-size: 13px;
    }

    .management-card-action {
        font-size: 15px;
    }

}

.heading {
    margin-bottom: 30px;
}

.dashboard-heading {
    margin: 0;
    font-size: 28px;
    font-weight: 700;
    color: var(--primary1);
}

.dashboard-text {
    margin-top: 6px;
    font-size: 15px;
    color: var(--text-primary4);
    font-weight: 400;
}

</style>