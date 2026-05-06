// static/js/script.js

// Dark Mode

const darkBtn = document.getElementById("darkModeBtn");

darkBtn.addEventListener("click", () => {

    document.body.classList.toggle("dark-mode");

});

// Chart

const ctx = document.getElementById('libraryChart');

new Chart(ctx, {
    type: 'bar',

    data: {

        labels: ['Books', 'Students', 'Issued'],

        datasets: [{
            label: 'Library Analytics',
            data: [12, 19, 7],
            borderWidth: 1
        }]
    },

    options: {
        responsive: true
    }
});