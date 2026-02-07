let directorName = "Guest";
let lastStep = null;

// === ENTER STUDIO (Transition) ===
function enterStudio() {
    const input = document.getElementById("directorNameInput");
    if(input.value.trim()) directorName = input.value.trim();

    document.getElementById("displayDirectorName").innerText = directorName;

    const landing = document.getElementById("landing-page");
    const app = document.getElementById("main-app");

    // Fade out
    landing.style.opacity = "0";
    landing.style.transform = "scale(1.1)";

    setTimeout(() => {
        landing.style.display = "none";
        app.style.display = "flex";
        // Force reflow
        void app.offsetWidth;
        // Fade in
        app.style.opacity = "1";
        app.style.transform = "scale(1)";
    }, 800);
}

// Allow Enter Key
document.getElementById("directorNameInput").addEventListener("keypress", (e) => {
    if(e.key === "Enter") enterStudio();
});

// === GENERATE CONTENT ===
function generate(step) {
    const idea = document.getElementById("idea").value;
    const tone = document.getElementById("toneSelect").value;
    const output = document.getElementById("output");

    if(!idea.trim()) {
        output.innerText = "⚠️ SYSTEM ALERT: Please enter a story idea first.";
        return;
    }

    lastStep = step;
    output.innerText = `🔄 PROCESSING ${step.toUpperCase()}... PLEASE WAIT...`;

    fetch("/generate_content", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            storyline: idea,
            step: step,
            tone: tone,
            director: directorName
        })
    })
    .then(res => res.json())
    .then(data => {
        output.innerText = data.screenplay;
        updateStats(data.screenplay);
    })
    .catch(err => {
        output.innerText = "❌ SERVER ERROR: Check your Flask console.";
    });
}

function regenerate() {
    if(lastStep) generate(lastStep);
}

// === DOWNLOADS ===
function downloadDOCX() {
    downloadRequest("/download_docx");
}
function downloadPDF() {
    downloadRequest("/download_pdf");
}
function downloadTXT() {
    downloadRequest("/download_txt");
}

function downloadRequest(endpoint) {
    const text = document.getElementById("output").innerText;
    if(text.length < 20) return alert("Generate some content first!");

    fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content: text })
    })
    .then(res => res.blob())
    .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        // Guess extension based on endpoint
        const ext = endpoint.includes("pdf") ? "pdf" : endpoint.includes("docx") ? "docx" : "txt";
        a.download = `scriptoria_export.${ext}`;
        document.body.appendChild(a);
        a.click();
        a.remove();
    });
}

// === WORD COUNTER ===
function updateStats(text) {
    const words = text.trim().split(/\s+/).length;
    const pages = Math.ceil(words / 250);
    document.getElementById("stats").innerHTML = `${words} Words<br>~${pages} Pages`;
}