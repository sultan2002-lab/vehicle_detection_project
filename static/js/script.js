/*
// Fetch sessions data when page loads
document.addEventListener('DOMContentLoaded', function() {
    fetchSessionsData();
});

// Function to fetch sessions from Flask backend
function fetchSessionsData() {
    fetch('/sessions')
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                displayStats(data.data);
                displaySessionsTable(data.data);
		createCharts(data.data);
            } else {
                document.getElementById('sessionsTable').innerHTML = 
                    `<p style="color: red;">Error: ${data.message}</p>`;
            }
        })
        .catch(error => {
            console.error('Error fetching data:', error);
            document.getElementById('sessionsTable').innerHTML = 
                '<p style="color: red;">Failed to load data. Check console for details.</p>';
        });
}

// Display statistics in cards
function displayStats(sessions) {
    const totalSessions = sessions.length;
    
    // Calculate total vehicles
    let totalVehicles = 0;
    sessions.forEach(session => {
        totalVehicles += session.total_unique_vehicles || 0;
    });
    
    // Get latest detection date
    let latestDetection = 'N/A';
    if (sessions.length > 0) {
       // const latestDate = new Date(sessions[0].start_time);
       // latestDetection = latestDate.toLocaleDateString();
	//const dateStr = new sessions[0].start_time.replace(' ', 'T');
	const startTimeStr = String(sessions[0].start_time);
	const dateStr = startTimeStr.replace(' ', 'T');
	const latestDate = new Date(dateStr);
	latestDetection = latestDate.toLocaleDateString('en-IN', {
    		timeZone: 'Asia/Kolkata'
	});
    }
    
    // Update DOM
    document.getElementById('totalSessions').textContent = totalSessions;
    document.getElementById('totalVehicles').textContent = totalVehicles;
    document.getElementById('latestDetection').textContent = latestDetection;
}

// Display sessions in table format
function displaySessionsTable(sessions) {
    const tableContainer = document.getElementById('sessionsTable');
    
    if (sessions.length === 0) {
        tableContainer.innerHTML = '<p>No detection sessions found in database.</p>';
        return;
    }
    
    let tableHTML = `
        <table>
            <thead>
                <tr>
                    <th>Session ID</th>
                    <th>Video Name</th>
                    <th>Date</th>
                    <th>Total Vehicles</th>
                    <th>Cars</th>
                    <th>Bikes</th>
                    <th>Buses</th>
                    <th>Trucks</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    sessions.forEach(session => {
       // const date = new Date(session.start_time).toLocaleString();
	/*const startTimeStr = String(session.start_time);
	const dateStr = startTimeStr.replace(' ', 'T');
	const date = new Date(dateStr).toLocaleString('en-IN', {
    		timeZone: 'Asia/Kolkata',
    		year: 'numeric',
    		month: '2-digit',
    		day: '2-digit',
    		hour: '2-digit',
    		minute: '2-digit',
    		second: '2-digit',
    		hour12: true
	});
	// Parse MySQL datetime format properly
let date = 'N/A';
if (session.start_time) {
    try {
        const timeStr = session.start_time.toString();
        const [datePart, timePart] = timeStr.split(' ');
        const isoString = `${datePart}T${timePart}+05:30`;
        const dateObj = new Date(isoString);
        
        date = dateObj.toLocaleString('en-IN', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit',
            hour12: true
        });
    } catch (e) {
        date = session.start_time.toString();
    }
}
        tableHTML += `
            <tr>
                <td>${session.session_id}</td>
                <td>${session.video_name}</td>
                <td>${date}</td>
                <td><strong>${session.total_unique_vehicles || 0}</strong></td>
                <td>${session.total_cars || 0}</td>
                <td>${session.total_bikes || 0}</td>
                <td>${session.total_buses || 0}</td>
                <td>${session.total_trucks || 0}</td>
                <td><span class="status-${session.status}">${session.status}</span></td>
            </tr>
        `;
    });
    
    tableHTML += `
            </tbody>
        </table>
    `;
    
    tableContainer.innerHTML = tableHTML;
}


// ============================================
// CHARTS: Pie Chart + Bar Chart
// ============================================

function createCharts(sessions) {
    if (sessions.length === 0) return;
    
    // Destroy existing charts if they exist
    if (window.pieChartInstance) {
        window.pieChartInstance.destroy();
    }
    if (window.barChartInstance) {
        window.barChartInstance.destroy();
    }

    
    // Calculate total vehicles by type
    let totalCars = 0;
    let totalBikes = 0;
    let totalBuses = 0;
    let totalTrucks = 0;
    
    sessions.forEach(session => {
        totalCars += session.total_cars || 0;
        totalBikes += session.total_bikes || 0;
        totalBuses += session.total_buses || 0;
        totalTrucks += session.total_trucks || 0;
    });
    
    // ============================================
    // PIE CHART: Vehicle Type Distribution
    // ============================================
    const pieCtx = document.getElementById('pieChart').getContext('2d');
    window.pieChartInstance = new Chart(pieCtx, {
        type: 'pie',
        data: {
            labels: ['Cars', 'Bikes', 'Buses', 'Trucks'],
            datasets: [{
                data: [totalCars, totalBikes, totalBuses, totalTrucks],
                backgroundColor: [
                    '#FF6384',  // Red for Cars
                    '#36A2EB',  // Blue for Bikes
                    '#FFCE56',  // Yellow for Buses
                    '#4BC0C0'   // Teal for Trucks
                ],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 15,
                        font: {
                            size: 12
                        }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.parsed || 0;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((value / total) * 100).toFixed(1);
                            return `${label}: ${value} (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
    
    // ============================================
    // BAR CHART: Session-wise Vehicle Count
    // ============================================
    const barCtx = document.getElementById('barChart').getContext('2d');
    
    // Get last 5 sessions for bar chart
    const recentSessions = sessions.slice(0, 5).reverse();
    
    const sessionLabels = recentSessions.map((s, index) => 
        `Session ${s.session_id}`
    );
    
    const sessionCars = recentSessions.map(s => s.total_cars || 0);
    const sessionBikes = recentSessions.map(s => s.total_bikes || 0);
    const sessionBuses = recentSessions.map(s => s.total_buses || 0);
    const sessionTrucks = recentSessions.map(s => s.total_trucks || 0);
    
    window.barChartInstance = new Chart(barCtx, {
        type: 'bar',
        data: {
            labels: sessionLabels,
            datasets: [
                {
                    label: 'Cars',
                    data: sessionCars,
                    backgroundColor: '#FF6384',
                    borderWidth: 1
                },
                {
                    label: 'Bikes',
                    data: sessionBikes,
                    backgroundColor: '#36A2EB',
                    borderWidth: 1
                },
                {
                    label: 'Buses',
                    data: sessionBuses,
                    backgroundColor: '#FFCE56',
                    borderWidth: 1
                },
                {
                    label: 'Trucks',
                    data: sessionTrucks,
                    backgroundColor: '#4BC0C0',
                    borderWidth: 1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 5
                    },
                    title: {
                        display: true,
                        text: 'Number of Vehicles'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Detection Sessions'
                    }
                }
            },
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 15
                    }
                }
            }
        }
    });
}*/


