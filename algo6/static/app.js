const socket = io();

/* ---- Live Price Update ---- */
socket.on("ticker_update", data => {
    const card = document.getElementById(data.symbol);
    if (!card) return;

    let price = parseFloat(data.price);

    card.querySelector(".price").textContent = price;
});


/* ---- Toggle Menu on Price Click ---- */
function toggleMenu(symbol) {

    // Close all other menus first
    document.querySelectorAll(".menu").forEach(m => {
        m.style.display = "none";
    });

    let menu = document.getElementById("menu-" + symbol);

    if (menu.style.display === "block")
        menu.style.display = "none";
    else
        menu.style.display = "block";
}


/* ---- Open Pages ---- */
function openPage(type, symbol) {

    let url = "/" + type + "/" + symbol;

    window.open(url, "_blank");

    // Hide menu after click
    document.getElementById("menu-" + symbol).style.display = "none";
}