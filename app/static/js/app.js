console.log("App.js loaded and executing...");

// UI Transitions for Script Generation
function showScriptForm() {
  console.log("Showing script form...");
  const form = document.querySelector('.floating-form');
  const output = document.getElementById('script-output');
  if (form) {
    form.style.display = 'block';
    form.scrollIntoView({ behavior: 'smooth' });
  }
  if (output) {
    output.innerHTML = ''; // Clear output when editing
  }
}

// Global HTMX Event Listeners on 'document'
document.addEventListener('htmx:beforeRequest', (event) => {
  console.log("HTMX beforeRequest triggered", event.detail.target.id);
  if (event.detail.target.id === 'script-output') {
    const form = document.querySelector('.floating-form');
    if (form) {
      console.log("Hiding form...");
      form.style.display = 'none';
    }
    startInteractiveLoader();
  }
});

document.addEventListener('htmx:afterRequest', (event) => {
  console.log("HTMX afterRequest triggered", event.detail.target.id, "Success:", event.detail.successful);
  if (event.detail.target.id === 'script-output') {
    stopInteractiveLoader();
    if (!event.detail.successful) {
      console.error("HTMX request failed");
      const output = document.getElementById('script-output');
      if (output) {
        output.innerHTML = `
          <section class="result error panel" style="margin-top: 20px; border-color: var(--primary);">
            <h2 style="color: var(--primary);">There is some error</h2>
            <p>We couldn't generate your script right now. Please try again later.</p>
            <div style="margin-top: 20px;">
                <button class="button secondary" onclick="showScriptForm()">Try Again</button>
            </div>
          </section>
        `;
      }
    }
  }
});

document.addEventListener('htmx:afterSwap', (event) => {
  console.log("HTMX afterSwap triggered", event.detail.target.id);
  if (event.detail.target.id === 'script-output') {
    startTypingScript();
  }
});

// Side Drawer Logic
document.addEventListener("DOMContentLoaded", () => {
  console.log("DOM Content Loaded");
  const toggle = document.getElementById('mobile-toggle');
  const close = document.getElementById('close-drawer');
  const drawer = document.getElementById('mobile-drawer');
  const overlay = document.getElementById('drawer-overlay');

  if (toggle && drawer && overlay) {
    toggle.addEventListener('click', () => {
      drawer.classList.add('open');
      overlay.classList.add('visible');
    });
    if (close) close.addEventListener('click', () => {
      drawer.classList.remove('open');
      overlay.classList.remove('visible');
    });
    overlay.addEventListener('click', () => {
      drawer.classList.remove('open');
      overlay.classList.remove('visible');
    });
  }
});

let loaderInterval;
function startInteractiveLoader() {
  console.log("Starting interactive loader...");
  const status = document.getElementById('loader-status');
  const subtext = document.getElementById('loader-subtext');
  if (!status || !subtext) {
    console.warn("Loader elements not found");
    return;
  }

  const steps = [
    { s: "Analyzing your request...", t: "Understanding target audience and tone..." },
    { s: "Brainstorming ideas...", t: "Generating creative hooks and angles..." },
    { s: "Drafting the script...", t: "Structuring the narrative flow..." },
    { s: "Polishing content...", t: "Ensuring high engagement and clarity..." },
    { s: "Finalizing...", t: "Formatting for your masterpiece..." }
  ];

  let currentStep = 0;
  status.innerText = steps[0].s;
  subtext.innerText = steps[0].t;

  loaderInterval = setInterval(() => {
    currentStep = (currentStep + 1) % steps.length;
    status.innerText = steps[currentStep].s;
    subtext.innerText = steps[currentStep].t;
  }, 3000);
}

function stopInteractiveLoader() {
  console.log("Stopping interactive loader...");
  if (loaderInterval) {
    clearInterval(loaderInterval);
  }
}

async function startTypingScript() {
  console.log("Starting typing effect...");
  const container = document.getElementById('script-result-container');
  if (!container) {
    console.warn("Script result container not found");
    return;
  }

  const dataTag = document.getElementById('script-sections-data');
  if (!dataTag) {
    console.warn("Script sections data tag not found");
    return;
  }

  let sections;
  try {
    sections = JSON.parse(dataTag.textContent);
  } catch (e) {
    console.error("Failed to parse script sections:", e);
    return;
  }
  
  const outputArea = document.getElementById('typed-script-content');
  const actionBar = document.getElementById('script-action-bar');
  
  if (!sections || !outputArea) return;

  outputArea.innerHTML = '';

  for (const section of sections) {
    const sectionDiv = document.createElement('div');
    sectionDiv.className = 'result-section';
    
    const headerDiv = document.createElement('div');
    headerDiv.className = 'result-header';
    headerDiv.innerHTML = `
      <span class="result-title">${section.title}</span>
      <span class="result-timestamp">${section.timestamp}</span>
    `;
    sectionDiv.appendChild(headerDiv);
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'result-content';
    sectionDiv.appendChild(contentDiv);
    
    outputArea.appendChild(sectionDiv);
    await typeText(contentDiv, section.content, 10);
  }

  if (actionBar) {
    actionBar.style.display = 'flex';
  }
}

