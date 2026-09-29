/**
 * Neural Species Engine Frontend Logic
 * Integrates with FastAPI backend powered by Google PaliGemma-3B via NVIDIA NIM
 */

// DOM Elements
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const urlInput = document.getElementById('url-input');
const btnFetchUrl = document.getElementById('btn-fetch-url');
const loadingState = document.getElementById('loading-state');
const loadingStepText = document.getElementById('loading-step-text');
const errorMessage = document.getElementById('error-message');
const errorTitle = document.getElementById('error-title');
const errorDesc = document.getElementById('error-desc');
const imagePreviewContainer = document.getElementById('image-preview-container');
const resultsData = document.getElementById('results-data');
const resultImage = document.getElementById('result-image');
const bboxContainer = document.getElementById('bbox-container');
const btnToggleBbox = document.getElementById('btn-toggle-bbox');
const bboxToggleLabel = document.getElementById('bbox-toggle-label');
const paligemmaCaption = document.getElementById('paligemma-caption');
const inferenceTimeBadge = document.getElementById('inference-time-badge');

// Specimen Details Elements
const speciesName = document.getElementById('species-name');
const scientificName = document.getElementById('scientific-name');
const confidenceBadge = document.getElementById('confidence-badge');
const conservationBadge = document.getElementById('conservation-badge');
const conservationDot = document.getElementById('conservation-dot');
const conservationText = document.getElementById('conservation-text');
const dietBadge = document.getElementById('diet-badge');
const kingdomBadge = document.getElementById('kingdom-badge');
const taxonomyChain = document.getElementById('taxonomy-chain');

const descText = document.getElementById('desc-text');
const scientificInfoText = document.getElementById('scientific-info-text');
const ecologyText = document.getElementById('ecology-text');
const habitatText = document.getElementById('habitat-text');
const environmentText = document.getElementById('environment-text');
const dietText = document.getElementById('diet-text');
const lifestyleText = document.getElementById('lifestyle-text');
const funFactsList = document.getElementById('fun-facts-list');

// Action Buttons
const btnSpeak = document.getElementById('btn-speak');
const btnCopyReport = document.getElementById('btn-copy-report');
const toast = document.getElementById('toast');
const sampleButtons = document.querySelectorAll('.sample-btn');

const API_BASE = 'http://127.0.0.1:8000';
let currentAnalysisData = null;
let showBboxes = true;

// Sample specimens image URLs for instant demo testing
const SAMPLE_URLS = {
    lion: "https://images.unsplash.com/photo-1534188753412-3e26d0d618d6?w=600&auto=format&fit=crop&q=80",
    tiger: "https://images.unsplash.com/photo-1561731216-c3a4d99437d5?w=600&auto=format&fit=crop&q=80",
    sunflower: "https://images.unsplash.com/photo-1597848212624-a19eb35e2651?w=600&auto=format&fit=crop&q=80",
    eagle: "https://images.unsplash.com/photo-1611689342806-0863700ce1e4?w=600&auto=format&fit=crop&q=80",
    elephant: "https://images.unsplash.com/photo-1557050543-4d5f4e07ef46?w=600&auto=format&fit=crop&q=80"
};

// Event Listeners
dropZone.addEventListener('click', () => fileInput.click());

dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('border-indigo-400', 'bg-indigo-950/30');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('border-indigo-400', 'bg-indigo-950/30');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('border-indigo-400', 'bg-indigo-950/30');
    if (e.dataTransfer && e.dataTransfer.files.length > 0) {
        handleFile(e.dataTransfer.files[0]);
    }
});

fileInput.addEventListener('change', (e) => {
    const target = e.target;
    if (target.files && target.files.length > 0) {
        handleFile(target.files[0]);
    }
});

btnFetchUrl.addEventListener('click', () => {
    const url = urlInput.value.trim();
    if (!url) {
        showError("Invalid URL", "Please enter a valid image web link.");
        return;
    }
    handleUrl(url);
});

urlInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        btnFetchUrl.click();
    }
});

// Sample specimen clicks
sampleButtons.forEach(btn => {
    btn.addEventListener('click', () => {
        const species = btn.dataset.species;
        if (species && SAMPLE_URLS[species]) {
            handleUrl(SAMPLE_URLS[species]);
        }
    });
});

// Toggle Bounding Boxes
btnToggleBbox.addEventListener('click', () => {
    showBboxes = !showBboxes;
    bboxContainer.style.display = showBboxes ? 'block' : 'none';
    bboxToggleLabel.textContent = showBboxes ? 'Boxes (ON)' : 'Boxes (OFF)';
});

// Text-to-Speech
btnSpeak.addEventListener('click', () => {
    if (!currentAnalysisData) return;
    if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
        const text = `${currentAnalysisData.species}. Scientific name: ${currentAnalysisData.scientific_name}. ${currentAnalysisData.description} Native habitat: ${currentAnalysisData.habitat}`;
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        window.speechSynthesis.speak(utterance);
        showToast("Playing audio narration...");
    } else {
        showToast("Audio synthesis not supported in this browser.");
    }
});

