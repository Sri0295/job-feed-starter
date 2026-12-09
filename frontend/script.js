
// ----------------------------------
// 1. API Configuration
// ----------------------------------

const API_URL = "http://127.0.0.1:8000/jobs";


// ----------------------------------
// 2. Get HTML Elements
// ----------------------------------

const jobList = document.getElementById("jobList");

const roleSearch = document.getElementById("roleSearch");

const cityFilter = document.getElementById("cityFilter");

const clearFilters = document.getElementById("clearFilters");

const jobCount = document.getElementById("jobCount");

const loadingMessage = document.getElementById("loadingMessage");

const errorMessage = document.getElementById("errorMessage");

const emptyMessage = document.getElementById("emptyMessage");


// ----------------------------------
// 3. Store Jobs
// ----------------------------------

let allJobs = [];


// ----------------------------------
// 4. Fetch Jobs from Backend
// ----------------------------------

async function fetchJobs() {

    try {

        loadingMessage.hidden = false;
        errorMessage.hidden = true;

        const response = await fetch(API_URL);

        if (!response.ok) {
            throw new Error("Unable to fetch jobs");
        }

        allJobs = await response.json();

        populateCities();

        displayJobs(allJobs);

    } catch (error) {

        console.error("Error:", error);

        errorMessage.textContent =
            "Unable to load jobs. Please check whether the backend server is running.";

        errorMessage.hidden = false;

        jobCount.textContent = "0 jobs";

    } finally {

        loadingMessage.hidden = true;

    }

}


// ----------------------------------
// 5. Populate City Dropdown
// ----------------------------------

function populateCities() {

    const cities = [
        ...new Set(
            allJobs
                .map(job => job.city)
                .filter(city => city)
        )
    ];

    cities.sort();

    cityFilter.innerHTML = '<option value="">All Cities</option>';

    cities.forEach(city => {

        const option = document.createElement("option");

        option.value = city;

        option.textContent = city;

        cityFilter.appendChild(option);

    });

}


// ----------------------------------
// 6. Display Job Cards
// ----------------------------------

function displayJobs(jobs) {

    jobList.innerHTML = "";

    jobCount.textContent =
        `${jobs.length} ${jobs.length === 1 ? "job" : "jobs"} found`;

    emptyMessage.hidden = jobs.length !== 0;

    jobs.forEach(job => {

        const card = document.createElement("article");

        card.className = "job-card";

        const title = document.createElement("h3");
        title.className = "job-title";
        title.textContent = job.title || "Untitled Role";

        const company = document.createElement("p");
        company.className = "company-name";
        company.textContent = job.company || "Company not specified";

        const meta = document.createElement("div");
        meta.className = "job-meta";

        [job.city, job.experience, job.work_mode].forEach(value => {

            if (value) {

                const tag = document.createElement("span");

                tag.className = "job-tag";

                tag.textContent = value;

                meta.appendChild(tag);

            }

        });

        const description = document.createElement("p");
        description.className = "job-description";
        description.textContent =
            job.description || "Explore this opportunity and learn more.";

        card.appendChild(title);
        card.appendChild(company);
        card.appendChild(meta);
        card.appendChild(description);

        if (job.apply_url) {

            const applyLink = document.createElement("a");

            applyLink.className = "apply-link";

            applyLink.href = job.apply_url;

            applyLink.target = "_blank";

            applyLink.rel = "noopener noreferrer";

            applyLink.textContent = "View Opportunity →";

            card.appendChild(applyLink);

        }

        jobList.appendChild(card);

    });

}


// ----------------------------------
// 7. Apply Filters
// ----------------------------------

function applyFilters() {

    const searchText = roleSearch.value.trim().toLowerCase();

    const selectedCity = cityFilter.value.toLowerCase();

    const filteredJobs = allJobs.filter(job => {

        const matchesRole =
            (job.title || "").toLowerCase().includes(searchText);

        const matchesCity =
            !selectedCity ||
            (job.city || "").toLowerCase() === selectedCity;

        return matchesRole && matchesCity;

    });

    displayJobs(filteredJobs);

}


// ----------------------------------
// 8. Clear Filters
// ----------------------------------

function resetFilters() {

    roleSearch.value = "";

    cityFilter.value = "";

    displayJobs(allJobs);

}


// ----------------------------------
// 9. Event Listeners
// ----------------------------------

roleSearch.addEventListener("input", applyFilters);

cityFilter.addEventListener("change", applyFilters);

clearFilters.addEventListener("click", resetFilters);


// ----------------------------------
// 10. Start Application
// ----------------------------------

fetchJobs();
