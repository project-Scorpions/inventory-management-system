// static/js/charts-enhanced.js
// Chart utilities for LiongTrack using Chart.js

(function() {
    'use strict';
    
    const ChartManager = {
        
        // Default chart colors
        colors: {
            primary: '#3498db',
            success: '#27ae60',
            danger: '#e74c3c',
            warning: '#f39c12',
            info: '#3498db',
            secondary: '#6c757d'
        },
        
        // Initialize all charts on page
        init: function() {
            // Check if Chart.js is loaded
            if (typeof Chart === 'undefined') {
                console.warn('Chart.js not loaded. Skipping chart initialization.');
                return;
            }
            
            this.setupStockLevelChart();
            this.setupRequestStatusChart();
            this.setupMonthlyActivityChart();
            console.log('✓ Charts initialized');
        },
        
        // Stock level pie chart
        setupStockLevelChart: function() {
            const canvas = document.getElementById('stockLevelChart');
            if (!canvas) return;
            
            const ctx = canvas.getContext('2d');
            new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: ['High Stock', 'Medium Stock', 'Low Stock', 'Out of Stock'],
                    datasets: [{
                        data: [45, 30, 20, 5],
                        backgroundColor: [
                            this.colors.success,
                            this.colors.info,
                            this.colors.warning,
                            this.colors.danger
                        ]
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    }
                }
            });
        },
        
        // Request status bar chart
        setupRequestStatusChart: function() {
            const canvas = document.getElementById('requestStatusChart');
            if (!canvas) return;
            
            const ctx = canvas.getContext('2d');
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: ['Pending', 'Approved', 'Completed', 'Denied'],
                    datasets: [{
                        label: 'Requests',
                        data: [12, 19, 8, 3],
                        backgroundColor: [
                            this.colors.warning,
                            this.colors.info,
                            this.colors.success,
                            this.colors.danger
                        ]
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        },
        
        // Monthly activity line chart
        setupMonthlyActivityChart: function() {
            const canvas = document.getElementById('monthlyActivityChart');
            if (!canvas) return;
            
            const ctx = canvas.getContext('2d');
            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                    datasets: [{
                        label: 'Stock In',
                        data: [65, 59, 80, 81, 56, 55],
                        borderColor: this.colors.success,
                        backgroundColor: this.hexToRGBA(this.colors.success, 0.1),
                        tension: 0.4
                    }, {
                        label: 'Stock Out',
                        data: [28, 48, 40, 19, 86, 27],
                        borderColor: this.colors.danger,
                        backgroundColor: this.hexToRGBA(this.colors.danger, 0.1),
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        },
        
        // Create custom chart
        createChart: function(canvasId, type, data, options = {}) {
            const canvas = document.getElementById(canvasId);
            if (!canvas) {
                console.error(`Canvas with id "${canvasId}" not found`);
                return null;
            }
            
            const ctx = canvas.getContext('2d');
            const defaultOptions = {
                responsive: true,
                maintainAspectRatio: false
            };
            
            return new Chart(ctx, {
                type: type,
                data: data,
                options: { ...defaultOptions, ...options }
            });
        },
        
        // Utility: Convert hex to RGBA
        hexToRGBA: function(hex, alpha = 1) {
            const r = parseInt(hex.slice(1, 3), 16);
            const g = parseInt(hex.slice(3, 5), 16);
            const b = parseInt(hex.slice(5, 7), 16);
            return `rgba(${r}, ${g}, ${b}, ${alpha})`;
        }
    };
    
    // Auto-initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => ChartManager.init());
    } else {
        ChartManager.init();
    }
    
    // Make globally available
    window.ChartManager = ChartManager;
    
})();
