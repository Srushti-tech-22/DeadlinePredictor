
console.log("Deadline Disaster Predictor Started!");

const forms = document.querySelectorAll("form");

forms.forEach(function(form) {

    form.addEventListener("submit", function() {

        console.log("Task submitted!");

    });

});
