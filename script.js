const state = {
  totalSlots: 16,
  parkingSlots: [],
  waitingQueue: [],
  currentTime: 0,
  isRunning: false,
  timer: null,
  arrivalRate: 1,
  departureRate: 0.001,
  speed: 1,
  vehicleCounter: 0,
  history: [],
  eventLog: [],
  occupancyChart: null,
};

const elements = {
  parkingGrid: document.getElementById('parkingGrid'),
  queueList: document.getElementById('queueList'),
  eventLog: document.getElementById('eventLog'),
  clockValue: document.getElementById('clockValue'),
  occupiedValue: document.getElementById('occupiedValue'),
  availableValue: document.getElementById('availableValue'),
  queueValue: document.getElementById('queueValue'),
  utilizationValue: document.getElementById('utilizationValue'),
  eventsValue: document.getElementById('eventsValue'),
  startBtn: document.getElementById('startBtn'),
  pauseBtn: document.getElementById('pauseBtn'),
  resetBtn: document.getElementById('resetBtn'),
  scenarioSelect: document.getElementById('scenarioSelect'),
  speedSelect: document.getElementById('speedSelect'),
  occupancyChart: document.getElementById('occupancyChart'),
};

function init() {
  buildParkingSlots();
  buildParkingGrid();
  initChart();
  bindControls();
  updateDashboard();
  renderQueue();
  renderEventLog();
  logEvent('Simulation initialized.');
}

function buildParkingSlots() {
  state.parkingSlots = Array.from({ length: state.totalSlots }, (_, index) => ({
    id: index + 1,
    occupied: false,
    vehicle: null,
  }));
}

function buildParkingGrid() {
  elements.parkingGrid.innerHTML = '';
  state.parkingSlots.forEach((slot) => {
    const slotEl = document.createElement('div');
    slotEl.className = 'slot';
    slotEl.innerHTML = `
      <div class="slot-head">
        <span>Slot ${slot.id}</span>
        <span class="slot-status">Free</span>
      </div>
      <div class="slot-body"></div>
    `;
    elements.parkingGrid.appendChild(slotEl);
  });
  renderParkingGrid();
}

function renderParkingGrid() {
  const slotEls = elements.parkingGrid.querySelectorAll('.slot');
  slotEls.forEach((slotEl, index) => {
    const slot = state.parkingSlots[index];
    const body = slotEl.querySelector('.slot-body');
    const status = slotEl.querySelector('.slot-status');

    slotEl.classList.toggle('slot--occupied', slot.occupied);
    status.textContent = slot.occupied ? 'Occupied' : 'Free';

    if (slot.occupied && slot.vehicle) {
      body.innerHTML = `
        <div class="car" title="Vehicle ${slot.vehicle.id}">
          <span>🚗</span>
        </div>
      `;
    } else {
      body.innerHTML = '<div class="slot-empty">•</div>';
    }
  });
}

function renderQueue() {
  if (state.waitingQueue.length === 0) {
    elements.queueList.innerHTML = '<li class="queue-item">No vehicles waiting.</li>';
    return;
  }

  elements.queueList.innerHTML = state.waitingQueue
    .map((vehicle) => `<li class="queue-item">Vehicle ${vehicle.id} · ${vehicle.remainingTime} min stay</li>`)
    .join('');
}

function renderEventLog() {
  elements.eventLog.innerHTML = state.eventLog
    .slice(0, 10)
    .map((event) => `<li class="event-item">${event}</li>`)
    .join('');
}

function logEvent(message) {
  state.eventLog.unshift(message);
  state.eventLog = state.eventLog.slice(0, 12);
  renderEventLog();
}

function bindControls() {
  elements.startBtn.addEventListener('click', startSimulation);
  elements.pauseBtn.addEventListener('click', pauseSimulation);
  elements.resetBtn.addEventListener('click', resetSimulation);
  elements.scenarioSelect.addEventListener('change', (event) => applyScenario(event.target.value));
  elements.speedSelect.addEventListener('change', (event) => {
    state.speed = Number(event.target.value);
    restartTimer();
  });
}

function applyScenario(name) {
  if (name === 'balanced') {
    state.arrivalRate = 10;
    state.departureRate = 0.000001;
  } else if (name === 'busy') {
    state.arrivalRate = 10;
    state.departureRate = 0.0000001;
  } else {
    state.arrivalRate = 10;
    state.departureRate = 0.000001;
  }
  logEvent(`Scenario switched to ${name}.`);
}

function startSimulation() {
  if (state.isRunning) return;
  state.isRunning = true;
  restartTimer();
  logEvent('Simulation started.');
}

function pauseSimulation() {
  if (!state.isRunning) return;
  clearInterval(state.timer);
  state.isRunning = false;
  logEvent('Simulation paused.');
}

