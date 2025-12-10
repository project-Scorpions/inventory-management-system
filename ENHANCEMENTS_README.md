# LiongTrack CSS & JS Enhancements

## Quick Setup

To enable the enhanced features, add these lines to your `templates/base.html`:

### In the `<head>` section (after your existing CSS):
```html
<!-- Enhanced CSS (optional - add after custom.css) -->
<link rel="stylesheet" href="{% static 'css/enhanced.css' %}">
```

### Before the closing `</body>` tag (after your existing JS):
```html
<!-- Enhanced JavaScript (optional - add after main.js) -->
<script src="{% static 'js/enhanced.js' %}"></script>
<script src="{% static 'js/charts-enhanced.js' %}"></script>
```

## What's Included

### CSS Enhancements (`enhanced.css`)
✓ **CSS Variables** - Easy color theming
✓ **Performance Optimized Animations** - Uses transform/opacity only
✓ **Enhanced Cards** - Better hover effects
✓ **Skeleton Loaders** - Loading state placeholders
✓ **Sticky Table Headers** - Headers stay visible when scrolling
✓ **Better Form Controls** - Improved focus states
✓ **Enhanced Badges & Alerts** - More visual appeal
✓ **Dark Mode Ready** - Prepared for dark theme
✓ **Print Optimizations** - Better printing
✓ **Accessibility** - Better keyboard navigation
✓ **Reduced Motion Support** - Respects user preferences

### JavaScript Enhancements (`enhanced.js`)
✓ **Lazy Image Loading** - Images load as you scroll
✓ **Smooth Scroll** - Smooth anchor link scrolling
✓ **Table Sorting** - Click headers to sort
✓ **Form Validation** - Real-time validation feedback
✓ **Character Counter** - Shows remaining characters
✓ **Search Highlighting** - Highlights search terms
✓ **Back to Top Button** - Appears after scrolling
✓ **Auto-Save Forms** - Saves form data automatically
✓ **Keyboard Shortcuts** - Ctrl+K for search, ESC to close modals
✓ **Enhanced Toasts** - Better notifications
✓ **Loading Overlays** - Visual feedback for async operations
✓ **Copy to Clipboard** - Easy text copying

### Chart Utilities (`charts-enhanced.js`)
✓ **Chart.js Integration** - Ready-to-use chart configurations
✓ **Stock Level Charts** - Visualize inventory levels
✓ **Request Status Charts** - Track request statistics
✓ **Activity Charts** - Monitor monthly activities

## How to Use

### 1. Apply Enhanced Classes

Add these classes to your HTML elements:

```html
<!-- Enhanced card with hover effect -->
<div class="card card-optimized">...</div>

<!-- Enhanced table with sorting -->
<table class="table table-enhanced">
  <thead>
    <th data-sortable>Name</th>
  </thead>
</table>

<!-- Enhanced form with validation -->
<form data-validate>
  <input type="text" class="form-control form-control-enhanced" required>
</form>

<!-- Textarea with character counter -->
<textarea data-maxlength="500"></textarea>

<!-- Enhanced button with ripple effect -->
<button class="btn btn-primary btn-enhanced">Click Me</button>

<!-- Auto-save form -->
<form data-autosave id="myForm">...</form>
```

### 2. Use JavaScript Functions

```javascript
// Show toast notification
LiongTrack.showToast('Success message', 'success');

// Copy to clipboard
LiongTrack.copyToClipboard('Text to copy', 'Copied!');

// Show loading overlay
const overlay = LiongTrack.showLoading(document.querySelector('.card'));
// Later...
LiongTrack.hideLoading(overlay);
```

### 3. Create Charts

```html
<!-- Add canvas in your template -->
<canvas id="myChart" style="height: 300px;"></canvas>

<script>
// Create custom chart
ChartManager.createChart('myChart', 'bar', {
    labels: ['Jan', 'Feb', 'Mar'],
    datasets: [{
        label: 'Sales',
        data: [12, 19, 3]
    }]
});
</script>
```

## Safety Features

✓ **Non-Breaking** - All enhancements are additive, won't break existing code
✓ **Optional** - Can enable/disable by adding/removing the CSS/JS links
✓ **Isolated** - Uses LiongTrack namespace to avoid conflicts
✓ **Graceful Fallback** - Works even if features aren't available

## Performance

- Uses CSS transforms/opacity for animations (GPU accelerated)
- Implements IntersectionObserver for lazy loading
- Debounces expensive operations
- Respects prefers-reduced-motion for accessibility

## Testing

To test the enhancements:

1. Add the CSS/JS files to base.html
2. Reload your page (Ctrl+F5 to clear cache)
3. Try these features:
   - Hover over cards and buttons
   - Scroll down to see "Back to Top" button
   - Click table headers with `data-sortable`
   - Use Ctrl+K to focus search
   - Fill a form with `data-autosave` and reload page

## To Disable

Simply remove the enhanced.css and enhanced.js lines from base.html. Your site will work exactly as before.

## Browser Support

- Chrome/Edge: ✓
- Firefox: ✓
- Safari: ✓
- IE11: Partial (graceful degradation)
