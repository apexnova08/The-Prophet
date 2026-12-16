const API_URL = "https://the-prophet.onrender.com/shipsdata";
const IMAGE_URL = "https://images.evetech.net/types/{id}/render?size=32";
const GREEN_NODE_RATE = 1.388;

const searchInput = document.getElementById("search");
const statusEl = document.getElementById("status");
const tbody = document.getElementById("ships");

const copyPopup = document.createElement("div");
copyPopup.className = "copy-popup";
copyPopup.textContent = "Copied!";
document.body.appendChild(copyPopup);

let popupTimeout;

let ships = [];

function makeIcon(ship) {
    const img = document.createElement("img");
    img.src = IMAGE_URL.replace("{id}", ship.id);
    img.alt = ship.name;
    img.width = 32;
    img.height = 32;
    img.loading = "lazy";   // only load icons as they scroll into view

    img.onerror = () => {
        img.onerror = null; // Prevent infinite error loops
        img.src = `https://images.evetech.net/types/${ship.id}/icon?size=128`;
    };

    return img;
}

function makeRow(ship) {
    const tr = document.createElement("tr");

    const iconCell = document.createElement("td");
    iconCell.appendChild(makeIcon(ship));
    tr.appendChild(iconCell);

    const price = Math.round(ship.price);
    const greenNode = Math.round(ship.price * GREEN_NODE_RATE);

    for (const [i, text] of [
        ship.name,
        ship.group,
        `${price.toLocaleString()} ISK`,
        `${greenNode.toLocaleString()} ISK`
    ].entries()) {
        const td = document.createElement("td");

        if (i === 3) {
            const badge = document.createElement("span");

            badge.textContent = text;
            badge.style.cssText = `
                display: inline-block;
                padding: 4px 9px;
                color: var(--accent);
                border: 1px solid var(--accent);
                border-radius: 6px;
                cursor: pointer;
            `;

            badge.title = "Click to copy";

            badge.addEventListener("click", async (event) => {
                try {
                    await navigator.clipboard.writeText(String(greenNode));

                    copyPopup.style.left = `${event.clientX}px`;
                    copyPopup.style.top = `${event.clientY}px`;

                    copyPopup.classList.add("show");

                    clearTimeout(popupTimeout);
                    popupTimeout = setTimeout(() => {
                        copyPopup.classList.remove("show");
                    }, 1000);

                } catch (err) {
                    statusEl.textContent = "Failed to copy to clipboard.";
                }
            });

            td.appendChild(badge);
        } else {
            td.textContent = text;
        }

        tr.appendChild(td);
    }

    return tr;
}

function render() {
    const query = searchInput.value.trim().toLowerCase();
    const matches = ships.filter(
        (s) => s.name.toLowerCase().includes(query) || s.group.toLowerCase().includes(query)
    );
    tbody.replaceChildren(...matches.map(makeRow));
    statusEl.textContent = `Showing ${matches.length} of ${ships.length} ships`;
}

async function load() {
    statusEl.textContent = "Loading ships. The server can take up to a minute to wake up.";
    try {
        const res = await fetch(API_URL);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();

        // The service answers with {"message": "..."} while it is still starting up
        if (data.message) {
            statusEl.textContent = data.message;
            setTimeout(load, 5000);
            return;
        }

        ships = Object.entries(data)
            .map(([key, s]) => ({
                id: s.id ?? key,   // fall back to the database key if a ship has no id field
                name: String(s.name ?? ""),
                group: String(s.group ?? ""),
                price: Number(s.price) || 0,
            }))
            .sort((a, b) => b.price - a.price || a.name.localeCompare(b.name));   // price high to low

        render();
    } catch (err) {
        statusEl.textContent = `Could not load ships (${err.message}). Trying again in 10 seconds.`;
        setTimeout(load, 10000);
    }
}

searchInput.addEventListener("input", render);   // filter on every keystroke
load();