function resetSimulation() {
  clearInterval(state.timer);
  state.isRunning = false;
  state.currentTime = 0;
  state.waitingQueue = [];
  state.vehicleCounter = 0;
  state.history = [];
  state.eventLog = [];
  buildParkingSlots();
  buildParkingGrid();
  renderQueue();
  renderEventLog();
  updateDashboard();
  logEvent('Simulation reset.');
}

function restartTimer() {
  clearInterval(state.timer);
  if (!state.isRunning) return;
  state.timer = setInterval(stepSimulation, 1000 / state.speed);
}

function stepSimulation() {
  state.currentTime += 1;
  processDepartures();
  processArrivals();
  processQueue();
  updateHistory();
  updateDashboard();
}

function processDepartures() {
  state.parkingSlots.forEach((slot) => {
    if (!slot.occupied || !slot.vehicle) return;
    slot.vehicle.remainingTime -= 1;

    if (slot.vehicle.remainingTime <= 0) {
      const vehicleId = slot.vehicle.id;
      slot.occupied = false;
      slot.vehicle = null;
      logEvent(`Vehicle ${vehicleId} left the parking lot.`);
      renderParkingGrid();
    }
  });
}

function processArrivals() {
  if (Math.random() < state.arrivalRate) {
    const newVehicle = {
      id: ++state.vehicleCounter,
      remainingTime: 12 + Math.floor(Math.random() * 12),
    };

    const freeSlot = state.parkingSlots.find((slot) => !slot.occupied);
    if (freeSlot) {
      freeSlot.occupied = true;
      freeSlot.vehicle = newVehicle;
      logEvent(`Vehicle ${newVehicle.id} entered slot ${freeSlot.id}.`);
      renderParkingGrid();
    } else {
      state.waitingQueue.push(newVehicle);
      logEvent(`Vehicle ${newVehicle.id} joined the waiting queue.`);
      renderQueue();
    }
  }
}

function processQueue() {
  while (state.waitingQueue.length > 0) {
    const freeSlot = state.parkingSlots.find((slot) => !slot.occupied);
    if (!freeSlot) break;

    const nextVehicle = state.waitingQueue.shift();
    nextVehicle.remainingTime = 4 + Math.floor(Math.random() * 6);
    freeSlot.occupied = true;
    freeSlot.vehicle = nextVehicle;
    logEvent(`Vehicle ${nextVehicle.id} moved from queue to slot ${freeSlot.id}.`);
    renderParkingGrid();
    renderQueue();
  }
}

function updateHistory() {
  const occupied = state.parkingSlots.filter((slot) => slot.occupied).length;
  state.history.push(occupied);
  updateChart();
}

function updateDashboard() {
  const occupied = state.parkingSlots.filter((slot) => slot.occupied).length;
  const available = state.totalSlots - occupied;
  const utilization = ((occupied / state.totalSlots) * 100).toFixed(1);

  elements.clockValue.textContent = formatTime(state.currentTime);
  elements.occupiedValue.textContent = occupied;
  elements.availableValue.textContent = available;
  elements.queueValue.textContent = state.waitingQueue.length;
  elements.utilizationValue.textContent = `${utilization}%`;
  elements.eventsValue.textContent = state.eventLog.length;
}

function formatTime(minutes) {
  const hrs = Math.floor(minutes / 60).toString().padStart(2, '0');
  const mins = (minutes % 60).toString().padStart(2, '0');
  return `${hrs}:${mins}`;
}

function initChart() {
  state.occupancyChart = new Chart(elements.occupancyChart, {
    type: 'line',
    data: {
      labels: Array.from({ length: 10 }, (_, index) => `${index}`),
      datasets: [
        {
          label: 'Occupied Slots',
          data: Array(10).fill(0),
          borderColor: '#3b82f6',
          backgroundColor: 'rgba(59, 130, 246, 0.18)',
          tension: 0.35,
          fill: true,
          pointRadius: 3,
          pointBackgroundColor: '#f8fafc',
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      aspectRatio: 1,
      plugins: {
        legend: { labels: { color: '#e2e8f0' } },
      },
      scales: {
        x: {
          ticks: { color: '#94a3b8' },
          grid: { color: 'rgba(148, 163, 184, 0.16)' },
        },
        y: {
          beginAtZero: true,
          max: state.totalSlots,
          ticks: { color: '#94a3b8' },
          grid: { color: 'rgba(148, 163, 184, 0.16)' },
        },
      },
    },
  });
}

function updateChart() {
  const labels = state.history.map((_, index) => `${index}`);
  state.occupancyChart.data.labels = labels;
  state.occupancyChart.data.datasets[0].data = state.history;
  state.occupancyChart.update();
}

init();
