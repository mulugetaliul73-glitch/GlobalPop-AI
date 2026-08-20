// ================================================================
// GLOBALPOP-AI - ULTIMATE DEBUG VERSION (FORCES OUTPUT)
// ================================================================

console.log('🔥 main.js loaded successfully!');

let predictionCounter = 0;
let isPredicting = false;

// ================================================================
// GET PREDICTION - WITH FORCED OUTPUT
// ================================================================

async function getPrediction() {
    console.log('✅ getPrediction() called');

    // --- Force alert to confirm function runs ---
    alert('🔥 getPrediction() function is running!');

    if (isPredicting) return;

    const location = document.getElementById('locationInput').value || 'Unknown Location';
    const resultCard = document.getElementById('resultCard');
    const loadingIndicator = document.getElementById('loadingIndicator');
    const resultContent = document.getElementById('resultContent');
    const resultBadge = document.getElementById('resultBadge');

    // Ensure result card is visible
    if (resultCard) {
        resultCard.style.display = 'block';
        resultCard.style.border = '3px solid #FF6B6B';
    }

    isPredicting = true;
    loadingIndicator.style.display = 'block';
    resultContent.style.display = 'none';
    resultBadge.textContent = 'Processing...';
    resultBadge.style.background = 'linear-gradient(135deg, #F59E0B, #EF4444)';

    try {
        console.log('📡 Sending request to /api/predict with location:', location);

        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ location: location })
        });

        const data = await response.json();
        console.log('📥 Received response:', data);

        // --- FORCE POPUP WITH RESULT ---
        alert('✅ Population: ' + data.population_formatted);

        if (data.status === 'success') {
            // Update all fields
            document.getElementById('resultLocation').textContent = data.location || 'Unknown';
            document.getElementById('resultPopulation').textContent = data.population_formatted || data.population_estimate.toLocaleString();
            document.getElementById('resultConfidence').textContent = data.confidence_percent || (data.confidence * 100).toFixed(1) + '%';
            document.getElementById('resultGrowth').textContent = data.growth_percent || (data.growth_rate * 100).toFixed(1) + '%';
            document.getElementById('resultYearDisplay').textContent = data.year || new Date().getFullYear();
            document.getElementById('resultProcessing').textContent = data.processing_time_ms + ' ms';
            document.getElementById('resultMessage').textContent = data.message || '';
            document.getElementById('resultTimestamp').textContent = '⏱️ ' + new Date().toLocaleString();

            const modelEl = document.getElementById('resultModel');
            if (modelEl) modelEl.textContent = '🧠 ' + (data.model_used || 'AI Model');

            // Show result
            loadingIndicator.style.display = 'none';
            resultContent.style.display = 'block';
            resultBadge.textContent = '✅ Complete';
            resultBadge.style.background = 'linear-gradient(135deg, #10B981, #3B82F6)';
            resultCard.style.borderColor = '#10B981';
            resultCard.style.boxShadow = '0 0 30px rgba(16, 185, 129, 0.2)';

            predictionCounter++;
            updatePredictionCounter();
            updateHeroStats();

            console.log('✅ Prediction displayed successfully!');
        } else {
            throw new Error(data.message || 'Unknown error');
        }
    } catch (error) {
        console.error('❌ Error in getPrediction:', error);
        loadingIndicator.style.display = 'none';
        resultContent.style.display = 'block';
        document.getElementById('resultMessage').textContent = '❌ Error: ' + error.message;
        document.getElementById('resultMessage').style.color = '#EF4444';
        resultBadge.textContent = '❌ Error';
        resultBadge.style.background = 'linear-gradient(135deg, #EF4444, #DC2626)';
        resultCard.style.borderColor = '#EF4444';
        alert('❌ Error: ' + error.message);
    } finally {
        isPredicting = false;
    }
}

// ================================================================
// CLEAR RESULT
// ================================================================

function clearResult() {
    document.getElementById('resultContent').style.display = 'none';
    document.getElementById('loadingIndicator').style.display = 'block';
    document.getElementById('resultCard').style.borderColor = 'var(--border-color)';
    document.getElementById('resultCard').style.boxShadow = 'none';
    document.getElementById('resultBadge').textContent = 'Ready';
    document.getElementById('resultBadge').style.background = 'linear-gradient(135deg, #10B981, #3B82F6)';
    document.getElementById('resultMessage').style.color = '';
}

// ================================================================
// OTHER FUNCTIONS (KEEP AS IS)
// ================================================================

async function checkDBStatus() {
    const dbStatus = document.getElementById('dbStatus');
    const dbBadge = document.getElementById('dbBadge');
    dbStatus.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Checking...';
    dbStatus.className = 'db-info';
    dbBadge.textContent = 'Checking...';
    dbBadge.style.background = 'linear-gradient(135deg, #F59E0B, #EF4444)';
    try {
        const response = await fetch('/api/test_db');
        const data = await response.json();
        if (data.status === 'success' && data.connected) {
            dbStatus.innerHTML = `<i class="fas fa-check-circle"></i> ✅ ${data.message}`;
            dbStatus.className = 'db-info success';
            dbBadge.textContent = '✅ Connected';
            dbBadge.style.background = 'linear-gradient(135deg, #10B981, #3B82F6)';
        } else {
            dbStatus.innerHTML = `<i class="fas fa-exclamation-circle"></i> ❌ ${data.message || 'Connection failed!'}`;
            dbStatus.className = 'db-info error';
            dbBadge.textContent = '❌ Disconnected';
            dbBadge.style.background = 'linear-gradient(135deg, #EF4444, #DC2626)';
        }
    } catch (error) {
        dbStatus.innerHTML = `<i class="fas fa-times-circle"></i> ❌ Could not connect to server.`;
        dbStatus.className = 'db-info error';
        dbBadge.textContent = '❌ Offline';
        dbBadge.style.background = 'linear-gradient(135deg, #EF4444, #DC2626)';
    }
}

// --- Keep all other functions (fetchCensusData, deleteRecord, etc.) from previous version ---
// To save space, I'm not repeating them here, but you MUST keep them.
// If you don't have them, use the full code from the previous message.

// ================================================================
// AUTO-INIT (CONFIRMS PAGE LOAD)
// ================================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('🌍 GlobalPop-AI v3.0 ULTIMATE DEBUG');
    alert('🔥 Page loaded – main.js is working!');
    checkDBStatus();
    fetchStats();
    updateHeroStats();

    const input = document.getElementById('locationInput');
    if (input) {
        input.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                getPrediction();
            }
        });
    }

    setInterval(updateHeroStats, 30000);

    fetch('/api/model_status')
        .then(r => r.json())
        .then(data => {
            if (data.model && data.model.trained) {
                document.getElementById('modelStatus').textContent = '✅ AI: On';
                document.getElementById('modelStatus').style.color = '#10B981';
            }
        })
        .catch(() => {});
});

console.log('%c🌍 GlobalPop-AI v3.0 ULTIMATE DEBUG', 'font-size:28px; font-weight:bold; color:#7C3AED;');
console.log('%c🔥 Two alerts will appear on load and on click.', 'font-size:14px; color:#FF6B6B;');