function typeText(element, text, speed) {
  return new Promise((resolve) => {
    let i = 0;
    function type() {
      if (i < text.length) {
        element.innerHTML += text.charAt(i);
        i++;
        setTimeout(type, speed);
      } else {
        resolve();
      }
    }
    type();
  });
}
// PDF Download - Professional Document Engine
function downloadPDF() {
  console.log("Starting Professional PDF Engine...");
  
  // Robust jsPDF Initialization
  let jsPDF_Constructor;
  if (window.jspdf && window.jspdf.jsPDF) {
    jsPDF_Constructor = window.jspdf.jsPDF;
  } else if (window.jsPDF) {
    jsPDF_Constructor = window.jsPDF;
  } else {
    console.error("jsPDF library not found!");
    alert("The PDF generator is still loading. Please refresh and try again.");
    return;
  }

  // Grab Metadata from the form
  const form = document.getElementById('script-form');
  const metadata = {
    audience: form?.querySelector('[name="audience"]')?.value || "Not specified",
    duration: form?.querySelector('[name="duration"]')?.value || "Not specified",
    tone: form?.querySelector('[name="tone"]')?.value || "Not specified",
    language: form?.querySelector('[name="language"]')?.value || "Not specified",
    date: new Date().toLocaleDateString()
  };

  const dataTag = document.getElementById('script-sections-data');
  if (!dataTag) return;
  const sections = JSON.parse(dataTag.textContent);
  
  const doc = new jsPDF_Constructor({ orientation: 'p', unit: 'mm', format: 'a4' });

  const pageWidth = 210;
  const pageHeight = 297;
  const margin = 20;
  const contentWidth = pageWidth - (margin * 2);
  let y = 25;

  // --- PAGE 1: HEADER & METADATA ---
  doc.setFont("helvetica", "bold");
  doc.setFontSize(26);
  doc.setTextColor(0);
  doc.text("MY CONTENT BUDDY", pageWidth / 2, y, { align: "center" });
  
  y += 8;
  doc.setDrawColor(0);
  doc.setLineWidth(0.8);
  doc.line(margin, y, pageWidth - margin, y);
  
  y += 15;
  doc.setFontSize(14);
  doc.text("VIDEO SCRIPT PROJECT", margin, y);
  
  y += 10;
  doc.setFont("helvetica", "normal");
  doc.setFontSize(10);
  doc.setTextColor(80);
  
  const metaLines = [
    `Created On: ${metadata.date}`,
    `Target Audience: ${metadata.audience}`,
    `Duration: ${metadata.duration}`,
    `Tone: ${metadata.tone}`,
    `Language: ${metadata.language}`
  ];
  
  metaLines.forEach(line => {
    doc.text(line, margin, y);
    y += 5;
  });

  y += 10;
  doc.setDrawColor(200);
  doc.setLineWidth(0.2);
  doc.line(margin, y, pageWidth - margin, y);
  y += 15;

  // --- SCRIPT CONTENT ---
  sections.forEach((section, index) => {
    // Check for page overflow before section title
    if (y > pageHeight - 40) {
      doc.addPage();
      y = 25;
    }

    // Section Headline (Center & Bold)
    doc.setFont("helvetica", "bold");
    doc.setFontSize(16);
    doc.setTextColor(0);
    doc.text(section.title.toUpperCase(), pageWidth / 2, y, { align: "center" });

    // Timestamp (Right Aligned)
    doc.setFont("helvetica", "italic");
    doc.setFontSize(11);
    doc.setTextColor(100);
    doc.text(`[${section.timestamp}]`, pageWidth - margin, y, { align: "right" });

    y += 12;

    // Content (Left Aligned, Selectable Text)
    doc.setFont("helvetica", "normal");
    doc.setFontSize(12);
    doc.setTextColor(30);
    
    const lines = doc.splitTextToSize(section.content, contentWidth);
    
    // Render lines with page-break awareness
    lines.forEach(line => {
      if (y > pageHeight - 20) {
        doc.addPage();
        y = 25;
      }
      doc.text(line, margin, y);
      y += 7; // Line height
    });
    
    y += 12; // Spacing between sections
  });

  // Add Page Numbers
  const pageCount = doc.internal.getNumberOfPages();
  for (let i = 1; i <= pageCount; i++) {
    doc.setPage(i);
    doc.setFontSize(8);
    doc.setTextColor(150);
    doc.text(`Page ${i} of ${pageCount}`, pageWidth / 2, pageHeight - 10, { align: "center" });
  }

  // Save PDF
  doc.save(`Script_${metadata.date.replace(/\//g, '-')}.pdf`);
  console.log("Professional PDF Saved.");
}

