// Interactive map and dynamic filtering logic for ArchaeoMap (developed with AI assistance)

document.addEventListener("DOMContentLoaded", () => {
    const mapElement = document.getElementById("map");
    if (!mapElement) return;

    const map = L.map("map").setView([40.05, 9.05], 8);

    const topoLayer = L.tileLayer(
        "https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}",
        {
            maxZoom: 18,
            attribution: "Tiles &copy; Esri"
        }
    );

    const satelliteLayer = L.tileLayer(
        "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        {
            maxZoom: 18,
            attribution: "Tiles &copy; Esri"
        }
    );

    topoLayer.addTo(map);
    L.control.layers({ "Topographic Map": topoLayer, "Satellite": satelliteLayer }).addTo(map);

    let markersLayer = L.layerGroup().addTo(map);

    const searchInput = document.getElementById("search-input");
    const categorySelect = document.getElementById("category-select");
    const eraSelect = document.getElementById("era-select");
    const resetBtn = document.getElementById("reset-filters");
    const sitesList = document.getElementById("sites-list");
    const resultsCount = document.getElementById("results-count");

    async function loadSites() {
        const params = new URLSearchParams({
            search: searchInput.value,
            category: categorySelect.value,
            era: eraSelect.value
        });

        const response = await fetch(`/api/sites?${params.toString()}`);
        const sites = await response.json();

        markersLayer.clearLayers();
        sitesList.innerHTML = "";
        resultsCount.textContent = `${sites.length} site${sites.length === 1 ? "" : "s"} found`;

        sites.forEach(site => {
            const marker = L.marker([site.latitude, site.longitude]);

            let statusBadge = "";
            if (site.user_status === "visited") {
                statusBadge = `<span class="badge bg-success mb-1">Visited</span><br>`;
            } else if (site.user_status === "wishlist") {
                statusBadge = `<span class="badge bg-warning text-dark mb-1">Wishlist</span><br>`;
            }

            const popupHtml = `
                <div style="min-width: 200px;">
                    ${statusBadge}
                    <h6 class="fw-bold mb-1">${site.name}</h6>
                    <small class="text-muted d-block mb-2">${site.category} &bull; ${site.era}<br>Municipality: ${site.municipality}</small>
                    <a href="/site/${site.id}" class="btn btn-sm btn-primary text-white w-100">View Details</a>
                </div>
            `;
            marker.bindPopup(popupHtml);
            marker.addTo(markersLayer);

            const card = document.createElement("div");
            card.className = "card site-card p-2";
            card.innerHTML = `
                <div class="d-flex justify-content-between align-items-start">
                    <strong class="small">${site.name}</strong>
                    ${site.user_status === "visited" ? '<span class="badge bg-success">Visited</span>' : ""}
                    ${site.user_status === "wishlist" ? '<span class="badge bg-warning text-dark">Wishlist</span>' : ""}
                </div>
                <small class="text-muted">${site.category} &bull; ${site.municipality}</small>
            `;

            card.addEventListener("click", () => {
                map.setView([site.latitude, site.longitude], 13);
                marker.openPopup();
            });

            sitesList.appendChild(card);
        });
    }

    searchInput.addEventListener("input", loadSites);
    categorySelect.addEventListener("change", loadSites);
    eraSelect.addEventListener("change", loadSites);

    resetBtn.addEventListener("click", () => {
        searchInput.value = "";
        categorySelect.value = "";
        eraSelect.value = "";
        loadSites();
        map.setView([40.05, 9.05], 8);
    });

    loadSites();
});
