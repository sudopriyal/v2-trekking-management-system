
<template>
    <div class="main-content">

        <!-- Hero Section -->
        <section class="hero-section">

            <div class="hero-content">
                <span class="hero-label">YOUR NEXT JOURNEY STARTS HERE</span>

                <h1 class="hero-heading">
                    DISCOVER YOUR
                    <span>NEXT ADVENTURE</span>
                </h1>

                <p class="hero-text">
                    Book your trek and create memories that last a lifetime.
                    Explore new destinations, challenge yourself and experience
                    the beauty of nature.
                </p>
            </div>

            <div class="animated-images">
                <div class="image-stack">

                    <img
                        v-for="(image, index) in images"
                        :key="image"
                        :src="image"
                        :class="[
                            positionClass(index),
                            { pop: positionClass(index) === 'top' && isPopping }
                        ]"
                        class="stack-image"
                        alt="Trekking adventure"
                    />

                </div>
            </div>

        </section>


        <section class="how-it-works">
        
            <h2 class="section-heading">How It Works</h2>
        
            <p class="section-description">
                Your next adventure is just a few steps away.
            </p>
        
            <div class="steps">

                <div class="step">
                    <div class="step-number">01</div>
                    <h3>Create Account</h3>
                    <p>Register and become part of our trekking community.</p>
                </div>

                <div class="step-arrow">→</div>

                <div class="step">
                    <div class="step-number">02</div>
                    <h3>Browse Treks</h3>
                    <p>Discover exciting destinations and choose your trek.</p>
                </div>

                <div class="step-arrow">→</div>

                <div class="step">
                    <div class="step-number">03</div>
                    <h3>Book Your Trek</h3>
                    <p>Reserve your spot and get ready for the journey.</p>
                </div>

                <div class="step-arrow">→</div>

                <div class="step">
                    <div class="step-number">04</div>
                    <h3>Start Exploring</h3>
                    <p>Experience nature and make unforgettable memories.</p>
                </div>

            </div>
        
        </section>

        <section class="statistics-section">
        
            <div class="statistics">
        
                <div class="stat-item">
                    <span class="stat-value">{{ statistics.available_treks }}</span>
                    <span class="stat-label">Available Treks</span>
                </div>
        
                <div class="stat-divider"></div>
        
                <div class="stat-item">
                    <span class="stat-value">{{ statistics.registered_trekkers }}</span>
                    <span class="stat-label">Registered Trekkers</span>
                </div>
        
                <div class="stat-divider"></div>
        
                <div class="stat-item">
                    <span class="stat-value">{{ statistics.staff_members }}</span>
                    <span class="stat-label">Staff Members</span>
                </div>
        
                <div class="stat-divider"></div>
        
                <div class="stat-item">
                    <span class="stat-value">{{ statistics.successful_treks }}</span>
                    <span class="stat-label">Successful Treks</span>
                </div>
        
            </div>
        
        </section>
    </div>
</template>


<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

import image1 from '../assets/1.svg'
import image2 from '../assets/2.svg'
import image3 from '../assets/3.svg'

const images = [image1, image2, image3]

const statistics = ref({
    available_treks: 0,
    registered_trekkers: 0,
    staff_members: 0,
    successful_treks: 0
})

const order = ref([0, 1, 2])
const isPopping = ref(false)

let rotationInterval
let animationTimeout

async function fetchStatistics() {
    try {
        const response = await fetch('/api/home/statistics')

        if (!response.ok) {
            throw new Error('Failed to fetch statistics')
        }

        statistics.value = await response.json()

    } catch (error) {
        console.error('Error fetching homepage statistics:', error)
    }
}

function positionClass(index) {
    const position = order.value.indexOf(index)

    return ['top', 'middle', 'bottom'][position]
}

onMounted(() => {

    fetchStatistics()

    rotationInterval = setInterval(() => {

        isPopping.value = true

        animationTimeout = setTimeout(() => {

            order.value = [
                order.value[1],
                order.value[2],
                order.value[0]
            ]

            isPopping.value = false

        }, 450)

    }, 2500)
})

onUnmounted(() => {
    clearInterval(rotationInterval)
    clearTimeout(animationTimeout)
})
</script>

<style scoped>

.main-content {
    margin: 0;
    overflow: hidden;
}

.hero-section {
    min-height: 580px;
    padding: 4rem 8%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 3rem;
}

.hero-content {
    flex: 1;
    max-width: 540px;
}

.hero-label {
    display: inline-block;
    color: var(--primary2);
    font-size: 0.85rem;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 1.2rem;
}

.hero-heading {
    font-family: "Archivo Black", sans-serif;
    font-size: clamp(2.2rem, 4vw, 3.5rem);
    line-height: 1.2;
    letter-spacing: -1px;
    color: var(--text-primary1);
    white-space: nowrap;
}

.hero-heading span {
    display: block;
    color: var(--primary1);
}

