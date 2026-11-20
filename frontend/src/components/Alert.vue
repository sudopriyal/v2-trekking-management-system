<template>
    <div
        v-if="message"
        class="alert"
        :class="type === 'success' ? 'alert-success' : 'alert-danger'"
        role="alert"
    >
        {{ message }}
    </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const message = ref("")
const type = ref("success")

function showAlert(event) {

    message.value = event.detail.message
    type.value = event.detail.type || "success"

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    })

    setTimeout(() => {
        message.value = ""
    }, 3000)
}

onMounted(() => {
    window.addEventListener("global-alert", showAlert)
})

onUnmounted(() => {
    window.removeEventListener("global-alert", showAlert)
})
</script>