// Fetch sessions data when page loads
document.addEventListener('DOMContentLoaded', function() {
    fetchSessionsData();
});

// Function to fetch sessions from Flask backend
function fetchSessionsData() {
    fetch('/sessions')
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                displayStats(data.data);
                displaySessionsTable(data.data);
                createCharts(data.data);
            } else {
                document.getElementById('sessionsTable').innerHTML = 
                    `<p style="color: red;">Error: ${data.message}</p>`;
            }
        })
        .catch(error => {
            console.error('Error fetching data:', error);
            document.getElementById('sessionsTable').innerHTML = 
                '<p style="color: red;">Failed to load data. Check console for details.</p>';
        });
}

// Display statistics in cards
function displayStats(sessions) {
    const totalSessions = sessions.length;
    
    // Calculate total vehicles
    let totalVehicles = 0;
    sessions.forEach(session => {
        totalVehicles += session.total_unique_vehicles || 0;
    });
    
    // Get latest detection date
    let latestDetection = 'N/A';
    if (sessions.length > 0 && sessions[0].start_time) {
        latestDetection = sessions[0].start_time;
    }
    
    // Update DOM
    document.getElementById('totalSessions').textContent = totalSessions;
    document.getElementById('totalVehicles').textContent = totalVehicles;
    document.getElementById('latestDetection').textContent = latestDetection;
}