.hero-text {
    display: block;
    max-width: 450px;
    margin-top: 1.5rem;
    color: var(--text-primary4);
    font-family: "Pathway Extreme", sans-serif;
    font-size: 1.15rem;
    line-height: 1.8;
}

.animated-images {
    flex: 1;
    display: flex;
    justify-content: center;
    align-items: center;
    min-width: 0;
}

.image-stack {
    position: relative;
    width: min(100%, 440px);
    height: 350px;
}

.stack-image {
    position: absolute;
    width: 100%;
    height: 100%;
    left: 0;
    top: 0;
    object-fit: cover;
    border-radius: 20px;
    box-shadow: 0 15px 35px rgba(28, 30, 37, 0.2);
    transition: transform 0.6s ease;
}

.top {
    z-index: 3;
    transform: translate(0, 0) rotate(0deg) scale(1);
}

.middle {
    z-index: 2;
    transform: translate(-28px, 18px) rotate(-9deg) scale(0.95);
}

.bottom {
    z-index: 1;
    transform: translate(25px, 35px) rotate(9deg) scale(0.90);
}

@keyframes pop {
    0% {
        transform: translateY(0) scale(1);
    }

    50% {
        transform: translateY(-20px) scale(1.08);
    }

    100% {
        transform: translateY(0) scale(1);
    }
}

.pop {
    animation: pop 0.45s ease;
}

.how-it-works {
    padding: 5rem 7%;
    text-align: center;
    border-top: 5px solid var(--primary3);
    border-bottom: 5px solid var(--support3);
    background: linear-gradient(
        180deg,
        #ffecfb,
        #d9f5ff
    );
}

.section-heading {
    color: var(--text-primary1);
    font-size: 2rem;
    font-weight: 700;
    margin: 0;
}

.section-description {
    color: var(--text-primary1);
    margin-top: 0.7rem;
    margin-bottom: 3rem;
}

.steps {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 1.5rem;
}

.step {
    flex: 1;
    min-width: 0;
    padding: 1.8rem 1rem;
    border-radius: 14px;
    background-color: var(--white);
    border: 1.5px solid var(--bg2);
    transition: transform 0.25s ease;
}

.step:hover {
    transform: translateY(-6px);
}

.step-number {
    display: flex;
    justify-content: center;
    align-items: center;
    width: 55px;
    height: 55px;
    margin: 0 auto 1.2rem;
    border-radius: 50%;
    background-color: var(--primary2);
    color: var(--white);
    font-size: 1.1rem;
    font-weight: 700;
}

.step h3 {
    color: var(--text-primary1);
    font-size: 1.1rem;
    margin-bottom: 0.7rem;
}

.step p {
    color: var(--text-primary4);
    font-size: 0.95rem;
    line-height: 1.6;
    margin: 0;
}

.step-arrow {
    flex-shrink: 0;
    color: var(--text-primary1);
    font-size: 2rem;
    font-weight: 700;
}

.statistics-section {
    margin-top: 2rem;
    border: 1.5px solid #90BDCD;
    padding: 3rem 8%;
    background: var(--white);
}

.statistics {
    display: flex;
    align-items: center;
    justify-content: space-around;
    max-width: 1100px;
    margin: 0 auto;
}

.stat-item {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.5rem;
    text-align: center;
}

.stat-value {
    font-family: "Archivo Black", sans-serif;
    font-size: clamp(2rem, 3.5vw, 3rem);
    color: var(--support1);
}

.stat-label {
    font-family: "Dosis", sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-primary3);
}

.stat-divider {
    width: 1.5px;
    height: 65px;
    background: #90BDCD;
}

@media (max-width: 900px) {

    .hero-section {
        padding: 4rem 6%;
        flex-direction: column;
        text-align: center;
    }

    .hero-content {
        max-width: 650px;
    }

    .hero-text {
        margin-left: auto;
        margin-right: auto;
    }

    .image-stack {
        width: min(85vw, 440px);
        height: 320px;
    }

    .steps {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 1.5rem;
    }

    .step {
        padding: 1.8rem 1rem;
    }

    .step-arrow {
        display: none;
    }
}

@media (max-width: 550px) {

    .hero-section {
        padding: 3rem 6%;
    }

    .hero-heading {
        font-size: clamp(1.7rem, 7vw, 2.4rem);
        white-space: normal;
    }

    .image-stack {
        height: 260px;
    }

    .how-it-works {
        padding: 3rem 7%;
    }

    .steps {
        display: flex;
        flex-direction: column;
        gap: 0.8rem;
    }

    .step {
        width: 100%;
    }

    .step-arrow {
        display: block;
        transform: rotate(90deg);
        font-size: 1.8rem;
    }

    .statistics-section {
        padding: 2.5rem 5%;
    }

    .statistics {
        display: grid;
        grid-template-columns: 1fr 1fr;
        row-gap: 2rem;
    }

    .stat-divider {
        display: none;
    }

    .stat-value {
        font-size: 2rem;
    }

    .stat-label {
        font-size: 0.9rem;
    }
}

</style>