// Copy Report to Clipboard
btnCopyReport.addEventListener('click', () => {
    if (!currentAnalysisData) return;
    const d = currentAnalysisData;
    const report = `# ${d.species} (${d.scientific_name})
**PaliGemma Visual Observation**: ${d.paligemma_detection?.visual_caption || 'N/A'}
**Conservation Status**: ${d.conservation_status}
**Diet Category**: ${d.diet_type || 'N/A'}

## Taxonomic Classification
- Kingdom: ${d.taxonomy?.kingdom || 'N/A'}
- Phylum: ${d.taxonomy?.phylum || 'N/A'}
- Class: ${d.taxonomy?.class || 'N/A'}
- Order: ${d.taxonomy?.order || 'N/A'}
- Family: ${d.taxonomy?.family || 'N/A'}
- Genus: ${d.taxonomy?.genus || 'N/A'}
- Species: ${d.taxonomy?.species || 'N/A'}

## Description & Morphology
${d.description}

## Scientific Information
${d.scientific_information}

## Ecology & Ecosystem Role
${d.ecology}

## Habitat & Distribution
${d.habitat}

## Survival Environment & Climate
${d.survival_environment}

## Diet & Feeding Strategy
${d.diet}

## Behavior & Social Lifestyle
${d.behavior}

## Fascinating Facts
${d.fun_facts?.map(f => `- ${f}`).join('\n') || 'N/A'}
`;
    navigator.clipboard.writeText(report).then(() => {
        showToast("Biological report copied to clipboard!");
    }).catch(() => {
        showToast("Failed to copy report.");
    });
});

async function handleFile(file) {
    if (!file.type.startsWith('image/')) {
        showError('Invalid File Type', 'Please upload a valid image file (JPEG, PNG, WEBP).');
        return;
    }
    
    startLoading();
    
    // Set local preview
    const reader = new FileReader();
    reader.onload = (e) => {
        if (e.target && typeof e.target.result === 'string') {
            resultImage.src = e.target.result;
        }
    };
    reader.readAsDataURL(file);

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch(`${API_BASE}/predict`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const errJson = await response.json().catch(() => ({}));
            throw new Error(errJson.detail || `Server status: ${response.status}`);
        }

        const data = await response.json();
        renderAnalysis(data);
    } catch (error) {
        console.error(error);
        stopLoading();
        showError('Analysis Failed', error.message || 'Check if FastAPI backend is running on http://127.0.0.1:8000.');
    }
}

async function handleUrl(imageUrl) {
    startLoading();
    resultImage.src = imageUrl;

    try {
        const response = await fetch(`${API_BASE}/predict-url`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: imageUrl })
        });

        if (!response.ok) {
            const errJson = await response.json().catch(() => ({}));
            throw new Error(errJson.detail || `Server status: ${response.status}`);
        }

        const data = await response.json();
        renderAnalysis(data);
    } catch (error) {
        console.error(error);
        stopLoading();
        showError('URL Analysis Failed', error.message || 'Unable to fetch or analyze the provided image URL.');
    }
}

function startLoading() {
    hideError();
    imagePreviewContainer.classList.add('hidden');
    resultsData.classList.add('hidden');
    loadingState.classList.remove('hidden');
    loadingState.classList.add('flex');
    
    // Animate loading text steps
    const steps = [
        "Transmitting image tensor to Google PaliGemma-3B...",
        "Detecting visual morphology and living organisms...",
        "Synthesizing taxonomy and ecological profile...",
        "Finalizing biological dossier..."
    ];
    let stepIndex = 0;
    loadingStepText.textContent = steps[0];
    const interval = setInterval(() => {
        stepIndex = (stepIndex + 1) % steps.length;
        if (loadingState.classList.contains('hidden')) {
            clearInterval(interval);
        } else {
            loadingStepText.textContent = steps[stepIndex];
        }
    }, 1800);
}

function stopLoading() {
    loadingState.classList.add('hidden');
    loadingState.classList.remove('flex');
}