// Display sessions in table format
function displaySessionsTable(sessions) {
    const tableContainer = document.getElementById('sessionsTable');
    
    if (sessions.length === 0) {
        tableContainer.innerHTML = '<p>No detection sessions found in database.</p>';
        return;
    }
    
    let tableHTML = `
        <table>
            <thead>
                <tr>
                    <th>Session ID</th>
                    <th>Video Name</th>
                    <th>Date & Time</th>
                    <th>Total Vehicles</th>
                    <th>Cars</th>
                    <th>Bikes</th>
                    <th>Buses</th>
                    <th>Trucks</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    sessions.forEach(session => {
        const date = session.start_time || 'N/A';
        
        tableHTML += `
            <tr>
                <td>${session.session_id}</td>
                <td>${session.video_name}</td>
                <td>${date}</td>
                <td><strong>${session.total_unique_vehicles || 0}</strong></td>
                <td>${session.total_cars || 0}</td>
                <td>${session.total_bikes || 0}</td>
                <td>${session.total_buses || 0}</td>
                <td>${session.total_trucks || 0}</td>
                <td><span class="status-${session.status}">${session.status}</span></td>
            </tr>
        `;
    });
    
    tableHTML += `
            </tbody>
        </table>
    `;
    
    tableContainer.innerHTML = tableHTML;
}

// ============================================
// CHARTS: Pie Chart + Bar Chart
// ============================================

function createCharts(sessions) {
    if (sessions.length === 0) return;
    
    // Destroy existing charts if they exist
    if (window.pieChartInstance) {
        window.pieChartInstance.destroy();
    }
    if (window.barChartInstance) {
        window.barChartInstance.destroy();
    }
    
    // Calculate total vehicles by type
    let totalCars = 0;
    let totalBikes = 0;
    let totalBuses = 0;
    let totalTrucks = 0;
    
    sessions.forEach(session => {
        totalCars += session.total_cars || 0;
        totalBikes += session.total_bikes || 0;
        totalBuses += session.total_buses || 0;
        totalTrucks += session.total_trucks || 0;
    });
    
    // ============================================
    // PIE CHART: Vehicle Type Distribution
    // ============================================
    const pieCtx = document.getElementById('pieChart').getContext('2d');
    window.pieChartInstance = new Chart(pieCtx, {
        type: 'pie',
        data: {
            labels: ['Cars', 'Bikes', 'Buses', 'Trucks'],
            datasets: [{
                data: [totalCars, totalBikes, totalBuses, totalTrucks],
                backgroundColor: [
                    '#FF6384',
                    '#36A2EB',
                    '#FFCE56',
                    '#4BC0C0'
                ],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 15,
                        font: {
                            size: 12
                        }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.parsed || 0;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((value / total) * 100).toFixed(1);
                            return `${label}: ${value} (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
    
    // ============================================
    // BAR CHART: Session-wise Vehicle Count
    // ============================================
    const barCtx = document.getElementById('barChart').getContext('2d');
    
    // Get last 5 sessions for bar chart
    const recentSessions = sessions.slice(0, 5).reverse();
    
    const sessionLabels = recentSessions.map((s, index) => 
        `Session ${s.session_id}`
    );
    
    const sessionCars = recentSessions.map(s => s.total_cars || 0);
    const sessionBikes = recentSessions.map(s => s.total_bikes || 0);
    const sessionBuses = recentSessions.map(s => s.total_buses || 0);
    const sessionTrucks = recentSessions.map(s => s.total_trucks || 0);
    
    window.barChartInstance = new Chart(barCtx, {
        type: 'bar',
        data: {
            labels: sessionLabels,
            datasets: [
                {
                    label: 'Cars',
                    data: sessionCars,
                    backgroundColor: '#FF6384',
                    borderWidth: 1
                },
                {
                    label: 'Bikes',
                    data: sessionBikes,
                    backgroundColor: '#36A2EB',
                    borderWidth: 1
                },
                {
                    label: 'Buses',
                    data: sessionBuses,
                    backgroundColor: '#FFCE56',
                    borderWidth: 1
                },
                {
                    label: 'Trucks',
                    data: sessionTrucks,
                    backgroundColor: '#4BC0C0',
                    borderWidth: 1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 5
                    },
                    title: {
                        display: true,
                        text: 'Number of Vehicles'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Detection Sessions'
                    }
                }
            },
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 15
                    }
                }
            }
        }
    });
}