function renderAnalysis(data) {
    currentAnalysisData = data;
    stopLoading();

    // 1. Primary Headers
    speciesName.textContent = data.species || "Unknown Organism";
    scientificName.textContent = data.scientific_name ? `Scientific: ${data.scientific_name}` : "";
    confidenceBadge.textContent = `${data.paligemma_detection?.confidence_score || data.confidence || 98.5}% Match`;

    // 2. Meta Pills (Conservation, Diet, Kingdom)
    const cLevel = (data.conservation_level || "least_concern").toLowerCase();
    renderConservationBadge(cLevel, data.conservation_status);
    
    dietBadge.textContent = data.diet_type || "Heterotroph";
    kingdomBadge.textContent = data.taxonomy?.kingdom || "Eukaryota";

    // 3. Taxonomy Chain
    renderTaxonomyChain(data.taxonomy);

    // 4. PaliGemma Vision Card
    paligemmaCaption.textContent = data.paligemma_detection?.visual_caption 
        ? `“${data.paligemma_detection.visual_caption}”`
        : "Visual observation generated by Google PaliGemma.";
    inferenceTimeBadge.textContent = `${data.paligemma_detection?.inference_time_seconds || 1.2}s inference`;

    // 5. Render Bounding Boxes
    renderBoundingBoxes(data.paligemma_detection?.bounding_boxes || []);

    // 6. Detailed Biological Content Blocks
    descText.textContent = data.description || "No description available.";
    scientificInfoText.textContent = data.scientific_information || "No anatomical information available.";
    ecologyText.textContent = data.ecology || "No ecological profile available.";
    habitatText.textContent = data.habitat || "No habitat data available.";
    environmentText.textContent = data.survival_environment || "No survival environment data available.";
    dietText.textContent = data.diet || "No diet information available.";
    lifestyleText.textContent = data.behavior || "No behavioral data available.";

    // 7. Fun Facts List
    funFactsList.innerHTML = '';
    const facts = data.fun_facts || [];
    if (facts.length > 0) {
        facts.forEach(fact => {
            const li = document.createElement('li');
            li.className = 'flex items-start gap-2.5 p-2.5 rounded-xl bg-slate-900/50 border border-slate-800/80';
            li.innerHTML = `
                <span class="w-5 h-5 rounded-full bg-yellow-500/20 text-yellow-300 font-bold text-xs flex items-center justify-center shrink-0 mt-0.5">✦</span>
                <span class="leading-relaxed">${fact}</span>
            `;
            funFactsList.appendChild(li);
        });
    } else {
        funFactsList.innerHTML = '<li class="text-slate-500 italic">No additional facts recorded.</li>';
    }

    // Reveal UI
    imagePreviewContainer.classList.remove('hidden');
    resultsData.classList.remove('hidden');

    // Smooth scroll into results
    resultsData.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function renderConservationBadge(level, fullText) {
    conservationBadge.className = 'flex items-center gap-1.5 px-3 py-1 rounded-xl text-xs font-bold border ';
    conservationDot.className = 'w-2 h-2 rounded-full ';

    if (level.includes('endanger') || level.includes('critical')) {
        conservationBadge.classList.add('bg-rose-500/10', 'text-rose-300', 'border-rose-500/30');
        conservationDot.classList.add('bg-rose-400', 'animate-pulse');
        conservationText.textContent = fullText || "Endangered (IUCN)";
    } else if (level.includes('vulnerab')) {
        conservationBadge.classList.add('bg-amber-500/10', 'text-amber-300', 'border-amber-500/30');
        conservationDot.classList.add('bg-amber-400');
        conservationText.textContent = fullText || "Vulnerable (IUCN)";
    } else if (level.includes('near')) {
        conservationBadge.classList.add('bg-yellow-500/10', 'text-yellow-300', 'border-yellow-500/30');
        conservationDot.classList.add('bg-yellow-400');
        conservationText.textContent = fullText || "Near Threatened (IUCN)";
    } else {
        conservationBadge.classList.add('bg-emerald-500/10', 'text-emerald-300', 'border-emerald-500/30');
        conservationDot.classList.add('bg-emerald-400');
        conservationText.textContent = fullText || "Least Concern (IUCN)";
    }
}

function renderTaxonomyChain(tax) {
    taxonomyChain.innerHTML = '';
    if (!tax) return;

    const ranks = ['kingdom', 'phylum', 'class', 'order', 'family', 'genus', 'species'];
    const validRanks = ranks.filter(r => tax[r]);

    validRanks.forEach((rank, idx) => {
        const item = document.createElement('div');
        item.className = 'flex items-center gap-1';
        item.innerHTML = `
            <span class="px-2 py-0.5 rounded-md bg-slate-800/90 text-slate-300 border border-slate-700/60 font-medium">
                <span class="text-[10px] text-slate-500 uppercase mr-1">${rank[0].toUpperCase()}:</span>${tax[rank]}
            </span>
            ${idx < validRanks.length - 1 ? '<span class="text-slate-600">›</span>' : ''}
        `;
        taxonomyChain.appendChild(item);
    });
}

function renderBoundingBoxes(boxes) {
    bboxContainer.innerHTML = '';
    if (!boxes || boxes.length === 0) return;

    boxes.forEach(box => {
        const div = document.createElement('div');
        div.className = 'bbox-overlay';
        div.style.top = `${box.ymin}%`;
        div.style.left = `${box.xmin}%`;
        div.style.width = `${Math.max(4, box.xmax - box.xmin)}%`;
        div.style.height = `${Math.max(4, box.ymax - box.ymin)}%`;

        const label = document.createElement('span');
        label.className = 'bbox-label';
        label.textContent = box.label || 'Subject';

        div.appendChild(label);
        bboxContainer.appendChild(div);
    });
}

function showError(title, message) {
    errorTitle.textContent = title;
    errorDesc.textContent = message;
    errorMessage.classList.remove('hidden');
}

function hideError() {
    errorMessage.classList.add('hidden');
}

function showToast(message) {
    toast.textContent = message;
    toast.classList.remove('translate-y-20', 'opacity-0');
    toast.classList.add('translate-y-0', 'opacity-100');
    setTimeout(() => {
        toast.classList.add('translate-y-20', 'opacity-0');
        toast.classList.remove('translate-y-0', 'opacity-100');
    }, 3200);
}
